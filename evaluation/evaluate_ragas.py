"""
evaluate_ragas.py — Evaluación del pipeline RAG con métricas RAGAS oficiales.

Métricas:
  - Faithfulness       : ¿La respuesta es fiel a los chunks recuperados? (sin alucinaciones)
  - AnswerRelevancy    : ¿La respuesta responde la pregunta del usuario?
  - ContextPrecision   : ¿Los chunks recuperados son relevantes para la pregunta?
  - ContextRecall      : ¿Los chunks cubren la información del ground_truth?

Dataset: test_dataset_v2 — 10 preguntas reescritas para medir retriever real
(vocabulario indirecto, escenarios, multi-hop, ground_truths densos).

Config por defecto: todo corre contra la GPU universitaria (URL en OLLAMA_URL).
Juez: qwen2.5:14b (estable con JSON, buena correlación con jueces mayores).
RAG LLM: qwen3:8b. Embed: mxbai-embed-large:latest.

Uso:
    python evaluate_ragas.py                              # defaults (recomendado)
    python evaluate_ragas.py --judge qwen3.5:35b          # juez más potente
    python evaluate_ragas.py --rag-llm llama3.1:8b-instruct-q4_K_M
"""

import sys, argparse, time
from datetime import datetime

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── Config única ─────────────────────────────────────────────────────────────
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as _cfg

# ── Argumentos ───────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser()
parser.add_argument("--judge",       default=_cfg.JUDGE_LLM,
                    help="Modelo LLM evaluador (qwen2.5:14b, qwen3.5:35b, cogito:70b)")
parser.add_argument("--embed-judge", default=_cfg.JUDGE_EMBED,
                    help="Modelo embedding para AnswerRelevancy")
parser.add_argument("--rag-llm",     default=_cfg.LLM_MODEL,
                    help="Modelo LLM del pipeline RAG a evaluar")
parser.add_argument("--rag-embed",   default=_cfg.EMBED_MODEL,
                    help="Modelo embedding del pipeline RAG a evaluar")
parser.add_argument("--ollama-url",  default=_cfg.OLLAMA_URL,
                    help="URL del servidor Ollama para el juez")
parser.add_argument("--rag-url",     default=_cfg.OLLAMA_URL,
                    help="URL del servidor Ollama para el pipeline RAG")
parser.add_argument("--test-version", default=_cfg.DEFAULT_TEST_VERSION,
                    choices=list(_cfg.TEST_VERSIONS),
                    help="Dataset de evaluación: v2 (15 preguntas), v5 (78 preguntas)")
parser.add_argument("--arch", default="baseline", choices=["baseline", "agentic"],
                    help="Qué arquitectura evaluar (Objetivo 2, Actividad 2.2/2.3). "
                         "'agentic' usa src/rag/agentic/, guarda en RESULTS_AGENTIC_DIR.")
parser.add_argument("--variant", default="A1-rapida",
                    help="Variante del Agentic RAG (solo aplica con --arch agentic). "
                         "Por ahora solo existe 'A1-rapida'.")
args = parser.parse_args()

# Timestamp único para esta corrida: se usa tanto para los CSV de resultados
# como para el archivo de preguntas descartadas por el filtro dinámico, para
# poder correlacionar ambos.
ts = datetime.now().strftime("%Y%m%d_%H%M%S")

print(f"""
╔══════════════════════════════════════════════════════════════╗
  RAGAS Evaluation
  Juez LLM  : {args.judge}
  Juez embed: {args.embed_judge}
  RAG LLM   : {args.rag_llm}
  RAG embed : {args.rag_embed}
  Ollama RAG: {args.rag_url}
  Ollama juez:{args.ollama_url}
╚══════════════════════════════════════════════════════════════╝
""")

# ── Configurar pipeline RAG ───────────────────────────────────────────────────
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.rag.baseline import rag_pipeline
rag_pipeline.OLLAMA_URL = args.rag_url

# load_pipeline_fn(model=..., embed_model=...) -> objeto rag(question=...),
# mismo contrato para baseline y agentic (ver docs/A_arquitecturas_rag/
# 2.1_diseno_agentic_rag.md §6). --arch elige cuál se evalúa.
if args.arch == "agentic":
    from src.rag.agentic import load_agentic_pipeline as _load_agentic

    def load_pipeline_fn(model, embed_model):
        return _load_agentic(model=model, embed_model=embed_model, variant=args.variant)
else:
    from src.rag.baseline.rag_pipeline import load_pipeline as load_pipeline_fn
# ── Configurar RAGAS con Ollama (endpoint OpenAI-compatible) ──────────────────
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.messages import SystemMessage
from ragas import evaluate
from ragas.metrics import Faithfulness, AnswerRelevancy, ContextPrecision, ContextRecall
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.run_config import RunConfig
from datasets import Dataset

_ANTI_WRAPPER = (
    "Eres un juez que evalúa respuestas RAG. "
    "NO eres una API REST. "
    "NUNCA envuelvas tu respuesta en objetos como {\"code\":...,\"message\":...,\"data\":...}. "
    "Devuelve ÚNICAMENTE el JSON exacto con los campos que se te piden, sin campos adicionales, "
    "sin metadatos y sin texto fuera del JSON."
)

class _JudgeLLM(ChatOllama):
    """ChatOllama que inyecta un system prompt anti-wrapper en cada llamada."""
    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=_ANTI_WRAPPER)] + list(messages)
        return super()._generate(messages, stop=stop, run_manager=run_manager, **kwargs)

    async def _agenerate(self, messages, stop=None, run_manager=None, **kwargs):
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=_ANTI_WRAPPER)] + list(messages)
        return await super()._agenerate(messages, stop=stop, run_manager=run_manager, **kwargs)

judge_llm = LangchainLLMWrapper(
    _JudgeLLM(
        model=args.judge,
        base_url=args.ollama_url,
        temperature=0,
        num_predict=4096,       # margen para schemas densos (Q3: ~15 claims NLI)
        # format="json" REMOVIDO: con qwen2.5:14b interfiere con el seguimiento
        # de instrucciones del ANTI_WRAPPER y genera JSON válido pero con
        # envoltura {code, data} incorrecta para el schema RAGAS.
    )
)
judge_embeddings = LangchainEmbeddingsWrapper(
    OllamaEmbeddings(model=args.embed_judge, base_url=args.ollama_url)
)

faithfulness      = Faithfulness(llm=judge_llm)
answer_relevancy  = AnswerRelevancy(llm=judge_llm, embeddings=judge_embeddings)
context_precision = ContextPrecision(llm=judge_llm)
context_recall    = ContextRecall(llm=judge_llm)


# Solo v2 (15 preguntas) y v5 (78) existen en disco. v3/v4/v6/v7 fueron
# movidos a _archive/deprecated_scripts/ — ver docs/bitacoras/LIMPIEZA_DE_JUAN.md.
if args.test_version == "v2":
    from evaluation.datasets.test_dataset_v2 import TEST_DATASET
elif args.test_version == "v5":
    from evaluation.datasets.test_dataset_v5 import TEST_DATASET
else:
    raise ValueError(f"Versión de dataset desconocida: {args.test_version}")

# ── Filtro dinámico: eliminar preguntas donde el retriever no recupera nada ───
# Hace un retrieval rápido (sin LLM) por cada pregunta y descarta las que
# devuelven 0 chunks. Funciona con cualquier dataset, sin hardcodear preguntas.
def _tiene_contexto(question: str, rag_instance) -> bool:
    """Retorna True si el retriever encuentra al menos 1 chunk para la pregunta."""
    try:
        pred = rag_instance(question=question)
        return len(pred.retrieved_contexts or []) > 0
    except Exception as e:
        # ANTES: `except Exception: return False` silenciaba cualquier error
        # real (p.ej. C: sin espacio para descargar el reranker) como si
        # fuera "sin contexto recuperable" — hizo que las 15+78 preguntas se
        # descartaran en las 6 corridas del 2026-09-24/25 sin ningún indicio
        # del problema real hasta revisar a mano. Ahora se imprime la causa.
        print(f"      [Filtro] EXCEPCIÓN real en '{question[:60]}...': "
              f"{type(e).__name__}: {e}")
        return False

print(f"  [Filtro] Verificando retriever para {len(TEST_DATASET)} preguntas...")
_rag_temp = load_pipeline_fn(model=args.rag_llm, embed_model=args.rag_embed)
_antes = len(TEST_DATASET)
_mantenidas, _descartadas = [], []
for _q in TEST_DATASET:
    (_mantenidas if _tiene_contexto(_q["question"], _rag_temp) else _descartadas).append(_q)
TEST_DATASET = _mantenidas
print(f"  [Filtro] Dataset: {_antes} → {len(TEST_DATASET)} preguntas "
      f"(eliminadas {_antes - len(TEST_DATASET)} sin contexto recuperable)")

_results_dir = _cfg.RESULTS_AGENTIC_DIR if args.arch == "agentic" else _cfg.RESULTS_BASELINE_DIR

if _descartadas:
    _desc_path = _results_dir / (
        f"filtro_descartadas_{args.test_version}_{args.rag_embed.replace(':', '-')}_{ts}.txt"
    )
    _desc_path.write_text(
        f"# Preguntas descartadas por el filtro dinámico (sin contexto recuperable)\n"
        f"# test_version={args.test_version}  rag_embed={args.rag_embed}  timestamp={ts}\n\n"
        + "\n".join(f"- {q['question']}" for q in _descartadas)
        + "\n",
        encoding="utf-8",
    )
    print(f"  [Filtro] Preguntas descartadas guardadas en: {_desc_path}")


# ── Generar respuestas con el pipeline RAG ────────────────────────────────────
print(f"[1/3] Cargando pipeline RAG ({args.arch}, {args.rag_llm} + {args.rag_embed})...")
rag = load_pipeline_fn(model=args.rag_llm, embed_model=args.rag_embed)

print(f"[2/3] Generando {len(TEST_DATASET)} respuestas...")
questions, answers, contexts, ground_truths, latencies = [], [], [], [], []

for i, item in enumerate(TEST_DATASET, 1):
    q  = item["question"]
    gt = item["ground_truth"]
    print(f"  [{i}/{len(TEST_DATASET)}] {q[:65]}...")
    t0 = time.perf_counter()
    try:
        pred = rag(question=q)
        answer = pred.answer or ""
        ctx    = pred.retrieved_contexts or []
    except Exception as e:
        print(f"    [warn] {type(e).__name__}: {e}")
        answer = ""
        ctx    = []
    latency = time.perf_counter() - t0

    questions.append(q)
    answers.append(answer)
    contexts.append(ctx)
    ground_truths.append(gt)
    latencies.append(latency)

# ── Evaluar con RAGAS ─────────────────────────────────────────────────────────
# ragas 0.4.x usa user_input/response/reference en lugar de question/answer/ground_truth
print(f"\n[3/3] Evaluando con RAGAS (juez: {args.judge})...")
dataset = Dataset.from_dict({
    "user_input":         questions,
    "response":           answers,
    "retrieved_contexts": contexts,
    "reference":          ground_truths,
})

result = evaluate(
    dataset,
    metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
    raise_exceptions=False,
    run_config=RunConfig(
        max_workers=1,      # secuencial para no saturar la GPU
        timeout=600,       # 60 min por job (subido de 1500 → 3600 tras
                            # observar timeouts en Q3 con ground_truth denso
                            # de convalidación: NLI extrae ~15-20 claims y
                            # cada llamada al juez toma 5-20 s en una A2000
                            # 12GB con partial offload).
        max_retries=30,     # 50 reintentos ante excepciones (subido de 30)
    ),
)

# ── Mostrar resultados ────────────────────────────────────────────────────────
df = result.to_pandas()
print("\nColumnas disponibles:", df.columns.tolist())

# Mapear nombres de columnas: ragas 0.4.x puede usar nombres distintos
col_map = {
    "user_input":          "question",
    "faithfulness":        "faithfulness",
    "answer_relevancy":    "answer_relevancy",
    "context_precision":   "context_precision",
    "context_recall":      "context_recall",
}
df = df.rename(columns=col_map)
# Añadir columna question desde lista original si no existe
if "question" not in df.columns:
    df.insert(0, "question", questions)
# Latencia por pregunta (medida al generar la respuesta, no incluye el juez
# RAGAS): misma asunción de orden que la columna "question" arriba —
# RunConfig(max_workers=1) corre secuencial, así que el orden se preserva.
df["latency_s"] = latencies

print("\n" + "=" * 70)
print("RESULTADOS RAGAS")
print("=" * 70)
metric_cols = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]
available_metrics = [c for c in metric_cols if c in df.columns]
cols = ["question"] + available_metrics
print(df[cols].to_string(index=False))

print("\n" + "=" * 70)
print("PROMEDIOS")
print("=" * 70)
for col in available_metrics:
    score = df[col].mean(skipna=True)
    status = "✓" if score >= 0.70 else "✗"
    nan_count = df[col].isna().sum()
    note = f"  ({nan_count} timeout)" if nan_count else ""
    print(f"  {col:<25} {score:.3f}  {status}{note}")
print(f"  {'latency_s (media)':<25} {df['latency_s'].mean():.1f}s")

# ── Guardar ───────────────────────────────────────────────────────────────────
# Nombre único por corrida para no sobreescribir resultados anteriores.
# Formato: ragas_official_<embed>___<llm>_<YYYYMMDD_HHMMSS>.csv
# Además se mantiene una copia con nombre estable "ragas_latest_<embed>___<llm>.csv"
# para scripts que necesiten leer "el último resultado" sin saber el timestamp.
# (ts ya se calculó al inicio del script, junto a los argumentos, para poder
# correlacionar este CSV con el archivo de preguntas descartadas del filtro.)
tag = f"{args.rag_embed.replace(':','-')}___{args.rag_llm.replace(':','-')}"
if args.arch == "agentic":
    tag = f"{args.variant}___{tag}"
# Antes: rutas relativas (`f"ragas_official_..."`) — se guardaban en el cwd
# del subproceso (raíz del repo si lo lanza run_all.py), no en
# results/1_baseline/ como dice el mensaje de abajo. Encontrado y corregido
# el 2026-09-25 (ver docs/bitacoras/steps_given_2.md) al preparar la re-evaluación con un
# segundo juez independiente: los 2 CSV de las corridas anteriores a este
# fix se movieron a mano a results/1_baseline/.
# _results_dir ya se calculó arriba (sección del filtro) según --arch.
# encoding="utf-8-sig": agrega el BOM que Excel en Windows necesita para
# abrir un CSV con tildes/ñ sin mostrar caracteres corruptos al hacer
# doble-click. Sin esto el archivo igual es UTF-8 válido y Python/pandas
# lo leen bien (no afecta los resultados ni el juez RAGAS en nada) — es
# puramente para que se vea bien al abrirlo a mano en Excel.
out = _results_dir / f"ragas_official_{tag}_{ts}.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
latest = _results_dir / f"ragas_latest_{tag}.csv"
df.to_csv(latest, index=False, encoding="utf-8-sig")
print(f"\nGuardado en: {out}")
print(f"Copia 'última corrida' en: {latest}")
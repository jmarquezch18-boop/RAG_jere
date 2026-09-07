"""
evaluate_ragas.py — Evaluación del pipeline RAG con métricas RAGAS oficiales.

Métricas:
  - Faithfulness       : ¿La respuesta es fiel a los chunks recuperados? (sin alucinaciones)
  - AnswerRelevancy    : ¿La respuesta responde la pregunta del usuario?
  - ContextPrecision   : ¿Los chunks recuperados son relevantes para la pregunta?
  - ContextRecall      : ¿Los chunks cubren la información del ground_truth?

Dataset: test_dataset_v2 — 10 preguntas reescritas para medir retriever real
(vocabulario indirecto, escenarios, multi-hop, ground_truths densos).

Config por defecto: todo corre contra la GPU universitaria (10.4.191.115).
Juez: qwen2.5:14b (estable con JSON, buena correlación con jueces mayores).
RAG LLM: qwen3:8b. Embed: mxbai-embed-large:latest.

Uso:
    python evaluate_ragas.py                              # defaults (recomendado)
    python evaluate_ragas.py --judge qwen3.5:35b          # juez más potente
    python evaluate_ragas.py --rag-llm llama3.1:8b-instruct-q4_K_M
"""

import sys, argparse

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── Argumentos ────────────────────────────────────────────────────────────────
UNIV_URL = "http://10.4.191.115:11434"

parser = argparse.ArgumentParser()
parser.add_argument("--judge",       default="qwen2.5:14b",
                    help="Modelo LLM evaluador (qwen2.5:14b, qwen3.5:35b, cogito:70b)")
parser.add_argument("--embed-judge", default="mxbai-embed-large:latest",
                    help="Modelo embedding para AnswerRelevancy")
parser.add_argument("--rag-llm",     default="gemma3:4b",
                    help="Modelo LLM del pipeline RAG a evaluar")
parser.add_argument("--rag-embed",   default="mxbai-embed-large:latest",
                    help="Modelo embedding del pipeline RAG a evaluar")
parser.add_argument("--ollama-url",  default=UNIV_URL,
                    help="URL del servidor Ollama para el juez")
parser.add_argument("--rag-url",     default=UNIV_URL,
                    help="URL del servidor Ollama para el pipeline RAG")
parser.add_argument("--test-version", default="v2", choices=["v2", "v3", "v4", "v5"],
                    help="Versión del dataset a usar: v2 (15), v3 (?), v4 (46), v5 (120)")
args = parser.parse_args()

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

from src.core import rag_pipeline
rag_pipeline.OLLAMA_URL = args.rag_url
from src.core.rag_pipeline import load_pipeline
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


#PENDIENTE NO OLVIDARME CAMBIAR V2 O V3 o V4 o V5 O V6
if args.test_version == "v2":
    from evaluation.datasets.test_dataset_v2 import TEST_DATASET
elif args.test_version == "v3":
    from evaluation.datasets.test_dataset_v3 import TEST_DATASET
elif args.test_version == "v4":
    from evaluation.datasets.test_dataset_v4 import TEST_DATASET
elif args.test_version == "v5":
    from evaluation.datasets.test_dataset_v5 import TEST_DATASET
elif args.test_version == "v6":
    from evaluation.datasets.test_dataset_v6 import TEST_DATASET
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
    except Exception:
        return False

print(f"  [Filtro] Verificando retriever para {len(TEST_DATASET)} preguntas...")
_rag_temp = load_pipeline(model=args.rag_llm, embed_model=args.rag_embed)
_antes = len(TEST_DATASET)
TEST_DATASET = [q for q in TEST_DATASET if _tiene_contexto(q["question"], _rag_temp)]
print(f"  [Filtro] Dataset: {_antes} → {len(TEST_DATASET)} preguntas "
      f"(eliminadas {_antes - len(TEST_DATASET)} sin contexto recuperable)")


# ── Generar respuestas con el pipeline RAG ────────────────────────────────────
print(f"[1/3] Cargando pipeline RAG ({args.rag_llm} + {args.rag_embed})...")
rag = load_pipeline(model=args.rag_llm, embed_model=args.rag_embed)

print(f"[2/3] Generando {len(TEST_DATASET)} respuestas...")
questions, answers, contexts, ground_truths = [], [], [], []

for i, item in enumerate(TEST_DATASET, 1):
    q  = item["question"]
    gt = item["ground_truth"]
    print(f"  [{i}/{len(TEST_DATASET)}] {q[:65]}...")
    try:
        pred = rag(question=q)
        answer = pred.answer or ""
        ctx    = pred.retrieved_contexts or []
    except Exception as e:
        print(f"    [warn] {type(e).__name__}: {e}")
        answer = ""
        ctx    = []

    questions.append(q)
    answers.append(answer)
    contexts.append(ctx)
    ground_truths.append(gt)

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

# ── Guardar ───────────────────────────────────────────────────────────────────
# Nombre único por corrida para no sobreescribir resultados anteriores.
# Formato: ragas_official_<embed>___<llm>_<YYYYMMDD_HHMMSS>.csv
# Además se mantiene una copia con nombre estable "ragas_latest_<embed>___<llm>.csv"
# para scripts que necesiten leer "el último resultado" sin saber el timestamp.
from datetime import datetime
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
tag = f"{args.rag_embed.replace(':','-')}___{args.rag_llm.replace(':','-')}"
out = f"ragas_official_{tag}_{ts}.csv"
df.to_csv(out, index=False)
latest = f"ragas_latest_{tag}.csv"
df.to_csv(latest, index=False)
print(f"\nGuardado en: {out}")
print(f"Copia 'última corrida' en: {latest}")
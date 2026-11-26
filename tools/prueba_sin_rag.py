"""Prueba sin RAG (control) — ¿de verdad hace falta el RAG?

La base de conocimiento es UN solo documento (`data/pdfs/reference/Salud1_fuente.md`,
~41 mil caracteres ≈ 10-12 mil tokens). Eso cabe entero en la ventana de contexto de
gemma3:4b y de qwen3.5:4b. Si pegar el documento completo en el mensaje responde igual de
bien que el RAG, el jurado puede preguntar para qué el buscador, el reranker y la parte
agéntica. Este script mide eso con dos controles:

  sin_contexto        el modelo responde sin ningún documento. Se espera que salga mal:
                      demuestra que el modelo no sabe de Bienestar por sí solo.
  documento_completo  se le pega TODO el documento en el mensaje, sin buscar nada.

Para que la comparación sea justa usa lo mismo que la línea base: el mismo system prompt
(`_INSTRUCTIONS` de src/rag/baseline/rag_pipeline.py, leído del archivo sin importarlo),
el mismo generador (config.LLM_MODEL), la misma temperatura y el mismo máximo de tokens.
No usa los ejemplos few-shot (demos): fueron la causa de la fuga del teléfono de Área
Protegida (hallazgo 2026-10-12) y aquí no aportan nada.

IMPORTANTE — esto SÍ usa la GPU y tarda. Correr en el PC con Ollama:
  - Generar: ~5-10 s por pregunta con el documento completo (v2 = 15 preguntas ≈ 2-3 min
    por repetición; v5 ≈ 10 min por repetición).
  - Calificar con el juez oficial (qwen3:14b) es lo lento: el documento entero entra en el
    prompt del juez. Calcular ~1-2 min por pregunta. Empezar por v2, 1 repetición.

Paso 1 — generar respuestas (mismo formato de CSV que evaluate_ragas.py):
    python tools/prueba_sin_rag.py generar --modo documento_completo --test-version v2 --reps 1
    python tools/prueba_sin_rag.py generar --modo sin_contexto       --test-version v2 --reps 1

Paso 2 — calificarlas con el juez oficial:
    python tools/prueba_sin_rag.py calificar results/2_comparacion/sin_rag_documento_completo_v2_<ts>.csv

Paso 3 — para comparar contra el RAG con la misma vara, calificar answer_correctness
(respuesta vs. referencia) también en un CSV ya existente de cada sistema:
    python tools/prueba_sin_rag.py calificar results/1_baseline/ragas_official_..._20261019_164855.csv --solo-correctness

Métricas: answer_correctness (¿la respuesta coincide con la referencia? es la que decide
esta prueba), answer_relevancy y faithfulness (esta última solo en documento_completo:
sin contexto no hay contra qué verificar). context_precision/recall no aplican: no hay
recuperación. Las salidas van a results/2_comparacion/ (= config.RESULTS_COMPARISON_DIR).
"""

import argparse
import ast
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import config as _cfg  # exige OLLAMA_URL, igual que el resto del proyecto

OUT_DIR = Path(_cfg.RESULTS_COMPARISON_DIR)
KB_PATH = Path(_cfg.PDF_PATH)
NUM_CTX = 32768  # ventana de contexto pedida a Ollama (su valor por defecto cortaría el documento)


def _instrucciones_linea_base() -> str:
    """Lee _INSTRUCTIONS de la línea base sin importar el módulo (evita cargar dspy/chromadb)."""
    src = (ROOT / "src" / "rag" / "baseline" / "rag_pipeline.py").read_text(encoding="utf-8")
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "_INSTRUCTIONS":
            return ast.literal_eval(node.value)
    raise RuntimeError("No se encontró _INSTRUCTIONS en src/rag/baseline/rag_pipeline.py")


def _dataset(version: str) -> list:
    sys.path.insert(0, str(ROOT / "evaluation" / "datasets"))
    return __import__(f"test_dataset_{version}").TEST_DATASET


def generar(args):
    import ollama

    instrucciones = _instrucciones_linea_base()
    kb = KB_PATH.read_text(encoding="utf-8") if args.modo == "documento_completo" else ""
    preguntas = _dataset(args.test_version)
    if args.limite:
        preguntas = preguntas[: args.limite]
    cliente = ollama.Client(host=_cfg.OLLAMA_URL)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Modo {args.modo} · {args.test_version} ({len(preguntas)} preguntas) · {args.reps} rep · "
          f"modelo {args.model} · documento {len(kb)} caracteres")

    for rep in range(1, args.reps + 1):
        filas = []
        for i, item in enumerate(preguntas, 1):
            contexto = kb if kb else "(no se recuperó ningún contexto)"
            mensaje = (f"Contexto recuperado:\n{contexto}\n\n"
                       f"Historial de conversación:\n\n"
                       f"Pregunta del estudiante: {item['question']}")
            t0 = time.time()
            r = cliente.chat(
                model=args.model,
                messages=[{"role": "system", "content": instrucciones},
                          {"role": "user", "content": mensaje}],
                options={"temperature": _cfg.GEN_TEMPERATURE, "num_predict": _cfg.GEN_MAX_TOKENS,
                         "num_ctx": NUM_CTX},
            )
            lat = time.time() - t0
            filas.append(dict(question=item["question"],
                              retrieved_contexts=str([kb] if kb else []),
                              response=r["message"]["content"],
                              reference=item["ground_truth"],
                              latency_s=round(lat, 2)))
            print(f"  rep {rep} · {i}/{len(preguntas)} · {lat:.1f}s")
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta = OUT_DIR / f"sin_rag_{args.modo}_{args.test_version}_{args.model.replace(':', '-')}_{ts}.csv"
        pd.DataFrame(filas).to_csv(ruta, index=False, encoding="utf-8-sig")
        print(f"Guardado: {ruta}")


def calificar(args):
    import warnings
    warnings.filterwarnings("ignore")
    sys.path.insert(0, str(ROOT / "tools"))
    # Mismo juez con el mismo anti-wrapper que usan evaluate_ragas.py y el re-juez.
    from rejudge_with_second_judge import _JudgeLLM
    from langchain_ollama import OllamaEmbeddings
    from ragas import evaluate
    from ragas.metrics import Faithfulness, AnswerRelevancy
    from ragas.llms import LangchainLLMWrapper
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.run_config import RunConfig
    from datasets import Dataset
    try:
        from ragas.metrics import AnswerCorrectness
    except ImportError:
        AnswerCorrectness = None
        print("AVISO: esta versión de ragas no trae AnswerCorrectness; se omite esa métrica.")

    ruta = Path(args.csv_path)
    df = pd.read_csv(ruta, encoding="utf-8-sig")
    contextos = [ast.literal_eval(c) for c in df["retrieved_contexts"]]
    hay_contexto = any(len(c) > 0 for c in contextos)

    juez = LangchainLLMWrapper(_JudgeLLM(model=args.judge, base_url=_cfg.OLLAMA_URL,
                                         temperature=0, num_predict=4096, num_ctx=NUM_CTX))
    emb = LangchainEmbeddingsWrapper(OllamaEmbeddings(model=_cfg.JUDGE_EMBED, base_url=_cfg.OLLAMA_URL))

    metricas = []
    if AnswerCorrectness is not None:
        metricas.append(AnswerCorrectness(llm=juez, embeddings=emb))
    if not args.solo_correctness:
        metricas.append(AnswerRelevancy(llm=juez, embeddings=emb))
        if hay_contexto:
            metricas.append(Faithfulness(llm=juez))
    if not metricas:
        sys.exit("No hay métricas para calcular.")

    ds = Dataset.from_dict({"user_input": df["question"].tolist(), "response": df["response"].tolist(),
                            "retrieved_contexts": contextos, "reference": df["reference"].tolist()})
    print(f"Calificando {ruta.name} con {args.judge}: {[type(m).__name__ for m in metricas]}")
    res = evaluate(ds, metrics=metricas, raise_exceptions=False,
                   run_config=RunConfig(max_workers=1, timeout=900, max_retries=30))
    nuevo = res.to_pandas().rename(columns={"user_input": "question"})
    if "latency_s" in df.columns:
        nuevo["latency_s"] = df["latency_s"].values
    sufijo = "correctness" if args.solo_correctness else "calificado"
    salida = OUT_DIR / f"{ruta.stem}__{sufijo}_{args.judge.replace(':', '-')}.csv"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nuevo.to_csv(salida, index=False, encoding="utf-8-sig")
    cols = [c for c in ["answer_correctness", "answer_relevancy", "faithfulness", "latency_s"] if c in nuevo.columns]
    print(nuevo[cols].mean(numeric_only=True).round(3).to_string())
    print(f"Guardado: {salida}")


def main():
    ap = argparse.ArgumentParser(description="Prueba sin RAG (control)")
    sub = ap.add_subparsers(dest="paso", required=True)
    g = sub.add_parser("generar")
    g.add_argument("--modo", required=True, choices=["sin_contexto", "documento_completo"])
    g.add_argument("--test-version", default="v2", choices=["v2", "v5"])
    g.add_argument("--reps", type=int, default=1)
    g.add_argument("--model", default=_cfg.LLM_MODEL)
    g.add_argument("--limite", type=int, default=0, help="solo las primeras N preguntas (prueba rápida)")
    c = sub.add_parser("calificar")
    c.add_argument("csv_path")
    c.add_argument("--judge", default=_cfg.JUDGE_LLM)
    c.add_argument("--solo-correctness", action="store_true",
                   help="solo answer_correctness (para un CSV de un sistema RAG ya calificado)")
    args = ap.parse_args()
    generar(args) if args.paso == "generar" else calificar(args)


if __name__ == "__main__":
    main()

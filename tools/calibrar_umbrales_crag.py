"""Recolecta el score crudo del reranker (evaluador estilo CRAG) sobre las
93 preguntas reales, para poder elegir umbrales de verdad en vez de la
adivinanza inicial (AGENTIC_SCORE_HIGH/LOW en src/config.py).

NO corre el juez RAGAS — solo genera respuestas con el Agentic RAG y
guarda, por pregunta: el score máximo, la decisión que tomó (correcto/
ambiguo/incorrecto con los umbrales actuales) y si terminó usando HyDE.
Por eso esto tarda minutos, no horas (ver tools/medir_latencia_por_paso.py
para la misma lógica aplicada a latencia).

Uso:
    .venv\\Scripts\\python.exe tools\\calibrar_umbrales_crag.py
"""

import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.rag.agentic import load_agentic_pipeline

sys.path.insert(0, str(REPO / "evaluation" / "datasets"))
from test_dataset_v2 import TEST_DATASET as V2
from test_dataset_v5 import TEST_DATASET as V5

DATASETS = {"v2": V2, "v5": V5}


def main():
    import pandas as pd

    rag = load_agentic_pipeline()
    rows = []

    for version, dataset in DATASETS.items():
        print(f"=== {version} ({len(dataset)} preguntas) ===")
        for i, item in enumerate(dataset, start=1):
            q = item["question"]
            try:
                pred = rag(question=q)
                t = getattr(pred, "step_timings", {})
                row = {
                    "dataset": version,
                    "question": q,
                    "complexity": getattr(pred, "complexity", None),
                    "used_hyde": t.get("used_hyde"),
                    "crag_max_score": t.get("crag_max_score"),
                    "crag_decision": t.get("crag_decision"),
                    "n_llm_calls": t.get("n_llm_calls"),
                    "n_retriever_contexts": len(pred.retrieved_contexts or []),
                }
            except Exception as e:
                row = {
                    "dataset": version, "question": q, "complexity": None,
                    "used_hyde": None, "crag_max_score": None,
                    "crag_decision": f"ERROR: {type(e).__name__}: {e}",
                    "n_llm_calls": None, "n_retriever_contexts": None,
                }
            rows.append(row)
            print(f"  [{i}/{len(dataset)}] score={row['crag_max_score']} "
                  f"decision={row['crag_decision']} hyde={row['used_hyde']}")

    df = pd.DataFrame(rows)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = REPO / "results" / "2_agentic" / f"calibracion_crag_scores_{ts}.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")  # BOM: se abre bien en Excel

    scores = df["crag_max_score"].dropna()
    print("\n" + "=" * 70)
    print(f"DISTRIBUCIÓN DE SCORES ({len(scores)} preguntas con score válido)")
    print("=" * 70)
    print(scores.describe())
    print("\nPercentiles clave:")
    for p in [10, 25, 50, 75, 90]:
        print(f"  p{p}: {scores.quantile(p/100):.3f}")

    print(f"\nGuardado en: {out}")


if __name__ == "__main__":
    main()

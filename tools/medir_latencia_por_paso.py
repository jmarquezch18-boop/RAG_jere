"""Mide la latencia de CADA PASO del pipeline (routing, HyDE, embed+query,
boost/fusion, reranker, generación) sobre los datasets de evaluación.

A diferencia de evaluate_ragas.py, esto SOLO genera respuestas — no llama al
juez RAGAS (que es la parte lenta, ~80% del tiempo de una corrida completa).
Por eso corre en minutos, no en horas: ver steps_given_2.md (2026-09-26)
para la cuenta completa de por qué no hacía falta repetir el Paso 6.

Uso:
    .venv\\Scripts\\python.exe tools\\medir_latencia_por_paso.py

Guarda un CSV con una fila por (dataset, corrida, pregunta) y una columna
por paso, más un resumen impreso de medias por dataset.
"""

import sys
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src import config as _cfg
from src.rag.baseline.rag_pipeline import load_pipeline

sys.path.insert(0, str(REPO / "evaluation" / "datasets"))
from test_dataset_v2 import TEST_DATASET as V2
from test_dataset_v5 import TEST_DATASET as V5

DATASETS = {"v2": V2, "v5": V5}
REPS = 3
STEP_COLS = [
    "routing_s", "retrieval_total_s", "retrieval_hyde_hypothesis_s",
    "retrieval_embed_and_query_s", "retrieval_keyword_boost_fusion_s",
    "rerank_s", "postprocess_s", "generation_s", "total_s",
]


def main():
    import pandas as pd

    rag = load_pipeline(model=_cfg.LLM_MODEL, embed_model=_cfg.EMBED_MODEL)
    rows = []

    for version, dataset in DATASETS.items():
        for rep in range(1, REPS + 1):
            print(f"=== {version} corrida {rep}/{REPS} ({len(dataset)} preguntas) ===")
            for i, item in enumerate(dataset, start=1):
                q = item["question"]
                try:
                    pred = rag(question=q)
                    timings = getattr(pred, "step_timings", {})
                except Exception as e:
                    print(f"  [{i}/{len(dataset)}] ERROR: {type(e).__name__}: {e}")
                    timings = {}
                row = {"dataset": version, "run": rep, "question": q}
                for col in STEP_COLS:
                    row[col] = timings.get(col)
                rows.append(row)
                print(f"  [{i}/{len(dataset)}] total={row.get('total_s'):.1f}s"
                      if row.get("total_s") is not None else
                      f"  [{i}/{len(dataset)}] (sin timing, revisar error)")

    df = pd.DataFrame(rows)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = _cfg.RESULTS_BASELINE_DIR / f"latencia_por_paso_{ts}.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")  # BOM: se abre bien en Excel

    print("\n" + "=" * 70)
    print("RESUMEN — media por paso (segundos), por dataset")
    print("=" * 70)
    for version in DATASETS:
        sub = df[df["dataset"] == version]
        print(f"\n{version} ({len(sub)} filas = {len(DATASETS[version])} preguntas x {REPS} corridas)")
        for col in STEP_COLS:
            vals = sub[col].dropna()
            if len(vals):
                print(f"  {col:<32} {vals.mean():6.2f}s  (n={len(vals)})")

    print(f"\nGuardado en: {out}")


if __name__ == "__main__":
    main()

"""
eval_quick.py — Evaluación rápida con métricas token (sin LLM juez).
Uso:
    python eval_quick.py --test-version v4 --llm gemma3:4b --embed mxbai-embed-large:latest
"""
import sys, argparse, re
import pandas as pd

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ap = argparse.ArgumentParser()
ap.add_argument("--llm",          default="gemma3:4b")
ap.add_argument("--embed",        default="mxbai-embed-large:latest")
ap.add_argument("--ollama-url",   default="http://10.4.191.115:11434")
ap.add_argument("--test-version", default="v4",
                choices=["v2","v3","v4","v5","v6","v7"])
args = ap.parse_args()

import sys as _sys
import os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

from src.core import rag_pipeline as _rp
_rp.OLLAMA_URL = args.ollama_url
from src.core.rag_pipeline import load_pipeline

# Cargar dataset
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
elif args.test_version == "v7":
    from evaluation.datasets.test_dataset_v7 import TEST_DATASET

print(f"Dataset: test_dataset_{args.test_version} ({len(TEST_DATASET)} preguntas)")
print(f"LLM: {args.llm}  |  Embed: {args.embed}")
print(f"Ollama: {args.ollama_url}")

def normalize(text):
    if not text: return set()
    tokens = text.lower().split()
    cleaned = {re.sub(r"[^\w]", "", t) for t in tokens}
    return {t for t in cleaned if t}

def token_recall(ref, text):
    r = normalize(ref); t = normalize(text)
    return round(len(r & t) / len(r), 3) if r else 1.0

def hallucination(answer, contexts):
    ans = {t for t in normalize(answer) if len(t) >= 5}
    if not ans: return 0.0
    ctx = normalize(" ".join(contexts))
    return round(len(ans - ctx) / len(ans), 3)

print("\nCargando pipeline...")
rag = load_pipeline(model=args.llm, embed_model=args.embed)
print("Pipeline listo.\n")

rows = []
for i, item in enumerate(TEST_DATASET, 1):
    q  = item["question"]
    gt = item["ground_truth"]
    print(f"[{i}/{len(TEST_DATASET)}] {q[:70]}...")
    try:
        pred     = rag(question=q)
        answer   = pred.answer or ""
        contexts = pred.retrieved_contexts or []
    except Exception as e:
        print(f"  [warn] {type(e).__name__}: {e}")
        answer, contexts = "", []

    rows.append({
        "pregunta":           q[:80],
        "context_recall":     token_recall(gt, " ".join(contexts)),
        "answer_recall":      token_recall(gt, answer),
        "hallucination_rate": hallucination(answer, contexts),
        "chunks_k":           len(contexts),
    })

df = pd.DataFrame(rows)

print("\n" + "="*65)
print("RESULTADOS POR PREGUNTA")
print("="*65)
print(df.to_string(index=False))

print("\n" + "="*65)
print("PROMEDIOS")
print("="*65)
for col in ["context_recall","answer_recall","hallucination_rate"]:
    score = df[col].mean()
    if col == "hallucination_rate":
        status = "✓ OK" if score <= 0.30 else "✗ ALTO"
    else:
        status = "✓ PASS" if score >= 0.70 else "✗ FAIL"
    print(f"  {col:<35} {score:.3f}  {status}")

tag = f"{args.embed.replace(':','-')}___{args.llm.replace(':','-')}"
out = f"eval_quick_{args.test_version}_{tag}.csv"
df.to_csv(out, index=False)
print(f"\nGuardado en: {out}")

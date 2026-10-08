"""Re-evalúa un CSV de resultados ya generado con un SEGUNDO juez RAGAS
independiente, sin volver a generar respuestas (reusa question/contexts/
response/reference ya guardados). Ver steps_given_2.md (2026-09-25) para el
contexto: el juez oficial (`qwen3:14b`) y el modelo de generación
(`gemma3:4b`) ya son de familias distintas, así que no hay conflicto de
"se autocalifica" en la config actual — pero un segundo juez de una TERCERA
familia (Llama, no Qwen ni Gemma) sirve como validación cruzada: si dos
jueces independientes coinciden, el número es mucho más defendible en la
sustentación del TDG que confiar en un solo juez, por bueno que sea.

Uso:
    python tools/rejudge_with_second_judge.py \
        results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_<ts>.csv \
        --judge llama3.1:8b

Requiere que el modelo de --judge ya esté descargado en Ollama
(`ollama pull llama3.1:8b`) y el servidor corriendo (OLLAMA_URL).
"""

import argparse
import ast
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as _cfg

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

# Mismo anti-wrapper que evaluate_ragas.py, por consistencia de metodología
# entre el juez oficial y este segundo juez de validación cruzada.
_ANTI_WRAPPER = (
    "Eres un juez que evalúa respuestas RAG. "
    "NO eres una API REST. "
    "NUNCA envuelvas tu respuesta en objetos como {\"code\":...,\"message\":...,\"data\":...}. "
    "Devuelve ÚNICAMENTE el JSON exacto con los campos que se te piden, sin campos adicionales, "
    "sin metadatos y sin texto fuera del JSON."
)


class _JudgeLLM(ChatOllama):
    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=_ANTI_WRAPPER)] + list(messages)
        return super()._generate(messages, stop=stop, run_manager=run_manager, **kwargs)

    async def _agenerate(self, messages, stop=None, run_manager=None, **kwargs):
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=_ANTI_WRAPPER)] + list(messages)
        return await super()._agenerate(messages, stop=stop, run_manager=run_manager, **kwargs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path", help="CSV de resultados ya generado (de evaluate_ragas.py)")
    parser.add_argument("--judge", default="llama3.1:8b",
                         help="Segundo juez, de familia distinta al juez oficial y al RAG LLM")
    parser.add_argument("--embed-judge", default=_cfg.JUDGE_EMBED)
    parser.add_argument("--ollama-url", default=_cfg.OLLAMA_URL)
    args = parser.parse_args()

    src_path = Path(args.csv_path)
    df_orig = pd.read_csv(src_path, encoding="utf-8")
    contexts = [ast.literal_eval(c) for c in df_orig["retrieved_contexts"]]

    dataset = Dataset.from_dict({
        "user_input":         df_orig["question"].tolist(),
        "response":           df_orig["response"].tolist(),
        "retrieved_contexts": contexts,
        "reference":          df_orig["reference"].tolist(),
    })

    judge_llm = LangchainLLMWrapper(
        _JudgeLLM(model=args.judge, base_url=args.ollama_url, temperature=0, num_predict=4096)
    )
    judge_embeddings = LangchainEmbeddingsWrapper(
        OllamaEmbeddings(model=args.embed_judge, base_url=args.ollama_url)
    )

    print(f"Re-evaluando {src_path.name} con segundo juez: {args.judge}")
    result = evaluate(
        dataset,
        metrics=[
            Faithfulness(llm=judge_llm),
            AnswerRelevancy(llm=judge_llm, embeddings=judge_embeddings),
            ContextPrecision(llm=judge_llm),
            ContextRecall(llm=judge_llm),
        ],
        raise_exceptions=False,
        run_config=RunConfig(max_workers=1, timeout=600, max_retries=30),
    )

    df_new = result.to_pandas().rename(columns={"user_input": "question"})
    metric_cols = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]

    out_path = src_path.parent / f"{src_path.stem}__rejudged_{args.judge.replace(':', '-')}.csv"
    df_new.to_csv(out_path, index=False, encoding="utf-8-sig")  # BOM: se abre bien en Excel

    print("\n" + "=" * 70)
    print(f"COMPARACIÓN: juez original vs. {args.judge} (validación cruzada)")
    print("=" * 70)
    print(f"{'métrica':<22}{'juez original':>16}{'segundo juez':>16}{'diferencia':>14}")
    for col in metric_cols:
        orig = df_orig[col].mean(skipna=True)
        new = df_new[col].mean(skipna=True) if col in df_new.columns else float("nan")
        print(f"{col:<22}{orig:>16.3f}{new:>16.3f}{new - orig:>+14.3f}")
    print(f"\nGuardado en: {out_path}")
    print(
        "\nLectura sugerida: diferencias grandes (>0.10-0.15) en una métrica "
        "señalan que el resultado depende de qué juez se usó, no solo de la "
        "calidad real del RAG — vale la pena mencionarlo como limitación en "
        "el TDG si aparece. Diferencias chicas son buena señal de que el "
        "número del juez oficial es confiable."
    )


if __name__ == "__main__":
    main()

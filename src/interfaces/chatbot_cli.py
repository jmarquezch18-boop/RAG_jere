"""
chatbot_cli.py — Chatbot del Área de Salud en consola.

Alternativa a app.py (Streamlit). Útil para pruebas rápidas sin GUI.
Usa el mismo pipeline RAG, así que las respuestas son idénticas.

Uso:
    python chatbot_cli.py
    python chatbot_cli.py --llm llama3.1:8b-instruct-q4_K_M
    python chatbot_cli.py --show-contexts
"""

import sys
import os
import warnings
import logging

# Suprimir warnings de HF Hub y mensajes de carga
warnings.filterwarnings("ignore")
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("chromadb").setLevel(logging.ERROR)

import argparse
import textwrap
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.core import rag_pipeline
from src.core.rag_pipeline import load_pipeline

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── Defaults ─────────────────────────────────────────────────────────────────
UNIV_URL = "http://localhost:11434"

GREETING = (
    "¡Hola! Soy el asistente virtual del Área de Salud de la UNAL Sede La Paz.\n"
    "Puedo ayudarte con servicios médicos, pólizas, excusas médicas,\n"
    "portabilidad/EPS, salud mental y emergencias en campus.\n"
    "\n"
    "Escribe 'salir' para terminar, 'limpiar' para reiniciar la conversación.\n"
)


def wrap(text: str, width: int = 78) -> str:
    """Envuelve texto respetando saltos de línea existentes."""
    lines = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        lines.extend(textwrap.wrap(paragraph, width=width) or [""])
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm",        default="gemma3:4b")
    ap.add_argument("--embed",      default="mxbai-embed-large:latest")
    ap.add_argument("--ollama-url", default=UNIV_URL)
    ap.add_argument("--show-contexts", action="store_true",
                    help="Mostrar fragmentos del PDF usados en cada respuesta.")
    args = ap.parse_args()

    print("\n" + "═" * 78)
    print("  CHATBOT ÁREA DE SALUD — UNAL SEDE LA PAZ")
    print("═" * 78)
    print(f"  LLM       : {args.llm}")
    print(f"  Embedding : {args.embed}")
    print(f"  Ollama    : {args.ollama_url}")
    print("═" * 78)

    rag_pipeline.OLLAMA_URL = args.ollama_url
    print("\nCargando pipeline...")
    rag = load_pipeline(model=args.llm, embed_model=args.embed)
    print("Pipeline listo.\n")

    print("─" * 78)
    print(wrap(GREETING))
    print("─" * 78)

    history: list[dict] = []

    while True:
        try:
            user = input("\n\033[1;36mTú:\033[0m ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break

        if not user:
            continue

        if user.lower() in ("salir", "exit", "quit", "q"):
            print("\nHasta luego.")
            break

        if user.lower() in ("limpiar", "clear", "reset"):
            history = []
            print("\n[Conversación reiniciada]\n")
            continue

        history.append({"role": "user", "content": user})

        try:
            pred = rag(question=user, chat_history=history)
            answer = pred.answer or "(respuesta vacía)"
            contexts = pred.retrieved_contexts or []
            complexity = getattr(pred, "complexity", "?")
        except Exception as e:
            answer = f"[Error: {type(e).__name__}: {e}]"
            contexts = []
            complexity = "error"

        print(f"\n\033[1;32mAsistente\033[0m \033[2m[{complexity}]\033[0m")
        print(wrap(answer))

        if args.show_contexts and contexts:
            print("\n\033[2m─── Fragmentos consultados ────────────────────────────\033[0m")
            for i, ctx in enumerate(contexts[:5], 1):
                preview = ctx.strip().replace("\n", " ")[:200]
                print(f"\033[2m  [{i}] {preview}{'…' if len(ctx) > 200 else ''}\033[0m")

        history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    main()

"""
run_all.py — Un solo comando para TODO el pipeline.

Hace en orden:
  1. Verifica que los modelos Ollama estén disponibles en el servidor.
  2. Si la colección ChromaDB para el embed elegido no existe, ingesta.
  3. Corre RAGAS sobre el dataset elegido con los mejores modelos por defecto.
  4. Imprime un resumen legible y guarda el CSV.

Uso (lo normal — con test v2):
    python run_all.py

Cambiar a test v4 (46 preguntas) o v5 (120 preguntas):
    python run_all.py --test-version v4
    python run_all.py --test-version v5

Cambiar modelos:
    python run_all.py --rag-llm llama3.1:8b-instruct-q4_K_M --judge qwen3.5:35b --test-version v2
    python run_all.py --skip-ingest              # si ya ingestaste

El script está pensado para correr contra Ollama en localhost
(localhost:11434). Si vas a usar otro servidor, pasa --ollama-url.
"""

import sys
import time
import argparse
import subprocess
import requests
import chromadb

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── Defaults (Ollama local) ──────────────────────────────────────────────────
UNIV_URL     = "http://localhost:11434"
DEFAULT_LLM  = "gemma3:4b"
DEFAULT_EMB  = "mxbai-embed-large:latest"
DEFAULT_JUDGE = "qwen2.5:14b"
DEFAULT_JUDGE_EMB = "mxbai-embed-large:latest"
CHROMA_PATH  = "./data/vector_store/chroma_db"


def banner(msg: str, ch: str = "━") -> None:
    line = ch * 70
    print(f"\n{line}\n  {msg}\n{line}")


def check_ollama(url: str, required: list[str]) -> list[str]:
    """Devuelve lista de modelos requeridos que FALTAN en el servidor."""
    try:
        r = requests.get(f"{url}/api/tags", timeout=10)
        r.raise_for_status()
        available = {m["name"] for m in r.json().get("models", [])}
    except Exception as e:
        print(f"  [ERROR] No se pudo contactar a Ollama en {url}")
        print(f"          {type(e).__name__}: {e}")
        sys.exit(1)

    missing = []
    for req in required:
        # Match exacto o prefijo (ej. "qwen2.5:14b" vs "qwen2.5:14b-instruct-q4_K_M")
        if req in available or any(a.startswith(req.split(":")[0] + ":") for a in available if req in a):
            continue
        missing.append(req)
    return missing


def collection_exists(embed_model: str) -> bool:
    col_name = "salud_" + embed_model.replace("-", "_").replace(".", "_").replace(":", "_")
    try:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        names = [c.name for c in client.list_collections()]
        return col_name in names
    except Exception:
        return False


def run_ingest(embed_model: str, url: str) -> None:
    """Corre ingest.py con el modelo de embedding elegido."""
    banner(f"[1/2] INGEST — embed={embed_model}")
    # Sobrescribir OLLAMA_URL vía variable de entorno / env inline
    cmd = [sys.executable, "src/core/ingest.py", "--embed", embed_model]
    env_setter = f"import sys; sys.path.insert(0, '.'); from src.core import ingest; ingest.OLLAMA_URL='{url}'; ingest.ingest('{embed_model}')"
    result = subprocess.run(
        [sys.executable, "-c", env_setter],
        capture_output=False,
    )
    if result.returncode != 0:
        print("\n[ERROR] Ingest falló. Abortando.")
        sys.exit(1)


def run_eval(rag_llm: str, rag_embed: str, judge: str, judge_embed: str, url: str, test_version: str = "v2") -> None:
    """Corre evaluate_ragas.py con la config elegida."""
    banner(f"[2/2] RAGAS — rag-llm={rag_llm} | rag-embed={rag_embed} | judge={judge}")
    cmd = [
        sys.executable, "evaluation/evaluate_ragas.py",
        "--rag-llm",     rag_llm,
        "--rag-embed",   rag_embed,
        "--judge",       judge,
        "--embed-judge", judge_embed,
        "--ollama-url",  url,
        "--rag-url",     url,
        "--test-version", test_version,
    ]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("\n[ERROR] RAGAS falló.")
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rag-llm",     default=DEFAULT_LLM)
    ap.add_argument("--rag-embed",   default=DEFAULT_EMB)
    ap.add_argument("--judge",       default=DEFAULT_JUDGE)
    ap.add_argument("--judge-embed", default=DEFAULT_JUDGE_EMB)
    ap.add_argument("--ollama-url",  default=UNIV_URL)
    ap.add_argument("--test-version", default="v2", choices=["v2", "v3", "v4", "v5"],
                    help="Versión del dataset: v2 (15), v3 (?), v4 (46), v5 (120)")
    ap.add_argument("--skip-ingest", action="store_true",
                    help="Saltar ingesta (usar la colección ya existente).")
    ap.add_argument("--force-ingest", action="store_true",
                    help="Re-ingestar aunque la colección exista.")
    args = ap.parse_args()

    banner("PIPELINE RAG SALUD UNAL LA PAZ — run_all.py", ch="═")
    print(f"  Servidor Ollama : {args.ollama_url}")
    print(f"  RAG LLM         : {args.rag_llm}")
    print(f"  RAG embedding   : {args.rag_embed}")
    print(f"  Juez RAGAS      : {args.judge}")
    print(f"  Juez embedding  : {args.judge_embed}")
    print(f"  Test version    : {args.test_version}")

    # ── 0. Check de modelos en el servidor ───────────────────────────────────
    banner("[0/2] CHECK — modelos disponibles en Ollama")
    required = {args.rag_llm, args.rag_embed, args.judge, args.judge_embed}
    missing = check_ollama(args.ollama_url, list(required))
    if missing:
        print(f"  [WARN] Faltan modelos en {args.ollama_url}:")
        for m in missing:
            print(f"         - {m}")
        print(f"\n         Ejecuta en el servidor:")
        for m in missing:
            print(f"         ollama pull {m}")
        print("\n  ¿Continuar de todos modos? [y/N] ", end="")
        try:
            ans = input().strip().lower()
        except EOFError:
            ans = "n"
        if ans != "y":
            sys.exit(1)
    else:
        print("  Todos los modelos están disponibles.")

    # ── 1. Ingest (si es necesario) ──────────────────────────────────────────
    if args.skip_ingest:
        print("\n  [skip-ingest] Saltando ingesta.")
    elif args.force_ingest or not collection_exists(args.rag_embed):
        run_ingest(args.rag_embed, args.ollama_url)
    else:
        print(f"\n  Colección para '{args.rag_embed}' ya existe en ChromaDB → skip.")
        print("  (usá --force-ingest para re-ingestar)")

    # ── 2. Eval RAGAS ────────────────────────────────────────────────────────
    t0 = time.time()
    run_eval(args.rag_llm, args.rag_embed, args.judge, args.judge_embed, args.ollama_url, args.test_version)
    elapsed = time.time() - t0

    banner(f"LISTO — tiempo eval: {elapsed:.1f}s", ch="═")
    print("  Archivo CSV: ragas_official_<embed>___<llm>.csv")
    print("  Revisa los promedios por métrica arriba.")
    print()


if __name__ == "__main__":
    main()

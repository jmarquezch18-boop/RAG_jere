"""
config.py — Fuente ÚNICA de configuración del pipeline RAG del Área de Salud.

Antes de esta limpieza, los modelos, la URL de Ollama y las rutas estaban
repetidos —con valores distintos— en rag_pipeline.py, ingest.py, run_all.py,
evaluate_ragas.py, app.py y chatbot_cli.py. Ahora todos importan de aquí.

Para cambiar la configuración base (p. ej. de "Campo B" a "Campo A"): editar
SOLO este archivo y re-ingestar.

    from src import config
    print(config.as_dict())

Ver docs/bitacoras/LIMPIEZA_DE_JUAN.md para el contexto completo.
"""

from __future__ import annotations

import os
from pathlib import Path

# Raíz del repo = carpeta que contiene src/ (este archivo vive en src/config.py).
ROOT = Path(__file__).resolve().parents[1]

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN ACTIVA — "Campo B"
#
# Es lo único reproducible hoy sin re-ingestar: la colección que está en disco
# es `salud_mxbai_embed_large_latest` (62 chunks) y es lo que los runners y las
# interfaces traían por defecto. Coincide con MANUAL_USUARIO.md.
#
# ── Alternativa "Campo A" (INFORMEs 03/04/05 y docs/herencia_herrera/ENTENDIENDO_EL_PROYECTO.md) ──
#   LLM_MODEL   = "qwen2.5:14b"
#   EMBED_MODEL = "qwen3-embedding:4b"      # -> colección salud_qwen3_embedding_4b
#   JUDGE_EMBED = "nomic-embed-text:latest"
#   Métricas de referencia checkpoint 04 (15 preguntas, media de 3 corridas):
#     faithfulness 0.819 / answer_relevancy 0.759 / context_precision 0.940 /
#     context_recall 0.904
#   Requiere una re-ingesta:  python src/core/ingest.py --embed qwen3-embedding:4b
#
# Adoptar "Campo A" solo si el documento de grado de Herrera Acuña se compromete
# explícitamente con esa configuración (pendiente de verificar por Juan).
# ─────────────────────────────────────────────────────────────────────────────

# Modelos ────────────────────────────────────────────────────────────────────
# RAMA agentic-v1-anterior-modelos-nuevos (2026-11-05, generador cambiado a
# qwen3.5:4b el 2026-11-09): mismo tamaño que antes, generaciones más nuevas.
# Gemma3:4b -> qwen3.5:4b (feb-2026, open-weight, pensante pero con el
# razonamiento desactivado por defecto en este tamaño — think=False en
# _make_lm lo deja inerte igual; se descartó SparkLLM/Spark-X2.6-4B por
# requerir verificación adicional de licencia/soporte antes de usarlo en el
# informe final). Reranker BAAI/bge-reranker-v2-m3 -> Qwen/Qwen3-Reranker-0.6B
# (mismo contrato CrossEncoder de sentence-transformers, ya validado en la
# rama agentic-v3-modelos-nuevos del 2026-10-14 — no necesita cambios de
# código más allá del activation_fn de CrossEncoderReranker, ver
# rag_pipeline.py). Afecta a baseline Y agentic por igual (son la misma
# constante) — a propósito: esta rama no busca mantener la comparación justa
# con baseline, busca medir qué tan bueno puede llegar a ser el Agentic
# rápido con mejores piezas. No correr --arch baseline sobre esta rama para
# el informe final.
LLM_MODEL: str = "qwen3.5:4b"                 # generación de la respuesta final
HYDE_MODEL: str = "llama3.2:latest"          # hipótesis HyDE (3B, solo velocidad)
EMBED_MODEL: str = "mxbai-embed-large:latest"  # embeddings de ingesta y retrieval
RERANK_MODEL: str = "Qwen/Qwen3-Reranker-0.6B"  # cross-encoder local (0.6B)

# Juez RAGAS (evaluación) ────────────────────────────────────────────────────
# Cambiado de qwen2.5:14b a qwen3:14b el 2026-09-24 (decisión de Juan) — ver
# docs/bitacoras/LIMPIEZA_DE_JUAN.md §12 para el motivo (riesgo de sesgo del juez, punto 7
# de §10, sin resolver desde el checkpoint 05 de Herrera Acuña).
JUDGE_LLM: str = "qwen3:14b"
JUDGE_EMBED: str = "mxbai-embed-large:latest"

# Servidor Ollama ───────────────────────────────────────────────────────────
# SIN valor por defecto a propósito: cada máquina (PC local, túnel a la GPU
# universitaria, etc.) usa una URL distinta y hardcodearla fue una de las
# causas de irreproducibilidad. Hay que exportarla:
#     export OLLAMA_URL=http://localhost:11434
OLLAMA_URL: str = os.environ.get("OLLAMA_URL", "")
if not OLLAMA_URL:
    raise RuntimeError(
        "Falta la variable de entorno OLLAMA_URL.\n"
        "Defínela antes de correr el pipeline, por ejemplo:\n"
        "    export OLLAMA_URL=http://localhost:11434\n"
        "    export OLLAMA_URL=http://<ip-gpu-universidad>:11434"
    )

# Rutas (absolutas, ancladas a la raíz del repo — funcionan desde cualquier CWD)
PDF_PATH: str = str(ROOT / "data" / "pdfs" / "reference" / "Salud1_fuente.md")
# CAMBIADO 2026-10-19: fuente editable .md (ver docs/A_arquitecturas_rag/Validacion_Yency_2026-10-15.md)
# reemplaza al Salud1.pdf original — contenido corregido y validado por Yency (Actividad 1.2).
# El .pdf viejo se deja en el repo como referencia histórica, ya no se ingesta por defecto.
CHROMA_PATH: str = str(ROOT / "data" / "vector_store" / "chroma_db")

# Resultados por frente (Frente A del TDG). Cada arquitectura escribe en su carpeta;
# la comparación (Actividad 2.3) va en RESULTS_COMPARISON_DIR.
RESULTS_BASELINE_DIR = ROOT / "results" / "1_baseline"      # Obj. 1: RAG clásico heredado
RESULTS_AGENTIC_DIR = ROOT / "results" / "2_agentic"        # Obj. 2: Agentic RAG
RESULTS_COMPARISON_DIR = ROOT / "results" / "2_comparacion"  # Act. 2.3

# Retrieval ─────────────────────────────────────────────────────────────────
TOP_K: int = 6                  # chunks que llegan al LLM tras el rerank
RERANK_POOL_K: int = 20         # pool de candidatos que ve el cross-encoder
HYDE_COS_THRESHOLD: float = 0.55  # coseno mínimo hipótesis↔pregunta para usar HyDE

# Generación ────────────────────────────────────────────────────────────────
GEN_TEMPERATURE: float = 0.1
GEN_MAX_TOKENS: int = 1200
HYDE_MAX_TOKENS: int = 256

# Timeout por llamada individual a Ollama (no por pipeline completo). Sin
# esto, un Ollama colgado (modelo cargando, GPU saturada) deja la llamada
# esperando indefinidamente. 120s da margen holgado: el peor total_s
# registrado en corridas reales (warm) fue 38.2s (ver
# results/1_baseline/latencia_por_paso_*.csv), y esto es por-llamada, no
# por-pipeline — cubre con margen hasta un cold start de modelo.
LLM_TIMEOUT_S: int = 120

# Agentic RAG — variante A1-rápida (Objetivo 2, Actividad 2.1/2.2) ───────────
# Ver docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md §12 para el diseño
# completo. Usa el score crudo del cross-encoder (BAAI/bge-reranker-v2-m3,
# CrossEncoderReranker.score()) como evaluador estilo CRAG, sin llamada LLM
# extra, para decidir si re-recuperar o pedirle al verificador LLM que mire.
#
# CALIBRADO el 2026-10-07 con datos reales (tools/calibrar_umbrales_crag.py,
# 82 preguntas con score válido de v2+v5, ver
# results/2_agentic/calibracion_crog_scores_*.csv). Los valores anteriores
# (HIGH=2.0, LOW=-3.0) asumían que bge-reranker-v2-m3 devuelve logits crudos
# sin acotar — ERA UN SUPUESTO EQUIVOCADO: en esta instalación el score
# siempre cae entre 0 y 1 (min medido 0.009, max 0.9999). Con HIGH=2.0 era
# matemáticamente IMPOSIBLE que algo calificara como "correcto" — el 100%
# de las preguntas caía en "ambiguo" sin importar qué tan buena fuera la
# recuperación, lo que probablemente explica la caída de context_recall en
# la primera corrida formal (ver docs/A_arquitecturas_rag/
# 2.3_comparacion_resultados.md). Distribución real medida:
#   p10=0.235  p25=0.817  p50=0.945  p75=0.992  p90=0.999
# Con los nuevos umbrales, aprox. el 60-70% de las preguntas (score >= 0.90)
# sintetiza directo sin pasar por el Verificador, y solo el ~10% más bajo
# (score < 0.30) dispara re-recuperación automática — el resto (~20-30%)
# sigue yendo al Verificador, que es el comportamiento que se buscaba desde
# el diseño original. Pendiente: volver a correr la comparación formal
# (Actividad 2.3) con estos umbrales y ver si el recall mejora.
AGENTIC_VERIFIER_MODEL: str = "llama3.2:latest"   # mismo modelo que ya usa HyDE
AGENTIC_SCORE_HIGH: float = 0.90   # score >= esto → "correcto", sintetizar directo
AGENTIC_SCORE_LOW: float = 0.30    # score < esto → "incorrecto", re-recuperar con HyDE
AGENTIC_MAX_RERETRIEVALS: int = 1  # tope duro de re-recuperaciones por pregunta

# Ingesta / chunking ────────────────────────────────────────────────────────
MAX_CHUNK_CHARS_DEFAULT: int = 2500
MAX_CHUNK_CHARS_BY_MODEL: dict[str, int] = {
    "mxbai-embed-large": 1400,
    "mxbai-embed-large:latest": 1400,
}
FINE_GRAIN_CHARS: int = 1500     # secciones de salud mental / DSR
FINE_GRAIN_KEYWORDS: tuple[str, ...] = (
    # salud mental / bienestar
    "mental", "psico", "escucha", "vital", "suicid", "ansied", "estres",
    "emocion", "duelo", "crisis", "bienestar",
    # derechos sexuales y reproductivos
    "sexual", "reproductiv", "planificacion", "dsr", "anticoncep",
    "ginecolog", "embarazo",
)

# Evaluación ────────────────────────────────────────────────────────────────
DEFAULT_TEST_VERSION: str = "v2"       # test_dataset_v2 (15 preguntas)
TEST_VERSIONS: tuple[str, ...] = ("v2", "v5")  # únicos datasets que existen en disco


def collection_name(embed_model: str = EMBED_MODEL) -> str:
    """Nombre de la colección ChromaDB para un modelo de embedding dado.

    Reemplaza guiones, puntos y dos-puntos por '_'. Antes esta lógica estaba
    duplicada en rag_pipeline.py, ingest.py y run_all.py.
    """
    return "salud_" + embed_model.replace("-", "_").replace(".", "_").replace(":", "_")


def as_dict() -> dict:
    """Config completa como dict, para loguear al inicio de cada corrida."""
    return {
        "llm_model": LLM_MODEL,
        "hyde_model": HYDE_MODEL,
        "embed_model": EMBED_MODEL,
        "rerank_model": RERANK_MODEL,
        "judge_llm": JUDGE_LLM,
        "judge_embed": JUDGE_EMBED,
        "ollama_url": OLLAMA_URL,
        "pdf_path": PDF_PATH,
        "chroma_path": CHROMA_PATH,
        "collection": collection_name(),
        "top_k": TOP_K,
        "rerank_pool_k": RERANK_POOL_K,
        "hyde_cos_threshold": HYDE_COS_THRESHOLD,
        "gen_temperature": GEN_TEMPERATURE,
        "gen_max_tokens": GEN_MAX_TOKENS,
        "default_test_version": DEFAULT_TEST_VERSION,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(as_dict(), indent=2, ensure_ascii=False))

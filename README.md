# Chatbot RAG — Área de Salud, UNAL Sede La Paz

Sistema de **Retrieval-Augmented Generation** que responde preguntas de
estudiantes sobre los servicios del Área de Salud del campus (convalidación de
excusas médicas, póliza de accidentes, portabilidad de EPS, salud mental,
derechos sexuales y reproductivos, emergencias en campus).

El conocimiento sale de un PDF oficial (`data/pdfs/reference/Salud1.pdf`)
indexado en ChromaDB; la generación corre 100 % local vía Ollama.

> Este repositorio es la **línea base** del sistema heredado (desarrollado por
> Herrera Acuña), limpiado para ser reproducible y poder compararlo con un RAG
> nuevo. El detalle de qué se cambió y por qué está en
> [`docs/bitacoras/LIMPIEZA_DE_JUAN.md`](docs/bitacoras/LIMPIEZA_DE_JUAN.md).

---

## Mapa del trabajo de grado

Este repo sostiene un trabajo de grado (pasantía, 2026-2S) con **dos frentes**.
Plan resumido: [`docs/0_plan/plan_trabajo_grado.md`](docs/0_plan/plan_trabajo_grado.md). **Qué falta por hacer: [`PENDIENTES.md`](PENDIENTES.md).**

| Frente | Qué se hace | Objetivo | Documentación | Estado |
|---|---|---|---|---|
| **A. Arquitecturas RAG** | Medir la línea base (RAG clásico) y compararla con un Agentic RAG multi-agente usando RAGAS | 1 y 2 | [`docs/A_arquitecturas_rag/`](docs/A_arquitecturas_rag/) | Línea base medida; Agentic RAG sin iniciar |
| **B. Mensajería** | Requisitos, normativa y prototipo de conexión con WhatsApp; hoja de ruta a producción | 3 | [`docs/B_mensajeria/`](docs/B_mensajeria/) | Sin iniciar |
| Transversal | Informe final de pasantía | 4 | [`docs/informe_final/`](docs/informe_final/) | En curso |

El código y los resultados que hay hoy (abajo) corresponden a la **línea base del
Frente A**. Estado detallado: [`docs/0_plan/RESUMEN_CONSOLIDADO_TDG.md`](docs/0_plan/RESUMEN_CONSOLIDADO_TDG.md).

---

## Arquitectura (resumen)

```
PDF oficial ──► Docling (parser) ──► chunking por sección ──► embeddings (Ollama)
                                                                    │
                                                                    ▼
                                                               ChromaDB
Pregunta ──► router ──► HyDE retriever ──► cross-encoder reranker ──► LLM (Ollama) ──► respuesta
```

- **Recuperación:** router heurístico + HyDE (hipótesis + búsqueda dual) +
  reranker `BAAI/bge-reranker-v2-m3` (pool 20 → top 6).
- **Generación:** DSPy `Predict` con system prompt de 11 reglas + 5 few-shot demos.
- **Evaluación:** RAGAS (faithfulness, answer relevancy, context precision/recall)
  con un LLM juez.

Explicación extendida: [`ENTENDIENDO_EL_PROYECTO.md`](docs/herencia_herrera/ENTENDIENDO_EL_PROYECTO.md)
y [`DOCUMENTACION_PROYECTO.md`](docs/herencia_herrera/DOCUMENTACION_PROYECTO.md).

---

## Configuración

**Toda** la configuración (modelos, rutas, parámetros) vive en un único archivo:
[`src/config.py`](src/config.py). Para cambiar el LLM, el embedding, `TOP_K`, etc.,
se edita ahí y nada más.

La URL de Ollama **no** está hardcodeada: se toma de la variable de entorno
`OLLAMA_URL` (los scripts fallan con un mensaje claro si falta).

```bash
export OLLAMA_URL=http://localhost:11434            # Ollama local
# export OLLAMA_URL=http://<ip-gpu>:11434           # servidor remoto
python src/config.py                                # ver la config activa
```

Configuración activa por defecto ("Campo B"):

| | valor |
|---|---|
| LLM generación | `gemma3:4b` |
| LLM HyDE | `llama3.2:latest` |
| Embedding | `mxbai-embed-large:latest` |
| Reranker | `BAAI/bge-reranker-v2-m3` |
| Juez RAGAS | `qwen2.5:14b` + `mxbai-embed-large:latest` |

---

## Instalación

```bash
python -m venv .venv && source .venv/bin/activate     # o: conda create -n bot python=3.10
pip install -r requirements.txt
```

Modelos en Ollama:

```bash
ollama pull gemma3:4b
ollama pull llama3.2:latest
ollama pull mxbai-embed-large:latest
ollama pull qwen2.5:14b        # solo para evaluar con RAGAS
```

---

## Uso

```bash
export OLLAMA_URL=http://localhost:11434

# 1. Ingestar el PDF (una vez, o si cambia el PDF)
python src/core/ingest.py

# 2a. Chatbot web
streamlit run src/interfaces/app.py            # http://localhost:8501

# 2b. Chatbot en terminal
python src/interfaces/chatbot_cli.py --show-contexts

# 3. Evaluar con RAGAS
python run_all.py --skip-ingest --test-version v2      # 15 preguntas
python run_all.py --skip-ingest --test-version v5      # 78 preguntas
```

Resultados en `results/1_baseline/` (ver su `README.md`).

---

## Estructura

```
src/config.py            configuración única (modelos, rutas, carpetas de resultados)
src/core/                ingest.py (ingesta, compartida por todas las arquitecturas)
src/rag/baseline/        rag_pipeline.py — RAG clásico heredado (Frente A, Obj. 1)
src/rag/agentic/         Agentic RAG multi-agente, variante A1-rápida (Frente A, Obj. 2)
src/channels/            prototipo de conexión con Google Chat (Frente B, Obj. 3)
src/interfaces/          app.py (Streamlit), chatbot_cli.py (CLI)
evaluation/              evaluate_ragas.py + datasets/ (compartido: mismas condiciones para todo)
tests/                   pruebas unitarias (pytest, no necesitan Ollama/ChromaDB — ver tests/README.md)
tools/                   utilidades one-off (no forman parte del pipeline)
data/                    PDF fuente + ChromaDB
results/1_baseline/      CSV RAGAS de la línea base (resultados oficiales del Paso 6)
results/2_agentic/       resultados del Agentic RAG
results/2_comparacion/   comparación entre arquitecturas (Act. 2.3) — por llenar
results/historico/       corridas no reproducibles e informes del sistema heredado
docs/                    plan, frentes A/B, informe final, bitácoras, herencia (ver docs/README.md)
run_all.py               orquestador (ingesta + evaluación)
```

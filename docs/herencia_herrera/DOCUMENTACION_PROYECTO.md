# Documentación de Arquitectura - Sistema RAG Área de Salud UNAL La Paz

**Estado:** Producción (única ruta activa)
**Última reescritura completa:** 2026-09-10 (ver nota de historial al final)

---

## Tabla de Contenidos

1. [Visión General](#visión-general)
2. [Arquitectura del Sistema](#arquitectura-del-sistema)
3. [Componentes Principales](#componentes-principales)
4. [Fuente de Datos](#fuente-de-datos)
5. [Comandos y Flujos](#comandos-y-flujos)
6. [Modelos y Configuración](#modelos-y-configuración)
7. [Evaluación RAGAS](#evaluación-ragas)
8. [Troubleshooting](#troubleshooting)
9. [Notas Operacionales](#notas-operacionales)
10. [Historial de este documento](#historial-de-este-documento)

---

## Visión General

Sistema de Retrieval-Augmented Generation (RAG) que responde preguntas sobre
los servicios del Área de Salud de la Universidad Nacional de Colombia, Sede
de La Paz (pólizas, excusas médicas, convalidaciones, salud mental, crisis,
portabilidad, etc.), a partir de un PDF institucional.

**Características clave:**
- Ingesta de PDF con extracción de secciones (Docling) y chunking adaptativo
- Recuperación híbrida (BM25 + embeddings) con HyDE y reranking cross-encoder
- Generación con DSPy sobre un system prompt fijo, con streaming
- Evaluación de calidad con RAGAS (Faithfulness, AnswerRelevancy,
  ContextPrecision, ContextRecall)
- Interfaces: Streamlit (`app.py`) y CLI (`chatbot_cli.py`)

> Toda la configuración (modelos, rutas, parámetros) vive en un único lugar:
> **`src/config.py`**. Este documento describe la arquitectura; para el
> detalle de qué cambió durante la limpieza de reproducibilidad y por qué, ver
> **`LIMPIEZA_DE_JUAN.md`**; para instrucciones paso a paso de uso, ver
> **`MANUAL_USUARIO.md`**.

---

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────┐
│              CAPA DE PRESENTACIÓN                        │
│  Streamlit (src/interfaces/app.py)                       │
│  CLI (src/interfaces/chatbot_cli.py)                      │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│           CAPA DE ORQUESTACIÓN RAG                       │
│  src/rag/baseline/rag_pipeline.py                                │
│  - HyDE Retriever                                        │
│  - CrossEncoderReranker (BAAI/bge-reranker-v2-m3)         │
│  - DSPy Modules (SaludSignature)                          │
│  - System prompt fijo (_INSTRUCTIONS)                     │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────┴───────────────────────────────────────┐
│           CAPA DE DATOS Y EMBEDDINGS                     │
├─────────────────────────────────────────────────────────┤
│ ChromaDB (data/vector_store/chroma_db/)                  │
│ └─ Colección activa: salud_mxbai_embed_large_latest       │
│                                                          │
│ Ollama (URL en la variable de entorno OLLAMA_URL)        │
│ └─ Modelos: ver src/config.py                             │
└─────────────────────────────────────────────────────────┘
```

---

## Componentes Principales

### 1. `src/core/ingest.py` — Ingesta de PDF

Procesa el PDF, extrae secciones estructuradas con Docling, divide en chunks
adaptativos, genera embeddings y almacena en ChromaDB.

**Parámetros:**
- `--embed`: modelo de embedding Ollama (default: `src/config.py:EMBED_MODEL`)
- `--pdf`: ruta al PDF a indexar (default: `src/config.py:PDF_PATH`)
- `--dry-run`: solo parsea y lista secciones, no toca Ollama ni ChromaDB
- `--ollama-url`: si se omite, usa la variable de entorno `OLLAMA_URL`

**Chunking:**
- Respeta límites de secciones (no mezcla contenido de secciones distintas)
- Chunking fino (1500 chars) para salud mental y DSR (`config.FINE_GRAIN_KEYWORDS`)
- Divide por párrafos, luego por oraciones si hace falta
- Detección y reparación de títulos truncados

### 2. `src/rag/baseline/rag_pipeline.py` — Orquestación RAG

Core del sistema. Recuperación híbrida, reranking y generación.

- `HyDERetriever`: genera hipótesis, búsqueda híbrida, boosts contextuales
- `CrossEncoderReranker`: `BAAI/bge-reranker-v2-m3` para priorizar chunks
- `SaludSignature` / `SaludRAG`: módulo DSPy y clase principal (soporta sync y streaming)
- System prompt: literal `_INSTRUCTIONS` en este mismo archivo (no se carga
  desde un `.txt`)

### 3. `evaluation/evaluate_ragas.py` — Evaluación de Calidad

Ejecuta métricas RAGAS sobre un dataset de prueba.

**Métricas:** Faithfulness, AnswerRelevancy, ContextPrecision, ContextRecall.

**Datasets en disco:**
- `test_dataset_v2.py`: 15 preguntas curadas manualmente
- `test_dataset_v5.py`: 78 preguntas (alta granularidad)

(`v3`/`v4` existieron en el sistema heredado pero fueron archivados — ver
`LIMPIEZA_DE_JUAN.md` §7 — y no son datasets soportados hoy.)

### 4. `src/interfaces/app.py` — Frontend Streamlit

- Historial de chat persistente en sesión
- Carga de pipeline RAG (caché de recurso), lee modelo/embedding de `src/config.py`
- Banner de emergencias, sidebar colapsable

---

## Fuente de Datos

**PDF:** `data/pdfs/reference/Salud1.pdf`
**Colección ChromaDB (config activa):** `salud_mxbai_embed_large_latest` (62 chunks)

**Contenido:** 45 secciones — Área Protegida, pólizas (accidentes, auxilios),
portabilidad y movilidad, excusas médicas e incapacidades, crisis de salud
mental, orientación y consultas.

---

## Comandos y Flujos

### Flujo completo (primera vez)

```bash
cd Main/
export OLLAMA_URL=http://localhost:11434        # o la URL/túnel que corresponda

python src/core/ingest.py                        # ingesta con la config activa
python evaluation/evaluate_ragas.py --test-version v2
streamlit run src/interfaces/app.py               # probar en UI
```

### Flujo rápido (iteración, sin reingestar)

```bash
python evaluation/evaluate_ragas.py --test-version v2 --rag-llm llama3.1:latest
```

### Orquestación con un solo comando (`run_all.py`)

```bash
python run_all.py --skip-ingest --test-version v2
python run_all.py --skip-ingest --test-version v5
python run_all.py --force-ingest --test-version v2   # reingesta forzada
```

Ver `MANUAL_USUARIO.md` para la lista completa de flags de cada script
(`ingest.py`, `evaluate_ragas.py`, `run_all.py`, `chatbot_cli.py`) con
ejemplos.

---

## Modelos y Configuración

Toda la configuración vive en `src/config.py`. Para verla:

```bash
export OLLAMA_URL=http://localhost:11434
python src/config.py
```

`src/config.py` trae activa la configuración **"Campo B"** (`gemma3:4b` +
`mxbai-embed-large`) — es la única reproducible hoy sin re-ingestar. Existe
una alternativa **"Campo A"** (`qwen2.5:14b` + `qwen3-embedding:4b`)
documentada en un bloque comentado del mismo archivo; adoptarla depende de
confirmar contra el documento de grado de Herrera Acuña cuál es la
configuración oficial (pendiente, ver `LIMPIEZA_DE_JUAN.md` §2).

**ChromaDB:** ruta `data/vector_store/chroma_db/`, persistencia en disco.

**Ollama:** URL obligatoria por variable de entorno `OLLAMA_URL` (sin
default hardcodeado — ver `LIMPIEZA_DE_JUAN.md` §4, Paso 1).

---

## Evaluación RAGAS

### Métricas

1. **Faithfulness** — ¿la respuesta es fiel al contexto recuperado? (0-1, umbral ≥ 0.70)
2. **AnswerRelevancy** — ¿la respuesta responde la pregunta? (0-1, umbral ≥ 0.70)
3. **ContextPrecision** — ¿el contexto recuperado es relevante? (0-1, umbral ≥ 0.70)
4. **ContextRecall** — ¿el contexto cubre el ground truth? (0-1, umbral ≥ 0.70)

### Resultados de referencia

Los promedios por LLM (Campo B, embedding `mxbai-embed-large`) están en
**`results/1_baseline/README.md`**, que se regenera junto con los CSV — no
se duplican aquí para evitar que los números queden desactualizados. Las
métricas de referencia congeladas con media ± rango sobre 3 corridas se
registran en `LIMPIEZA_DE_JUAN.md` §9 (Paso 6, pendiente).

### Generación de datasets de prueba

```bash
python tools/build_external_dataset.py --version 5
```

Utilidad one-off (ver `tools/`), no es parte del pipeline de producción.

---

## Troubleshooting

### ChromaDB: colección no encontrada

```
Error: Collection [salud_...] does not exist
```
**Solución:** reingestar con el embedding correcto: `python src/core/ingest.py --embed mxbai-embed-large:latest`

### Ollama: conexión rechazada / variable de entorno faltante

```
RuntimeError: Falta la variable de entorno OLLAMA_URL.
```
**Solución:** `export OLLAMA_URL=http://localhost:11434` (o la URL del servidor que corresponda) antes de correr cualquier script.

### Modelo no disponible

```
Error: Ollama responde 404: el modelo '...' no está instalado
```
**Solución:** `ollama pull <modelo>` en el servidor Ollama que estés usando.

---

## Notas Operacionales

1. **ChromaDB persistente:** los chunks se almacenan en `data/vector_store/chroma_db/` y no se pierden entre ejecuciones.
2. **Evaluación larga:** el dataset v5 (78 preguntas) toma más tiempo que v2 (15 preguntas); usar v2 para testing rápido.
3. **Dimensiones de embedding:** `mxbai-embed-large` = 1024 dims.
4. **Historial conversacional:** `app.py` mantiene historial en sesión Streamlit; se limpia al reiniciar.
5. **Backup de colecciones:** copiar `data/vector_store/chroma_db/` completa.

---

## Historial de este documento

**2026-09-10:** Reescritura completa. La versión anterior describía un
diseño de **dos rutas** — esta (UNAL La Paz) y una segunda para la
**Universidad Ean** (carpeta `db_externos1/`, prompts `prompt1.txt` /
`prompt2.txt`, flags `--folder` / `--chunk-size` / `--system-prompt`). Se
eliminó esa sección completa porque **nunca existió en el código**: no hay
ni un solo `--folder`, `--chunk-size` o `--system-prompt` en `ingest.py`,
`rag_pipeline.py`, `evaluate_ragas.py` ni `run_all.py` (verificado por
grep). Era documentación aspiracional/histórica de un diseño de dos
instituciones que no se implementó; solo la ruta UNAL La Paz corre hoy. La
decisión de dejar la integración fuera de alcance del TDG ya estaba tomada
por Juan en el Paso 3 de la limpieza (`LIMPIEZA_DE_JUAN.md` §5); esta
reescritura solo alinea la documentación con esa decisión y con el código
real. Los archivos `docs/herencia_herrera/prompt1_UNAL.txt` y
`docs/herencia_herrera/prompt2_EAN.txt` se conservan como referencia histórica de
esos prompts, pero no los carga ningún script (el prompt real es el literal
`_INSTRUCTIONS` en `rag_pipeline.py`).

Para el detalle completo del cambio y qué más se tocó en la limpieza de
reproducibilidad, ver `LIMPIEZA_DE_JUAN.md`.

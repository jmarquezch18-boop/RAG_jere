# LIMPIEZA DE JUAN — Bitácora de reproducibilidad del sistema base

> Registro de **todos** los cambios hechos sobre el sistema heredado de Herrera
> Acuña ("Ronald") para dejar una **línea base limpia y reproducible** contra la
> cual comparar el nuevo RAG (Objetivo 1 del TDG).
>
> Regla: nada se toca sin anotarlo aquí, con **fecha** y **motivo**.

---

## 1. Objetivo

El sistema heredado no es reproducible tal como está:

- La configuración (modelos LLM, embeddings, URL de Ollama, rutas) está dispersa
  en globals de módulo y `argparse` defaults, con **valores contradictorios**
  entre archivos y entre la documentación.
- ~40 % de los CSV de `results/evaluations/` **no se pueden regenerar**: sus
  datasets fueron borrados o su colección de ChromaDB no está en disco.
- Hay scripts muertos, corridas rotas guardadas como válidas, y dos "versiones"
  del sistema descritas en paralelo en los `.md`.

Meta de esta limpieza:

1. **Una sola configuración** central (`src/config.py`), sin literales sueltos.
2. Separar lo reproducible de lo que no lo es, sin borrar historial.
3. Documentación (`.md`) alineada con el código.
4. Métricas de referencia registradas con media ± rango sobre 3 corridas.
5. Todo congelado en git con tags.

---

## 2. Configuración congelada (línea base)

> **PENDIENTE**: Juan debe confirmar contra el documento de grado de Herrera
> Acuña cuál es la configuración oficial. Hasta entonces se asume el "Campo B"
> (lo único reproducible hoy sin re-ingestar).

| Componente | Valor (Campo B, activo) | Alternativa (Campo A, si el TDG lo exige) |
|---|---|---|
| LLM generación | `gemma3:4b` | `qwen2.5:14b` |
| LLM HyDE | `llama3.2:latest` | `llama3.2:latest` |
| Embedding | `mxbai-embed-large:latest` | `qwen3-embedding:4b` |
| Colección ChromaDB | `salud_mxbai_embed_large_latest` (62 chunks) | `salud_qwen3_embedding_4b` (re-ingesta) |
| Reranker | `BAAI/bge-reranker-v2-m3` | idem |
| Juez RAGAS (LLM) | `qwen2.5:14b` | `qwen2.5:14b` |
| Juez RAGAS (embed) | `mxbai-embed-large:latest` | `nomic-embed-text:latest` |
| Servidor Ollama | variable de entorno `OLLAMA_URL` (obligatoria) | idem |
| PDF fuente | `data/pdfs/reference/Salud1.pdf` | idem |
| ChromaDB path | `data/vector_store/chroma_db` | idem |
| TOP_K / RERANK_POOL_K | 6 / 20 | idem |
| Datasets de evaluación | `test_dataset_v2` (15) · `test_dataset_v5` (78) | idem |

---

## 3. Cómo reproducir la línea base

```bash
cd Main/
export OLLAMA_URL=http://localhost:11434        # o el túnel/IP de la GPU

# (solo si se adopta el Campo A) re-ingesta
# python src/core/ingest.py --embed qwen3-embedding:4b

# evaluación — 3 corridas por dataset
python run_all.py --skip-ingest --test-version v2
python run_all.py --skip-ingest --test-version v5
```

Resultados en `results/evaluations/ragas_official_<embed>___<llm>_<timestamp>.csv`.

---

## 4. Registro de cambios

### 2026-09-07 — Paso 0: snapshot y bitácora

- **`git init`** en `Main/` (antes no era repo). Motivo: punto de retorno antes
  de tocar nada.
- Commit `Estado heredado sin tocar` en rama `master`, tag
  **`baseline-herrera-original`**. Es el sistema tal como se entregó.
- Rama de trabajo **`limpieza-juan`** creada a partir de ese commit. Todo el
  trabajo de limpieza vive aquí.
- Nuevo: **`.gitignore`** (excluye `__pycache__`, `*.pyc`, entornos virtuales).
- Nuevo: **`LIMPIEZA_DE_JUAN.md`** (este archivo).

_Nada de código o datos modificado en este paso._

---

## 5. Archivos eliminados / movidos

_(se completa en el Paso 3)_

## 6. Cambios de código

_(se completa en los Pasos 1–2)_

## 7. Datasets y colecciones

_(se completa en el Paso 4)_

## 8. Métricas de referencia registradas

_(se completa en el Paso 6, tras confirmar la config con el TDG)_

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

> **ACTUALIZADO — 2026-09-16**: se revisó el informe final de pasantía de
> Herrera Acuña. **El documento no menciona ni compromete una configuración
> de modelos específica** — no aparece `qwen2.5:14b`, `qwen3-embedding:4b`,
> `mxbai-embed-large` ni `gemma3:4b` como decisión formal del entregable;
> describe el sistema en términos generales (arquitectura RAG clásica,
> base vectorial, prompt engineering) sin fijar el stack como parte de lo
> entregado. **No existe entonces una fuente externa que dirima Campo A vs
> Campo B.** La decisión de cuál es la línea base oficial sigue sin tomar y
> queda enteramente en manos de Juan — no hay más documento que consultar.
> Hasta que se decida, se sigue asumiendo el **Campo B** (lo único
> reproducible hoy sin re-ingestar). Ver §10 para el veredicto completo de
> disposición para comparación.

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

### 2026-09-07 — Preparación para GitHub

- **Historia reescrita** (`git filter-branch`): se eliminó
  `src/integration/webhook.py` de **todos** los commits porque contenía un token
  real de Meta/WhatsApp hardcodeado (`WHATSAPP_TOKEN`, `VERIFY_TOKEN`,
  `PHONE_NUMBER_ID`). Los hashes de commit cambiaron; el tag
  `baseline-herrera-original` se recreó sobre el baseline sin ese archivo.
  Verificado: `git log --all -p | grep` del token → 0 coincidencias.
  **Acción externa pendiente de Juan: revocar ese token en el panel de Meta.**
- Nuevo `README.md` en la raíz del repo.
- `config/.claude/settings.local.json` deja de trackearse (`.gitignore`).
- `limpieza-juan` fusionada a `master`.
- Repositorio remoto: **privado** en GitHub.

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

### 2026-09-07 — Paso 1: config central `src/config.py` (archivo nuevo)

- Nuevo módulo **`src/config.py`**: fuente única de modelos, rutas y parámetros.
  Valores = "Campo B" (lo reproducible hoy). "Campo A" documentado en un bloque
  comentado.
- `OLLAMA_URL` **sin valor por defecto**: se lee de la variable de entorno
  `OLLAMA_URL`; si falta, `config.py` lanza `RuntimeError` con instrucciones.
  Motivo: la URL hardcodeada (4 valores distintos en el repo) era la causa
  principal de irreproducibilidad.
- `PDF_PATH` y `CHROMA_PATH` pasan a ser **rutas absolutas** ancladas a la raíz
  del repo (`Path(__file__).parents[1]`). Antes eran relativas al CWD y los
  scripts fallaban si no se corrían exactamente desde `Main/`.
- `PDF_PATH` corregido: apunta a `data/pdfs/reference/Salud1.pdf` (ubicación
  real). El default anterior `./Salud1.pdf` estaba roto.
- Función única `collection_name()` (antes duplicada en `rag_pipeline.py`,
  `ingest.py` y `run_all.py`).

### 2026-09-07 — Paso 2: los scripts conservados importan de `config.py`

Refactor **sin cambiar el comportamiento del pipeline** (mismos modelos, mismos
parámetros; solo cambia de dónde se leen).

| Archivo | Cambio |
|---|---|
| `src/core/rag_pipeline.py` | Bloques de config (`:142-157`, `:1068-1070`) → alias de `config`. Literales sueltos reemplazados: temperatura, `max_tokens`, `max_tokens` de HyDE, umbral coseno HyDE (`0.55`), opciones de streaming. Se mantienen los nombres de módulo (`OLLAMA_URL`, etc.) para no romper el patrón `rag_pipeline.OLLAMA_URL = ...`. |
| `src/core/ingest.py` | Bloque de config (`:37-63`) → alias de `config`. Añadido bootstrap de `sys.path` para permitir `from src import config` al correr `python src/core/ingest.py`. |
| `run_all.py` | Defaults → `config`. Eliminado el `UNIV_URL` engañoso. `run_ingest`/`run_eval` pasan `OLLAMA_URL` por entorno al subproceso. `--test-version` `choices=["v2","v5"]` (antes `v2,v3,v4,v5` con v3/v4 inexistentes). |
| `evaluation/evaluate_ragas.py` | Defaults de argparse → `config`. `choices` de `--test-version` = `["v2","v5"]`; ramas de import de dataset reducidas a v2/v5. |
| `src/interfaces/app.py` | `OLLAMA_URL`/`LLM_MODEL`/`EMBED_MODEL` → `config`. |
| `src/interfaces/chatbot_cli.py` | Defaults de argparse → `config`; eliminado `UNIV_URL`. |

Constante muerta `DEFAULT_LLM` de `rag_pipeline.py:147` eliminada (estaba en el
bloque reemplazado).

Verificación: `python -m py_compile` OK en los 6 archivos;
`OLLAMA_URL=... python src/config.py` imprime la config; `grep` de literales de
modelo/URL fuera de `config.py` → 0 en la ruta reproducible (quedan solo en
`webhook.py`, `eval_quick.py`, `evaluate.py`, `build_external_dataset.py`, que se
mueven/archivan en el Paso 3).

---

## 5. Archivos eliminados / movidos

### 2026-09-07 — Paso 3

**Eliminado** (recuperable en el tag `baseline-herrera-original`):

- `src/integration/` completo (`webhook.py`) — integración WhatsApp (Meta Cloud
  API + ngrok). Fuera del alcance del TDG. Decisión de Juan.

**Movido a `_archive/deprecated_scripts/`** (código muerto):

- `evaluation/evaluate.py` — evaluación por solapamiento de tokens, superada por
  `evaluate_ragas.py`. No lo importaba nadie.
- `evaluation/eval_quick.py` — casi-duplicado de `evaluate_ragas.py` con default
  `--test-version v4` (crasheaba, no existe v4).

**Movido a `tools/`** (utilidades one-off, no son parte del pipeline):

- `src/utils/build_external_dataset.py` → `tools/` — generó los datasets v3/v4/v5.
  Se conserva como procedencia.
- `src/utils/generate_pdf.py` → `tools/` — convierte `DOCUMENTACION_PROYECTO.md`
  a PDF. Cosmético.
- `src/utils/` queda vacío y se elimina.

**Movido a `_archive/comandos/`**:

- `comandos/*.pdf` (3 archivos) — "comandos del proyecto", obsoletos (rutas viejas).

**Movido a `docs/referencia/`** (huérfanos, no los cargaba ningún `.py`):

- `config/prompts/prompt1.txt` → `docs/referencia/prompt1_UNAL.txt`
- `config/prompts/prompt2.txt` → `docs/referencia/prompt2_EAN.txt`
- El system prompt real sigue siendo el literal `_INSTRUCTIONS` en
  `src/core/rag_pipeline.py`. Estos `.txt` solo sirven de referencia.
- `config/prompts/` queda vacío y se elimina.

## 6. Cambios de código

Ver entradas del §4 (Pasos 1–2). Resumen: toda la configuración de la ruta
reproducible (`rag_pipeline`, `ingest`, `run_all`, `evaluate_ragas`, `app`,
`chatbot_cli`) se lee ahora de `src/config.py`.

### 2026-09-22 — Instrumentación de latencia + persistencia del filtro dinámico

Cambios en `evaluation/evaluate_ragas.py`, preparando el terreno para el
Paso 6 (aún sin correr, requiere la máquina con Ollama):

- **Latencia por pregunta**: se cronometra cada llamada a `rag(question=q)`
  con `time.perf_counter()` y se agrega la columna `latency_s` al CSV de
  salida (antes solo `run_all.py` cronometraba la corrida completa — el
  Objetivo 1 del TDG pide "latencia promedio" como métrica de referencia y
  no existía por pregunta). También se imprime la media en la sección
  `PROMEDIOS`.
- **Explicación del conteo inconsistente de v5 (punto 5 de §10, resuelto):**
  el "filtro dinámico" (línea ~138) hace un retrieval de prueba por cada
  pregunta y descarta las que no recuperan ningún chunk — así se explica el
  78→67 de `v5` (11 preguntas sin contexto recuperable con el embedding
  actual). No es un bug; es intencional, documentado en el propio código
  desde antes de esta limpieza. Antes solo se imprimía en pantalla y se
  perdía; ahora se guarda en
  `results/evaluations/filtro_descartadas_<version>_<embed>_<timestamp>.txt`
  con la lista exacta de preguntas descartadas, correlacionada por timestamp
  con el CSV de esa misma corrida — para poder revisar en el Paso 6 si esas
  11 preguntas son legítimamente no respondibles desde el PDF o si señalan
  un problema de retrieval/chunking.

## 7. Datasets y colecciones

### Estado actual
- **Colección ChromaDB en disco**: solo `salud_mxbai_embed_large_latest` (62 chunks).
- **Datasets en disco**: `test_dataset_v2.py` (15 preguntas), `test_dataset_v5.py` (78).
  `v3`/`v4` viven en `_archive/deprecated_scripts/` (2002 / 2414 líneas). `v6`/`v7`
  nunca existieron.

### 2026-09-07 — Paso 4: higiene de `results/evaluations/`

- Nueva carpeta **`results/evaluations/_no_reproducible/`** con 15 CSV movidos ahí
  + su `README.md` (motivo por archivo):
  - 7 CSV con embedding `qwen3-embedding:4b` o `nomic-embed-text` → su colección no
    está en disco.
  - 7 CSV con `n` ∈ {38, 46, 88} → su dataset fue borrado.
  - `ragas_model_comparison.csv` → esquema token-overlap muerto, ~75 % vacío.
  - (incluye la corrida rota `gemma3-4b_20260516_184514`, CP=CR=0, que además era n=46).
- **38 CSV conservados** en `results/evaluations/` (todos `mxbai-embed-large`,
  n ∈ {15, 67}) + nuevo `README.md` con tabla de promedios por LLM y el comando
  para regenerarlos.
- `results/reports/informes/` **no se toca**: son checkpoints históricos con su
  `INFORME.md`. Se documenta en el README que los checkpoints 01–03 usan un v2 de
  10 preguntas y el 04 usa el Campo A → no reproducibles hoy.

> Si Juan adopta el **Campo A** tras revisar el TDG: devolver los 5 CSV
> `qwen3-embedding-4b___qwen2.5-14b*` de `_no_reproducible/` a `results/evaluations/`
> tras re-ingestar.

## 8. Reconciliación de documentación

### 2026-09-07 — Paso 5 (parcial)

- **`MANUAL_USUARIO.md`**: árbol de directorios actualizado (añade `src/config.py`,
  `tools/`, `docs/referencia/`, `LIMPIEZA_DE_JUAN.md`; quita `integration/webhook.py`,
  `eval_quick.py`, `evaluate.py`, `config/prompts/`). Añadido paso obligatorio
  `export OLLAMA_URL=...` y `python src/config.py`. URLs internas de la GPU de los
  ejemplos → `$OLLAMA_URL`. Ruta del PDF corregida a `data/pdfs/reference/`.
  Quitada la mención "WebHook".
- **`docs/DOCUMENTACION_PROYECTO.md`**: banner al inicio marcándolo como
  parcialmente desactualizado (describe una "Ruta 2 / Universidad Ean" y flags
  `--folder` / `--chunk-size` / `--system-prompt` que no existen) y apuntando a
  `src/config.py`, `LIMPIEZA_DE_JUAN.md` y `MANUAL_USUARIO.md` como fuentes de
  verdad. Corregido el rótulo de la corrida "v5 78 preguntas" (era de 46) y la
  afirmación "test_dataset_v5 ~120 preguntas" (son 78).

### 2026-09-10 — Paso 5: reescritura completa de `docs/DOCUMENTACION_PROYECTO.md`

- Reescrito a fondo. Se eliminó la sección "Ruta 2: Bienestar Universitario
  EAN" (carpeta `db_externos1/`, `prompt2.txt`, flags `--folder`,
  `--chunk-size`, `--system-prompt`) porque nunca existió en el código —
  verificado por grep: cero coincidencias de esos flags en `ingest.py`,
  `rag_pipeline.py`, `evaluate_ragas.py`, `run_all.py`. Era documentación
  aspiracional de un diseño de dos instituciones nunca implementado. La
  decisión de scope (solo UNAL La Paz) ya estaba tomada por Juan en el Paso 3
  (§5); esto solo alinea el documento con esa decisión y con el código real.
  Motivo completo y detalle en la nota de historial al final de
  `docs/DOCUMENTACION_PROYECTO.md`.
- El resto del documento (arquitectura, comandos, flags) se corrigió contra
  el código real (`src/config.py`, `ingest.py`, `evaluate_ragas.py`,
  `run_all.py`) en vez de reescribirse a mano; las métricas de referencia se
  dejaron de duplicar ahí y apuntan a `results/evaluations/README.md`.
- **`docs/DOCUMENTACION_PROYECTO.pdf` quedó desactualizado** (generado en
  mayo, antes de esta reescritura). `tools/generate_pdf.py` requiere
  `reportlab`, no instalado en este entorno — pendiente regenerarlo cuando
  se tengan las dependencias (junto con el Paso 6, en la máquina con el
  entorno completo).
- `docs/referencia/prompt1_UNAL.txt` y `prompt2_EAN.txt` se conservan sin
  cambios (ninguno lo carga el código; son solo referencia histórica).

### 2026-09-22 — `ENTENDIENDO_EL_PROYECTO.md` reconciliado

Movido de fuera del repo (`jere/`, un nivel arriba de `Main/`, sin git) a
`docs/referencia/ENTENDIENDO_EL_PROYECTO.md`, ya trackeado. Se le añadió un
banner al inicio marcándolo como documento histórico del "Campo A"
(`qwen2.5:14b` + `qwen3-embedding:4b`) y remitiendo a la decisión de §11
(Campo B). El cuerpo NO se reescribió — sigue siendo la explicación más
detallada de la arquitectura del pipeline (routing, HyDE, reranker, DSPy),
que no cambió con la decisión de Campo A/B; solo los nombres de los modelos
de generación/embedding quedaron desactualizados (ya señalado en el banner).
La sección §7 (integración WhatsApp) también quedó marcada como histórica —
esa integración se eliminó en el Paso 3.

---

## 9. Métricas de referencia registradas

**Corridas:** 3× `test_dataset_v2` (15 preguntas) + 3× `test_dataset_v5` (78
preguntas), 2026-09-25, máquina con GPU NVIDIA RTX A5000 (24 GB) — que es el
propio servidor de la universidad (confirmado por el usuario). Config:
`gemma3:4b` (generación) + `mxbai-embed-large:latest` (embeddings) + juez
`qwen3:14b`. Sin errores en las 6 corridas (los 2 intentos previos, el mismo
día, fallaron 100% por un problema de infraestructura ajeno al RAG — ver
`steps_given_2.md`, sección 2026-09-25, para el diagnóstico completo).

### v2 — 15 preguntas (media ± rango sobre 3 corridas)

| Métrica | Corrida 1 | Corrida 2 | Corrida 3 | Media | Rango |
|---|---|---|---|---|---|
| faithfulness | 0.827 | 0.843 | 0.743 | **0.804** | 0.100 |
| answer_relevancy | 0.593 | 0.624 | 0.629 | **0.615** | 0.036 |
| context_precision | 0.779 | 0.753 | 0.757 | **0.763** | 0.026 |
| context_recall | 0.881 | 0.938 | 0.833 | **0.884** | 0.105 |
| latency_s | 17.8 | 18.0 | 17.9 | **17.9** | 0.2 |

### v5 — 78 preguntas (media ± rango sobre 3 corridas)

| Métrica | Corrida 1 | Corrida 2 | Corrida 3 | Media | Rango |
|---|---|---|---|---|---|
| faithfulness | 0.818 | 0.843 | 0.873 | **0.845** | 0.055 |
| answer_relevancy | 0.664 | 0.667 | 0.656 | **0.662** | 0.011 |
| context_precision | 0.817 | 0.797 | 0.806 | **0.807** | 0.020 |
| context_recall | 0.855 | 0.867 | 0.870 | **0.864** | 0.015 |
| latency_s | 17.4 | 15.9 | 15.9 | **16.4** | 1.5 |

**Lectura rápida:** `answer_relevancy` es la única métrica bajo el umbral de
0.70 en ambos datasets (✗ en el propio output del script) — el chatbot
recupera y es fiel al contenido correcto (faithfulness, context_recall
altos), pero según el juez no siempre responde directamente lo que se
preguntó. Punto a investigar en el análisis, no asumir que es un problema
del retriever.

**CSV fuente:**
`results/evaluations/ragas_official_mxbai-embed-large-latest___gemma3-4b_20260925_{115637,123949,132136}.csv`
(v2, corridas 1-3) y `..._{140448,164738,192451}.csv` (v5, corridas 1-3).

**`git rev-parse HEAD`:** `a63711adbc899e3ac5c4993de49b510f314615f6` —
**con caveat:** esta corrida se hizo con cambios sin commitear encima de ese
commit (el shim de `ragas`, el cambio de juez en `config.py`, el fix de
rutas y el logging del error real en `evaluate_ragas.py` — ver
`steps_given_2.md`). El hash de arriba NO representa por sí solo el código
exacto usado; hace falta commitear esos cambios para que el tag
`baseline-limpio-v1` sea reproducible de verdad. Pendiente de que el usuario
lo pida (no se commitea/taguea sin pedido explícito).

**Backup del vector store:** copiado a
`data/vector_store/chroma_db_backup_baseline-limpio-v1/` el 2026-09-25.

### Validación cruzada con segundo juez independiente (2026-09-25)

Se re-evaluaron las mismas respuestas ya generadas (sin volver a correr el
RAG) con un segundo juez de familia distinta a `qwen3:14b` y a `gemma3:4b`:
**`llama3.1:8b`**, sobre la corrida 3 de cada dataset. Ver
`tools/rejudge_with_second_judge.py`.

| Métrica | v2 — juez oficial | v2 — llama3.1:8b | diferencia | v5 — juez oficial | v5 — llama3.1:8b | diferencia |
|---|---|---|---|---|---|---|
| faithfulness | 0.743 | 0.715 | -0.028 | 0.873 | 0.652 | **-0.221** |
| answer_relevancy | 0.629 | 0.747 | **+0.118** | 0.656 | 0.870 | **+0.214** |
| context_precision | 0.757 | 0.927 | **+0.170** | 0.806 | 0.903 | +0.097 |
| context_recall | 0.833 | 0.928 | +0.094 | 0.870 | 0.881 | +0.011 |

**Esto no es un checkbox resuelto — es un hallazgo real que hay que discutir
en el TDG:**

1. **`answer_relevancy` cambia de veredicto según el juez.** Con
   `qwen3:14b` quedó bajo el umbral de 0.70 (✗) en ambos datasets — la
   lectura hasta ahora era "el chatbot no siempre responde lo que se
   preguntó". Con `llama3.1:8b`, el mismo conjunto de respuestas queda
   *arriba* de 0.70 (0.747 y 0.870) — o sea, un juez dice que hay un
   problema y el otro dice que no. La conclusión "el chatbot tiene un
   problema de relevancia" **depende de qué juez se usó**, no es un hecho
   sólido todavía.
2. **`faithfulness` en v5 tiene una discrepancia grande y en la dirección
   contraria** (-0.221): `llama3.1:8b` califica más respuestas como
   posiblemente inventadas (no fieles al contexto) que `qwen3:14b`. Esto
   también merece mención — no hay forma de saber, sin revisión humana de
   una muestra, cuál juez tiene razón.
3. **`context_recall` es la métrica más estable entre jueces** (diferencia
   de solo 0.011-0.094) — es la que más confianza puede tener el TDG como
   número "duro".

**Recomendación para la sustentación:** presentar ambos jueces como lo que
son — dos estimaciones, no un valor absoluto — y usar la magnitud de estas
diferencias como evidencia honesta de las limitaciones de "LLM como juez"
en evaluación RAG, en vez de reportar un solo número sin más contexto.

CSV completos:
`results/evaluations/ragas_official_..._20260925_132136__rejudged_llama3.1-8b.csv`
(v2) y `..._20260925_192451__rejudged_llama3.1-8b.csv` (v5).

### Cómo se hará (Paso 6)

```bash
cd Main/
export OLLAMA_URL=http://localhost:11434       # o la IP de la GPU universitaria
conda activate bot                              # entorno con las dependencias

# (solo si el TDG obliga al Campo A) editar src/config.py y:
# python src/core/ingest.py --embed qwen3-embedding:4b

python src/core/ingest.py                       # verifica que reproduce la colección
python run_all.py --skip-ingest --test-version v2     # x3
python run_all.py --skip-ingest --test-version v5     # x3
```

Registrar aquí: tabla de las 4 métricas (media ± rango sobre 3 corridas) para v2
y v5, el `git rev-parse HEAD`, y copiar `data/vector_store/chroma_db/` a un
backup. Luego `git tag baseline-limpio-v1`.

---

## 10. Veredicto de disposición para comparación (Objetivo 1 → Objetivo 2)

**Fecha:** 2026-09-16
**Pregunta:** ¿está el sistema heredado listo para correr la comparación
contra el nuevo RAG (Objetivo 2 del TDG)?

**Veredicto: no todavía.** Revisión completa del repo (`config.py`, pipeline,
datasets, resultados) más el informe final de Herrera Acuña. Lo que falta
resolver, de más a menos bloqueante:

1. ~~**Configuración Campo A vs Campo B sin resolver.**~~ **Resuelto en §11
   (2026-09-21):** se adopta Campo B. Ver ahí la evidencia.
2. ~~**Paso 6 (métricas de referencia congeladas) no se ha corrido.**~~
   **Resuelto el 2026-09-25:** las 3×v2 + 3×v5 corridas se ejecutaron sin
   errores (dos intentos previos el mismo día fallaron por un problema de
   infraestructura, no del RAG — ver `steps_given_2.md`). Tabla completa de
   resultados en §9. **El tag `baseline-limpio-v1` sigue sin ponerse** —
   requiere primero commitear los cambios sin trackear (ver caveat en §9),
   pendiente de que el usuario lo pida explícitamente.
3. ~~**Sin instrumentación de latencia.**~~ **Resuelto en código
   (2026-09-22, ver §6) y con datos reales desde el 2026-09-25 (§9):**
   `evaluate_ragas.py` ya cronometra cada pregunta y guarda `latency_s` en
   el CSV.
4. **Sin mecanismo de satisfacción en piloto controlado.** También pedido
   como métrica de referencia (Actividad 1.3) y no existe ningún
   instrumento (encuesta, rating) en el código para capturarlo. Pendiente.
5. ~~**`v5` con conteo inconsistente.**~~ **Explicado (2026-09-22, ver §6):**
   es el filtro dinámico de `evaluate_ragas.py` (descarta preguntas sin
   contexto recuperable), no un bug. Ahora queda registrado en un archivo
   por corrida en vez de perderse en la consola. Pendiente de criterio: al
   correr el Paso 6, revisar si esas ~11 preguntas son legítimamente no
   respondibles desde el PDF.
6. **Ground_truth del conjunto de evaluación sin validar con Yency Cardoso**
   (tutora, Área de Salud) — pendiente, ver conversación de Actividad 1.2.
   Gestión humana, no depende del repo.
7. **Riesgo de sesgo del juez RAGAS sin resolver.** `qwen2.5:14b` actúa como
   juez y, en algunas configuraciones, también como modelo de generación
   evaluado. Señalado como pendiente por el propio Herrera Acuña en el
   checkpoint 05 (§ "Pendientes opcionales"); nunca se hizo la validación
   cruzada con un juez independiente. Pendiente.

**Lo que sí está resuelto:** pipeline centralizado en `config.py`,
comandos reproducibles (`run_all.py`), historial git limpio con tag de
snapshot original, datasets de evaluación existentes y documentados,
arnés RAGAS funcional con historial de 5 checkpoints, decisión Campo A/B
(§11), instrumentación de latencia y explicación del filtro v5 (§6).

**Siguiente acción concreta:** correr el Paso 6 de verdad (punto 2) en la
máquina con Ollama + entorno — es el único bloqueante que queda sin resolver
en el repo. Los puntos 4, 6 y 7 pueden avanzar en paralelo, no dependen de
la máquina para diseñarse (aunque probarlos sí).

---

## 11. Decisión: Campo B confirmado como línea base oficial (2026-09-21)

**Decisión:** se adopta **Campo B** (`gemma3:4b` + `mxbai-embed-large:latest`,
ya activo en `config.py`, ya ingestado) como configuración oficial de
producción y de evaluación. No se re-ingesta con `qwen3-embedding:4b`.

**Motivo (evidencia, no solo preferencia):** `results/evaluations/README.md`
tiene una comparación empírica de 10 LLMs de generación distintos, todos con
el embedding `mxbai-embed-large`, sobre el dataset grande (n=67). `gemma3:4b`
gana el promedio de las 4 métricas RAGAS (0.868) — por encima de `llama3.1`
(0.861), `qwen2.5:7b` (0.850) y el resto — siendo además el modelo más
liviano de toda la lista (4B vs 7-14B). Comparando además contra el propio
Campo A documentado en el checkpoint 04 (`qwen2.5:14b` + `qwen3-embedding:4b`,
promedio 0.855 sobre n=15), la config actual ya le gana en la misma muestra
(n=15, corrida `20260513_221306`: promedio 0.884) con un modelo 3.5x más
liviano y sin el problema de latencia de 60-90s que documentó el checkpoint
05 corriendo `qwen2.5:14b` en la GPU A2000 de la universidad.

**Caveat honesto:** solo se comparó el modelo de *generación* a fondo (10
LLMs, n=67); el embedding en sí (`mxbai-embed-large` vs `qwen3-embedding:4b`)
nunca se comparó de forma aislada y limpia (mismo generador, mismo dataset) —
la evidencia de que `mxbai-embed-large` es mejor es indirecta. Si en algún
punto se quiere validar esto a fondo, el experimento pendiente es
`qwen3-embedding:4b` + `gemma3:4b` (combinación nunca probada) — no
prioritario dado que Campo B ya supera la referencia histórica.

**Consecuencia:** `ENTENDIENDO_EL_PROYECTO.md` (fuera del repo, describe
Campo A) queda como documento histórico del desarrollo, no como fuente de
verdad de la config final. El Paso 6 se corre contra Campo B, sin re-ingesta.

---

## 12. Cambio de juez RAGAS: qwen2.5:14b → qwen3:14b (2026-09-24)

**Qué:** `JUDGE_LLM` en `src/config.py` pasa de `qwen2.5:14b` a `qwen3:14b`.
**Por qué:** atiende el punto 7 de §10 (riesgo de sesgo del juez), señalado
como pendiente desde el checkpoint 05 de Herrera Acuña y nunca resuelto.
Decisión explícita de Juan: usar una familia de modelo distinta (`qwen3` en
vez de `qwen2.5`) para el juez, sin importar el tamaño exacto (podía ser
menor a 14B).
**Nota:** esto no resuelve el punto 7 por completo — sigue siendo la misma
familia de modelos (Qwen), solo una generación distinta. Si se quiere una
validación cruzada más fuerte (juez de una familia totalmente distinta, ej.
Llama o Gemma), queda como mejora futura.
**Pendiente de acción:** correr `ollama pull qwen3:14b` en la máquina antes
del Paso 6 (no estaba descargado).

> **NOTA HISTÓRICA (2026-09-22) — documento del "Campo A", no la config activa.**
>
> Este documento se escribió el 2026-07-21 a partir del código heredado tal
> cual llegó, y describe la configuración `qwen2.5:14b` + `qwen3-embedding:4b`
> (llamada "Campo A" durante la limpieza de reproducibilidad) como si fuera
> la única. Tras revisar el informe final de pasantía de Herrera Acuña se
> confirmó que ese documento **no fija ninguna configuración de modelos**
> como decisión formal — así que no había fuente externa que dirimiera esto.
>
> **Decisión tomada (ver `LIMPIEZA_DE_JUAN.md` §11):** la línea base oficial
> de producción y evaluación es el "Campo B" (`gemma3:4b` +
> `mxbai-embed-large:latest`, activo hoy en `src/config.py`), porque supera
> empíricamente al Campo A en las métricas RAGAS medidas (ver
> `results/evaluations/README.md`) siendo un modelo mucho más liviano. No se
> re-ingestó con `qwen3-embedding:4b`.
>
> Este documento se conserva **sin modificar el cuerpo** porque sigue siendo
> la explicación más completa y detallada de la arquitectura del pipeline RAG
> (routing, HyDE, reranker, DSPy, etc. — todo eso no cambió con la decisión de
> Campo A/B). Al leerlo, mentalmente sustituye `qwen2.5:14b` → `gemma3:4b` y
> `qwen3-embedding:4b` → `mxbai-embed-large:latest`; el resto de la
> arquitectura descrita abajo sigue vigente. También describe la integración
> de WhatsApp (`src/integration/webhook.py`), que fue **eliminada** durante
> la limpieza (Paso 3) — esa sección (§7) es puramente histórica.

---

# Entendiendo el Proyecto: Chatbot RAG del Área de Salud UNAL La Paz

> Documento de referencia para el TDG — primera parte.  
> Basado en el análisis completo del código fuente de `Main/`.

---

## Tabla de contenidos

1. [¿Qué es este sistema?](#1-qué-es-este-sistema)
2. [Arquitectura general](#2-arquitectura-general)
3. [Stack tecnológico](#3-stack-tecnológico)
4. [Pipeline de ingesta (ingest.py)](#4-pipeline-de-ingesta-ingestpy)
5. [Pipeline RAG (rag_pipeline.py)](#5-pipeline-rag-rag_pipelinepy)
   - 5.1 [Routing inteligente](#51-routing-inteligente)
   - 5.2 [Retrieval con HyDE](#52-retrieval-con-hyde)
   - 5.3 [Cross-encoder Reranker](#53-cross-encoder-reranker)
   - 5.4 [Deduplicación y re-ranking léxico](#54-deduplicación-y-re-ranking-léxico)
   - 5.5 [Generación con DSPy](#55-generación-con-dspy)
   - 5.6 [Streaming](#56-streaming)
6. [Interfaces de usuario](#6-interfaces-de-usuario)
7. [Integración con WhatsApp](#7-integración-con-whatsapp)
8. [Sistema de evaluación RAGAS](#8-sistema-de-evaluación-ragas)
9. [Datasets de prueba](#9-datasets-de-prueba)
10. [Decisiones de diseño clave](#10-decisiones-de-diseño-clave)
11. [Flujo completo de una pregunta](#11-flujo-completo-de-una-pregunta)
12. [Cómo correr el sistema](#12-cómo-correr-el-sistema)
13. [Limitaciones conocidas](#13-limitaciones-conocidas)

---

## 1. ¿Qué es este sistema?

Es un **chatbot conversacional basado en RAG** (Retrieval-Augmented Generation) diseñado específicamente para responder preguntas de estudiantes de la Universidad Nacional de Colombia, Sede de La Paz, sobre los servicios del **Área de Salud** del campus.

El chatbot puede responder sobre:
- Convalidación de excusas médicas e incapacidades
- Póliza de accidentes estudiantil
- Portabilidad y traslado de EPS
- Servicios de salud mental (Primera Escucha, Línea Vital)
- Derechos sexuales y reproductivos (DSR)
- Emergencias en el campus

**¿Por qué RAG y no un LLM normal?**  
Un LLM estándar (como Gemma, Qwen o LLaMA) fue entrenado con datos genéricos de internet y no conoce los procedimientos específicos del Área de Salud UNAL. Si le preguntas cuántos días tiene el estudiante para presentar una incapacidad, el LLM inventará una respuesta plausible pero incorrecta (alucinación). RAG soluciona esto: **primero busca en los documentos oficiales del Área de Salud**, y solo entonces le pide al LLM que genere la respuesta con ese contexto real como base.

---

## 2. Arquitectura general

```
┌─────────────────────────────────────────────────────────────────┐
│                      FASE DE INGESTA (una sola vez)             │
│                                                                  │
│  PDF oficial  ──►  Docling  ──►  Chunks por sección  ──►        │
│  (Salud1.pdf)       (parser         (split_section)             │
│                      ML)                  │                     │
│                                           ▼                     │
│                                  Embedding via Ollama           │
│                                  (qwen3-embedding:4b)           │
│                                           │                     │
│                                           ▼                     │
│                                     ChromaDB                    │
│                                  (vector store local)           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   FASE DE CONSULTA (por cada pregunta)          │
│                                                                  │
│  Estudiante                                                      │
│  pregunta    ──►  Router  ──► offscope? ──► respuesta fija      │
│                      │                                          │
│                      ▼ (simple / complex)                       │
│                  HyDE Retriever                                  │
│                  ┌──────────────────────┐                       │
│                  │ 1. LLM genera        │                       │
│                  │    hipótesis breve   │                       │
│                  │ 2. Embed hipótesis   │                       │
│                  │ 3. Query en Chroma   │                       │
│                  │ 4. Query directa     │                       │
│                  │ 5. Keyword boost     │                       │
│                  │ 6. Fusión y dedup    │                       │
│                  └──────────────────────┘                       │
│                          │                                      │
│                          ▼                                      │
│                  Cross-Encoder Reranker                         │
│                  (BAAI/bge-reranker-v2-m3)                      │
│                  Pool de 20 → top 6 chunks                      │
│                          │                                      │
│                          ▼                                      │
│                  Re-ranking léxico + dedup final                │
│                          │                                      │
│                          ▼                                      │
│                  LLM (qwen2.5:14b via Ollama)                   │
│                  + DSPy Predict + 5 demos few-shot              │
│                          │                                      │
│                          ▼                                      │
│                    Respuesta en español                          │
│              (Streamlit / CLI / WhatsApp)                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Stack tecnológico

| Componente | Tecnología | ¿Por qué?  |
|---|---|---|
| **LLM de generación** | `qwen2.5:14b` via Ollama | El mejor modelo disponible en español con los recursos de la GPU universitaria (A2000 12 GB) |
| **LLM de HyDE** | `llama3.2:latest` (3B) | Solo genera hipótesis cortas; no necesita calidad, necesita velocidad y VRAM libre |
| **Embeddings** | `qwen3-embedding:4b` | SOTA multilingüe para español, reemplaza a nomic y mxbai según experimentos |
| **Reranker** | `BAAI/bge-reranker-v2-m3` (local, 568M) | Cross-encoder multilingüe, sube context_precision de ~0.74 a ~0.85-0.90 |
| **Vector store** | ChromaDB (local) | Simple, sin servidor separado, persistente en disco |
| **Parsing de PDF** | Docling | Detecta estructura con ML, exporta tablas como markdown, soporta OCR |
| **LLM framework** | DSPy | Permite few-shot structurado y firma tipada para el prompt |
| **Frontend web** | Streamlit | Chat interactivo con streaming y estado de sesión |
| **Webhook WhatsApp** | FastAPI + Meta Cloud API | Integración con WhatsApp Business |
| **Evaluación** | RAGAS + LangChain-Ollama | Métricas de calidad del RAG (Faithfulness, AnswerRelevancy, ContextPrecision, ContextRecall) |

---

## 4. Pipeline de ingesta (`ingest.py`)

La ingesta es el proceso de **cargar el PDF y convertirlo en vectores** almacenados en ChromaDB. Solo se hace una vez (o cuando el PDF cambia).

### Paso 1 — Parsear el PDF con Docling

```
PDF → Docling → lista de (título_sección, contenido, página)
```

Docling usa **modelos ML de layout** para detectar la estructura jerárquica del PDF. A diferencia de parsers basados en heurísticas (como el anterior `pdfplumber`), Docling entiende qué es un encabezado, un párrafo, una tabla, un pie de página, etc., sin depender de que el texto esté en negrita o de un formato específico.

**Caso especial manejado:** los títulos que ocupan dos líneas en el PDF aparecen como dos headings consecutivos en Docling. El código los detecta (función `_looks_truncated_title`) y los une antes de crear la sección.

### Paso 2 — Chunking por sección

La estrategia es: **un chunk = una sección** (o sub-chunks si la sección es muy larga).

```python
# Cada sección del PDF se convierte en uno o más chunks
# Nunca se mezcla contenido de dos secciones distintas
# Cero overlap entre secciones
chunk_tuples = split_section(title, content, max_chars=2500)
```

**Chunking fino para secciones sensibles:** las secciones de salud mental (mental, psico, escucha, suicid, ansiedad...) y de DSR (sexual, reproductiv, planificacion...) usan un máximo de **1500 chars** en vez de 2500. Esto mejora `context_precision` para preguntas sobre esos temas que antes perdían precisión porque los chunks eran demasiado largos y mezclaban varios sub-temas.

**Prefijo de sección en cada chunk:** cada chunk comienza con el título de su sección. Esto permite que el embedding capture el contexto temático, no solo el contenido literal.

### Paso 3 — Embedding y almacenamiento

```python
# Para cada chunk:
vector = get_embedding(chunk_text, model="qwen3-embedding:4b")
# Se almacena en ChromaDB con metadata: {source, section, idx}
collection.add(documents, embeddings, ids, metadatas)
```

Los chunks se almacenan en una colección nombrada según el modelo de embedding:  
`salud_qwen3_embedding_4b` (los guiones y puntos del nombre se reemplazan por `_`).

**¿Por qué esto importa?** Cada modelo de embedding genera vectores en un espacio dimensional diferente. Si cambias el modelo, debes re-ingestar (el código lo maneja automáticamente borrando la colección anterior).

### Auditoría visual

Al final de cada ingesta se genera automáticamente `chunks_visualization.pdf`, un PDF que muestra cada chunk con su sección de origen. Esto permite revisar a mano que el chunking sea correcto.

---

## 5. Pipeline RAG (`rag_pipeline.py`)

Este es el núcleo del sistema. Cuando el estudiante hace una pregunta, ocurren 7 pasos.

### 5.1 Routing inteligente

Antes de hacer cualquier llamada al LLM o a ChromaDB, la pregunta pasa por un **clasificador determinista** (sin LLM) que la categoriza en tres tipos:

```
'offscope'  → sin contexto UNAL → respuesta fija predefinida
'simple'    → dato puntual (teléfono, horario, correo) → modelos normales, 6 chunks
'complex'   → proceso / múltiples hechos → modelos normales, 8 chunks
```

**¿Cómo funciona el router?**

El router usa tres conjuntos de palabras clave (sin LLM, puro `if/in`):

1. `_UNAL_CONTEXT_KW`: palabras que indican contexto académico (`campus`, `unal`, `universidad`, `estudiante`, `semestre`, `bloque`...)
2. `_UNAL_SERVICES_KW`: servicios específicos del Área de Salud (`eps`, `poliza`, `convalidacion`, `primera escucha`, `linea vital`, `sinsu`...)
3. `_HEALTH_SITUATION_KW`: síntomas y emergencias (`dolor`, `accidente`, `avispa`, `desmayo`, `ansiedad`, `suicid`...)

Si la pregunta **no contiene** ninguna palabra de ninguno de estos tres grupos → `offscope`.  
Si contiene alguna y además coincide con patrones de complejidad (doble pregunta, "cómo tramitar", "qué requisitos") → `complex`.  
Si no → `simple`.

**¿Por qué es importante el routing?**
- Evita que el bot responda preguntas completamente fuera de dominio (ej. "¿cómo están el Real Madrid?")
- Distingue preguntas simples de complejas para controlar cuántos chunks se le pasan al LLM (más chunks = respuestas más largas, pero también más ruido)

### 5.2 Retrieval con HyDE

HyDE = **Hypothetical Document Embeddings**. Es la técnica más sofisticada de este sistema.

**El problema que resuelve:** las preguntas del usuario viven en un espacio semántico diferente al de los documentos. Una pregunta como "¿qué campos lleva el Excel?" no hace match semántico fácilmente con el chunk que dice "Nombres y apellidos completos, Tipo de documento...". El embedding bi-encoder no siempre cierra esa brecha.

**La solución:** antes de buscar en ChromaDB, el LLM genera una respuesta hipotética breve (1-3 oraciones) como si supiera la respuesta. Luego se embeddea esa hipótesis. Como la hipótesis está escrita en el mismo estilo que los documentos, el embedding la coloca mucho más cerca de los chunks relevantes en el espacio vectorial.

```
Pregunta → LLM pequeño (llama3.2:3B) → "El Excel debe incluir: nombre, cédula..."
                                              ↓
                                         Embedding de la hipótesis
                                              ↓
                                         Búsqueda en ChromaDB
                                         (encuentra chunks mucho más relevantes)
```

**Validación de la hipótesis:** si la similitud coseno entre la hipótesis y la pregunta original es menor que 0.55, se considera que la hipótesis se fue "por las ramas" y se descarta. Se usa la pregunta directa como fallback. Esto evita que preguntas cortas de definición ("¿Qué es portabilidad?") reciban hipótesis sobre otro servicio.

**Búsqueda dual:** el retriever hace **dos** consultas a ChromaDB:
1. Con el embedding de la hipótesis (HyDE) → captura chunks semánticamente similares
2. Con el embedding de la pregunta original (directa) → captura chunks con los términos exactos

Luego fusiona ambos resultados, deduplicando por los primeros 80 caracteres.

**Keyword boost:** además, busca en **toda la colección** (pre-cargada en RAM al iniciar) los chunks cuya sección comparte palabras sustantivas (≥7 chars) con la pregunta. Esto garantiza que chunks muy relevantes por su sección (pero no tan cercanos en embedding) también entren al pool candidato.

### 5.3 Cross-encoder Reranker

El retriever inicial pesca un **pool de 20 chunks** candidatos. Luego el reranker los reduce a los **6 mejores**.

**¿Por qué un reranker además del retriever?**

El retriever usa un **bi-encoder**: embeddea la pregunta y los documentos por separado y mide similitud coseno. Esto es rápido (~500ms) pero impreciso porque la pregunta y el chunk se embeddean por separado sin verse mutuamente.

El reranker usa un **cross-encoder**: procesa la pareja `(pregunta, chunk)` juntos en el mismo forward pass del transformer. El modelo puede ver ambos textos al mismo tiempo y calcular un score de relevancia real. Mucho más preciso, pero 5-10x más lento por chunk (por eso solo se aplica sobre los 20 candidatos, no sobre toda la colección).

```python
# Model: BAAI/bge-reranker-v2-m3 — 568M params, multilingüe, descarga local ~1.1 GB
reranker = CrossEncoderReranker()
top_6_chunks = reranker.rerank(query, pool_20_chunks, top_k=6)
```

**Impacto medido:** context_precision sube de ~0.74 a ~0.85-0.90.

### 5.4 Deduplicación y re-ranking léxico

Después del reranker, dos pasos más antes de pasarle los chunks al LLM:

**Deduplicación (`_deduplicate_passages`):** elimina chunks que son:
- Idénticos
- Subsumidos por otro (un chunk está completamente contenido en otro)
- Con más de 70 caracteres iniciales compartidos (chunks del mismo "vecindario" por overlap en el PDF)

Cuando dos chunks son duplicados, se conserva el más largo (más contexto).

**Re-ranking léxico (`_rerank_by_keywords`):** ordena los chunks de mayor a menor según cuántos términos sustantivos (≥4 chars, sin tildes) de la pregunta aparecen en el chunk. El LLM lee el contexto en orden lineal y se ancla en lo que ve primero, así que colocar el chunk más relevante al inicio mejora la calidad de la respuesta.

### 5.5 Generación con DSPy

El LLM recibe los chunks como contexto y genera la respuesta usando **DSPy** con `dspy.Predict` sobre la firma `SaludSignature`:

```python
class SaludSignature(dspy.Signature):
    context: str       # Chunks recuperados
    chat_history: str  # Últimas 2 rondas de conversación
    question: str      # Pregunta del estudiante
    answer: str        # Respuesta generada
```

El system prompt (`_INSTRUCTIONS`) tiene 11 reglas explícitas:

| # | Regla | Propósito |
|---|---|---|
| 1 | Saludos | No hablar de trámites si solo saludan |
| 2 | Memoria de conversación | Usar historial para recordar nombre, situación |
| 3 | Emergencias | Trigger estricto — solo cuando hay peligro inmediato presente |
| 4 | Convalidación | Siempre decir "convalida", nunca "tramita" |
| 5 | Requisitos del documento | Solo listarlos si el estudiante los pide explícitamente |
| 6 | Preguntas con negación | No comenzar respuesta con "No" |
| 7 | Estructura y concisión | Responder SOLO lo preguntado — prohibido añadir info no solicitada |
| 8 | Trazabilidad | Cada dato debe estar textualmente en los chunks |
| 9 | Lenguaje natural | Nunca decir "según el contexto" |
| 10 | No especular | Si no está en el contexto, decirlo y dar el correo del Área de Salud |
| 11 | Idioma y tono | Siempre español, empático, directo |

**Few-shot demos:** el sistema incluye **5 ejemplos** (input → output esperado) que se inyectan como parte del prompt para guiar el formato de respuesta en casos críticos:
1. Excusa médica (convalidación)
2. Plazos (30 días estudiante / 5 días hábiles Área de Salud)
3. Primera Escucha (máximo 4 encuentros)
4. Pregunta con negación ("¿no tengo que enviar documentos?")
5. Emergencia en campus (número Área Protegida primero)

**Parámetro `temperature=0.1`:** respuestas casi deterministas. Se evita creatividad innecesaria para datos factuales (teléfonos, plazos, requisitos deben ser exactos).

**`max_tokens=1200`:** balanceado entre respuestas completas (1500 causaba timeouts en el juez RAGAS) y respuestas trazables (800 forzaba tanta compresión que los datos no aparecían en la respuesta).

### 5.6 Streaming

La función `forward_streaming()` es la versión en tiempo real de `forward()`. En vez de esperar 60-90 segundos a que el LLM termine, el usuario empieza a ver palabras a los ~3-5 segundos.

**Cómo funciona:** el retrieval es idéntico a `forward()`. Pero al final, en vez de usar DSPy para la generación, llama directamente al cliente Ollama con `stream=True` y hace `yield` de cada token/chunk de texto a medida que llega. El frontend Streamlit lo renderiza con `st.write_stream()`.

```python
# DSPy para retrieval (HyDE, reranker, dedup)
# Ollama directo con stream=True para generación
for chunk in ollama_client.chat(model=model, messages=messages, stream=True):
    yield chunk["message"]["content"]
```

---

## 6. Interfaces de usuario

### Streamlit (`src/interfaces/app.py`)

Interfaz web visual. Se accede en `http://localhost:8501`.

```bash
streamlit run src/interfaces/app.py
```

Características:
- Chat conversacional con historial en sesión
- Streaming de tokens (el texto aparece mientras se genera)
- Banner de emergencia siempre visible (Área Protegida 320 524 11 08 / Línea Vital 310 566 82 34)
- Botón "Nueva conversación" para reiniciar
- Pipeline RAG cargado una sola vez con `@st.cache_resource` (evita recargar los modelos en cada request)

### CLI (`src/interfaces/chatbot_cli.py`)

Interfaz de línea de comandos para pruebas rápidas sin abrir un browser.

```bash
python src/interfaces/chatbot_cli.py
python src/interfaces/chatbot_cli.py --llm qwen2.5:14b --show-contexts
```

Comandos especiales en la sesión:
- `salir` — terminar
- `limpiar` — reiniciar historial
- `ctx` — mostrar los últimos chunks recuperados

---

## 7. Integración con WhatsApp (`src/integration/webhook.py`)

Un servidor FastAPI que actúa como **webhook de WhatsApp Cloud API de Meta**.

```
WhatsApp Business API (Meta)
        ↓  POST /webhook (mensaje del usuario)
   FastAPI (webhook.py)
        ↓  llama al pipeline RAG
   load_pipeline() → pred.answer
        ↓  limpia markdown (WhatsApp no renderiza **)
   send_whatsapp_message(to=phone, text=answer)
        ↑  respuesta enviada de vuelta
WhatsApp del estudiante
```

**Detalles importantes:**
- Historial de conversación se mantiene **en memoria** por número de teléfono (`conversation_history: dict[str, list[dict]]`) — se pierde al reiniciar el servidor
- Deduplicación de mensajes por `message_id` (Meta puede reenviar el mismo mensaje)
- `clean_markdown()` convierte formato markdown a texto plano compatible con WhatsApp (sin `**negritas**`, sin headers `##`)
- Historial truncado a los últimos 10 mensajes para no inflar el prompt

Para exponer el servidor a internet (requerido por Meta) se usó **ngrok** (URL de desarrollo, ya no activa).

---

## 8. Sistema de evaluación RAGAS

RAGAS (Retrieval Augmented Generation Assessment System) evalúa el pipeline con 4 métricas:

| Métrica | ¿Qué mide? | Cómo se calcula |
|---|---|---|
| **Faithfulness** | ¿La respuesta está basada en los chunks? (anti-alucinación) | Un juez LLM verifica si cada afirmación de la respuesta puede inferirse de los chunks recuperados |
| **AnswerRelevancy** | ¿La respuesta responde la pregunta? | El juez LLM genera preguntas que la respuesta podría responder, y mide similaridad semántica con la pregunta original |
| **ContextPrecision** | ¿Los chunks recuperados son relevantes? | Qué fracción de los chunks recuperados realmente se necesitan para responder |
| **ContextRecall** | ¿Los chunks cubren toda la info necesaria? | Qué fracción del `ground_truth` está cubierta por los chunks recuperados |

**Cómo correr la evaluación:**

```bash
python evaluation/evaluate_ragas.py                         # defaults
python evaluation/evaluate_ragas.py --rag-llm qwen3:8b      # otro LLM
python evaluation/evaluate_ragas.py --test-version v5       # 78 preguntas
```

**Juez vs RAG:** RAGAS usa un LLM separado (el "juez") para evaluar las respuestas. En este proyecto:
- **Juez:** `qwen2.5:14b` (estable con JSON, buena correlación con jueces más grandes)
- **RAG LLM:** el modelo bajo evaluación (puede variar)
- **Embedding del juez:** `mxbai-embed-large:latest` (para AnswerRelevancy)

Los resultados se guardan en `results/evaluations/` como CSV con timestamp.

---

## 9. Datasets de prueba

| Versión | Preguntas | Descripción |
|---|---|---|
| `v2` | 15 | Preguntas manuales baseline, cubren los casos más importantes |
| `v5` | 78 | Dataset expandido, generado automáticamente, más cobertura |

El dataset `v2` incluye preguntas diseñadas para estresar el retriever:
- Vocabulario indirecto ("¿qué pasa si me rompo un hueso en clase?")
- Preguntas multi-hop (requieren cruzar info de dos secciones)
- Preguntas con negación ("¿no tengo que ir al médico primero?")
- Casos de salud mental con terminología difusa

---

## 10. Decisiones de diseño clave

### ¿Por qué DSPy en vez de LangChain?

DSPy permite definir el prompt como una **firma tipada** con un docstring como system prompt. Esto hace que el prompt sea parte del código, versionable y modificable sin strings difíciles de mantener. Además, DSPy soporta few-shot demos estructuradas que se inyectan automáticamente.

### ¿Por qué Ollama en vez de la API de OpenAI/Anthropic?

El proyecto corre **completamente local** en una GPU universitaria (RTX A2000 12 GB). No hay costos por token, no hay latencia de red a servidores externos, y los datos de los estudiantes no salen del campus. Esto es importante para un proyecto universitario con datos de salud.

### ¿Por qué `dspy.Predict` y no `ChainOfThought`?

`ChainOfThought` genera un campo `reasoning` antes del `answer`. Para preguntas factuales con contexto recuperado, ese razonamiento no aporta calidad pero sí agrega ~30-40% de tokens (más latencia). Se usa `Predict` directamente.

### ¿Por qué pre-cargar toda la colección de ChromaDB en RAM?

El keyword boost (sección 5.2) necesita buscar en todos los chunks por keywords. Antes, esto hacía una llamada a `collection.get(...)` y normalizaba todo en cada query — O(N) trabajo redundante. Ahora se pre-carga al iniciar el pipeline y se cachea. Ahorro: 200-400 ms por query.

### ¿Por qué `max_chunk_chars=2500` (o 1500 para salud mental)?

- Muy corto (<500 chars): los chunks no tienen suficiente contexto para responder preguntas complejas.
- Muy largo (>3000 chars): los chunks mezclan varios sub-temas y bajan context_precision.
- 2500 chars es el punto medio para secciones generales.
- 1500 chars para salud mental / DSR porque esas secciones tienen muchos sub-temas (ansiedad, depresión, suicidio, planificación familiar) que necesitan chunks propios para matchear bien.

### ¿Por qué `TOP_K=6` y `RERANK_POOL_K=20`?

- 6 chunks al LLM: suficiente información sin generar respuestas excesivamente largas que violen la Regla 7 (concisión).
- 20 chunks al reranker: pool grande para que el cross-encoder tenga opciones; el reranker filtra a los 6 mejores.
- Subir a 8 chunks "rompe AR (AnswerRelevancy) porque el bot se extiende demasiado" — comentario en el código.

---

## 11. Flujo completo de una pregunta

Ejemplo: *"¿Cuántos días tengo para presentar mi incapacidad?"*

```
1. ROUTER (sin LLM)
   q = "cuantos dias tengo para presentar mi incapacidad"
   → tiene "incapacidad" ∈ _UNAL_SERVICES_KW → no offscope
   → no hay "requisitos|proceso|cómo tramitar" → 'simple'

2. HyDE RETRIEVER
   a) LLM (llama3.2:3B) genera hipótesis:
      "El estudiante tiene 30 días calendario para presentar la incapacidad
       ante el Área de Salud contados desde la fecha de expedición."
   b) Coseno(hipótesis, pregunta) = 0.82 > 0.55 → hipótesis válida
   c) Chroma query con embedding(hipótesis) → top 20 chunks por HyDE
   d) Chroma query con embedding(pregunta original) → top 6 chunks directos
   e) Keyword boost: "incapacidad" ∈ nombres de sección → 3 chunks boosted
   f) Fusión deduplicada: ~25 chunks únicos

3. CROSS-ENCODER RERANKER
   BAAI/bge-reranker-v2-m3 puntúa los 25 chunks contra la pregunta
   → devuelve los 6 chunks con mayor score de relevancia real

4. DEDUP + RE-RANKING LÉXICO
   → elimina solapamientos
   → pone primero el chunk con "30 días calendario" en el texto

5. GENERACIÓN (qwen2.5:14b, temperature=0.1)
   Context: [6 chunks con reglas del Acuerdo 022 de 2018]
   System: _INSTRUCTIONS (11 reglas)
   Demos: 5 ejemplos few-shot
   
   Respuesta: "Tienes máximo 30 días calendario contados desde la fecha
   de expedición de la incapacidad para presentarla ante el Área de Salud."

6. STREAMING (en Streamlit)
   El texto aparece token a token comenzando a los ~3-5 segundos.
```

---

## 12. Cómo correr el sistema

### Prerequisitos

```bash
# 1. Ollama corriendo (local o GPU universitaria)
ollama serve

# 2. Modelos descargados
ollama pull qwen2.5:14b
ollama pull llama3.2:latest
ollama pull qwen3-embedding:4b

# 3. Dependencias Python
conda activate bot
pip install -r requirements.txt
```

### Flujo completo desde cero

```bash
cd Main/

# Paso 1: Ingestar el PDF (solo la primera vez o si cambia el PDF)
python src/core/ingest.py --pdf data/pdfs/source/Salud1.pdf

# Paso 2: Levantar el chatbot
streamlit run src/interfaces/app.py
# → abrir http://localhost:8501

# Alternativa CLI:
python src/interfaces/chatbot_cli.py --show-contexts

# Paso 3 (opcional): Evaluar con RAGAS
python evaluation/evaluate_ragas.py --test-version v2
```

### Pipeline automático completo

```bash
# run_all.py verifica modelos → ingesta → evaluación → reporte
python run_all.py --test-version v2
python run_all.py --test-version v5 --skip-ingest   # si ya ingesta existe
```

---

## 13. Limitaciones conocidas

| Limitación | Detalle |
|---|---|
| **Una sola fuente de conocimiento** | Solo indexa `Salud1.pdf`. Si el Área de Salud actualiza sus procedimientos, hay que re-ingestar manualmente. |
| **Historial volátil en webhook** | El historial de conversación de WhatsApp vive en memoria RAM. Se pierde si el servidor reinicia. |
| **Sin autenticación** | Cualquiera que conozca la URL del webhook puede hacer queries. |
| **Latencia alta** | 60-90 segundos por respuesta sin streaming; con streaming el usuario percibe ~3-5 s hasta el primer token. El cuello de botella es la inferencia local en GPU. |
| **Routing heurístico** | El router usa listas de palabras clave fijas. Puede rechazar preguntas válidas con vocabulario no contemplado, o aceptar preguntas off-scope con vocabulario de la lista. |
| **Sin persistencia de evaluación en tiempo real** | RAGAS solo evalúa offline; no hay monitoreo en producción de la calidad de las respuestas. |
| **Modelos solo en español** | El sistema asume que el estudiante escribe en español. Preguntas en inglés o con muchos anglicismos pueden fallar el router. |

---

*Documento generado el 2026-07-21 a partir del análisis del código fuente en `Main/`.*

# Documentación de Arquitectura - Proyecto RAG Chatbot Bienestar

**Fecha:** Mayo 2026  
**Versión:** 1.0  
**Estado:** Producción

---

> ## ⚠️ Documento parcialmente desactualizado (2026-09-07)
>
> Este documento describe un diseño de **dos rutas** (UNAL La Paz + Universidad
> Ean) con carpetas `db_externos` / `db_externos1`, un flag `--system-prompt` y
> un flag `--chunk-size` que **no existen en el código actual**. El sistema real
> es de una sola ruta (Área de Salud UNAL La Paz), con el system prompt
> hardcodeado en `src/core/rag_pipeline.py`.
>
> **Fuentes de verdad actuales:**
> - Configuración (modelos, rutas, parámetros): **`src/config.py`**
> - Qué cambió y por qué: **`LIMPIEZA_DE_JUAN.md`**
> - Cómo correr el sistema: **`MANUAL_USUARIO.md`**
>
> Las secciones "Ruta 2 / Universidad Ean / db_externos1" y los comandos con
> `--folder`, `--chunk-size`, `--system-prompt` son históricos/aspiracionales.

---

## Tabla de Contenidos

1. [Visión General](#visión-general)
2. [Arquitectura del Sistema](#arquitectura-del-sistema)
3. [Componentes Principales](#componentes-principales)
4. [Ruta 1: Área de Salud UNAL La Paz](#ruta-1-área-de-salud-unal-la-paz)
5. [Ruta 2: Bienestar Universitario EAN](#ruta-2-bienestar-universitario-ean)
6. [Comandos y Flujos](#comandos-y-flujos)
7. [Modelos y Configuración](#modelos-y-configuración)
8. [Evaluación RAGAS](#evaluación-ragas)

---

## Visión General

Sistema de Retrieval-Augmented Generation (RAG) que proporciona asistencia conversacional especializada para servicios de bienestar universitario. El sistema recupera información de PDFs, genera respuestas contextualizadas mediante LLMs, y se adapta a diferentes instituciones mediante system prompts personalizados.

**Características Clave:**
- Ingesta automática de PDFs con extracción de secciones usando Docling
- Chunking adaptativo según contexto y longitud de contenido
- Recuperación híbrida (BM25 + embeddings) con reranking
- Evaluación de calidad mediante RAGAS (Retrieval-Augmented Generation Assessment)
- Dos rutas operacionales completas con prompts distintos
- UI conversacional en Streamlit

---

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────┐
│              CAPA DE PRESENTACIÓN                        │
│  Streamlit (app.py) - Chat conversacional                │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│           CAPA DE ORQUESTACIÓN RAG                       │
│  rag_pipeline.py                                         │
│  - HyDE Retriever                                        │
│  - CrossEncoderReranker                                  │
│  - DSPy Modules (SaludSignature)                         │
│  - System Prompts contextualizados                       │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────┴───────────────────────────────────────┐
│           CAPA DE DATOS Y EMBEDDINGS                     │
├─────────────────────────────────────────────────────────┤
│ ChromaDB (./chroma_db/)                                  │
│ └─ Colecciones:                                          │
│    • salud_mxbai_embed_large_latest                      │
│    • salud_nomic_embed_text_latest                       │
│                                                          │
│ Ollama (GPU Universitaria 10.4.191.115:11434)           │
│ └─ Modelos:                                              │
│    • LLMs: qwen3:8b, gemma3:4b, llama3.1:latest, ...    │
│    • Embeddings: mxbai-embed-large, nomic-embed-text    │
│    • Judge RAGAS: qwen2.5:14b                           │
└─────────────────────────────────────────────────────────┘
```

---

## Componentes Principales

### 1. **ingest.py** - Ingesta de PDFs

Procesa PDFs, extrae secciones estructuradas con Docling, divide en chunks adaptativos, genera embeddings y almacena en ChromaDB.

**Parámetros clave:**
- `--embed`: Modelo de embedding (default: qwen3-embedding:4b)
- `--pdf`: Ruta a PDF individual
- `--folder`: Carpeta con múltiples PDFs
- `--chunk-size`: Tamaño máximo de chunk en caracteres
- `--dry-run`: Solo parsear sin almacenar

**Características del chunking:**
- Respeta límites de secciones (no mezcla contenido de secciones diferentes)
- Chunking fino (1500 chars) para salud mental y DSR
- Divide por párrafos, luego por oraciones si es necesario
- Detección y reparación de títulos truncados

### 2. **rag_pipeline.py** - Orquestación RAG

Core del sistema. Implementa recuperación híbrida, reranking, y generación.

**Módulos principales:**
- `HyDERetriever`: Genera hipótesis, búsqueda híbrida, boosts contextuales
- `CrossEncoderReranker`: BAAI/bge-reranker-v2-m3 para priorizar chunks relevantes
- `SaludSignature`: DSPy module con system prompt customizable
- `SaludRAG`: Clase principal, soporta sync y streaming

**System Prompts:**
- Cargable desde archivos (prompt1.txt, prompt2.txt)
- Contienen 10-12 reglas de comportamiento específicas
- Adaptan tono, servicios y contactos a cada institución

### 3. **evaluate_ragas.py** - Evaluación de Calidad

Ejecuta métricas RAGAS sobre conjuntos de preguntas de prueba.

**Métricas:**
- **Faithfulness**: ¿La respuesta es fiel al contexto recuperado?
- **AnswerRelevancy**: ¿La respuesta responde la pregunta?
- **ContextPrecision**: ¿El contexto recuperado es relevante?
- **ContextRecall**: ¿El contexto cubre el ground truth completo?

**Datasets de prueba:**
- `test_dataset_v2.py`: 15 preguntas curadas manualmente
- `test_dataset_v3.py`: 46 preguntas (auto-generadas)
- `test_dataset_v4.py`: 46 preguntas
- `test_dataset_v5.py`: ~78 preguntas (alta granularidad)

### 4. **app.py** - Frontend Streamlit

Interfaz conversacional con:
- Historial de chat persistente en sesión
- Carga de pipeline RAG (caché de recurso)
- Banner de emergencias
- Sidebar colapsable

---

## Ruta 1: Área de Salud UNAL La Paz

### 📋 Descripción
Asistente para estudiantes de la Universidad Nacional de Colombia, Sede de La Paz.
Servicios: médicos, psicología, emergencias, convalidación de excusas, portabilidad, etc.

### 🎯 System Prompt
**Archivo:** `prompt1.txt`

**Reglas principales:**
1. Asistente del Área de Salud, tono funcionario amable
2. Información EXCLUSIVAMENTE del contexto (nunca inventa datos)
3. Trigger de emergencias: solo con peligro inminente
4. Convalidación: aclara que Salud no expide, solo convalida
5. No especular si falta información
6. Concisión absoluta: responde solo lo preguntado

### 📂 Fuente de Datos
**PDF:** `./db_externos/Salud1.pdf`  
**Contenido:** 45 secciones, ~62 chunks (con embedding mxbai)
- Área Protegida
- Pólizas (accidentes, auxilios)
- Portabilidad y movilidad
- Excusas médicas e incapacidades
- Crisis de salud mental
- Orientación y consultas

### 🚀 Comandos Ruta 1

#### Ingesta Inicial (Salud1.pdf con mxbai)
```bash
python ingest.py --embed mxbai-embed-large:latest
```
- Carga `./Salud1.pdf`
- Crea colección `salud_mxbai_embed_large_latest` en ChromaDB
- Genera 62 chunks

#### Ingesta con Chunk Size Personalizado
```bash
python ingest.py --embed mxbai-embed-large:latest --chunk-size 600
```
- Genera chunks más pequeños (~100-120 chunks)
- Mejor para recuperación granular

#### Evaluación RAGAS - v2 (15 preguntas)
```bash
python evaluate_ragas.py --test-version v2 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest
```

#### Evaluación RAGAS - v5 (78 preguntas, completa)
```bash
python evaluate_ragas.py --test-version v5 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest
```

#### Lanzar Chatbot (app.py)
```bash
streamlit run app.py
```
- Default: qwen3:8b, nomic-embed-text:latest
- System prompt: prompt1.txt
- URL: http://localhost:8501

#### Orquestación Completa
```bash
python run_all.py --skip-ingest --test-version v2 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest
```
- Valida Ollama disponible
- Salta ingesta si --skip-ingest
- Ejecuta evaluate_ragas.py
- Reporta métricas RAGAS

---

## Ruta 2: Bienestar Universitario EAN

### 📋 Descripción
Asistente para la Universidad Ean (Empresa de Estudios Organizacionales).
Servicios: bienestar, servicio médico, atención psicosocial, validación de incapacidades, etc.

### 🎯 System Prompt
**Archivo:** `prompt2.txt`

**Reglas principales:**
1. Asistente de Bienestar Universitario, tono empático y profesional
2. Información EXCLUSIVAMENTE del contexto con [cite: nro] referencias
3. Trigger de emergencias y crisis psicológicas MÁS AMPLIO que Ruta 1
4. Validación de incapacidades: aclara plazo de 60 días y 3 días de respuesta
5. Atención psicosocial: máximo 4 sesiones por semestre
6. Mencionar líneas de apoyo (155, 106, Línea Calma)
7. No especular, no inventar datos

### 📂 Fuente de Datos
**Carpeta:** `./db_externos1/`  
**PDFs:**
- `prueba1.pdf`: Documento de bienvenida/introductorio
- `prueba2.pdf`: Servicios médicos y procedimientos
- `prueba3.pdf`: Atención psicosocial y crisis (7 secciones, 32 chunks con mxbai)

**Total:** ~21-25 secciones, ~80-100+ chunks (según chunk-size)

**Contenido prueba3.pdf (Ruta de Crisis):**
- Introducción
- Objetivo
- Alcance
- Marco conceptual
- Ruta de Atención (10 sub-secciones)
- Manejo de historias clínicas
- Aspectos generales y referencias

### 🚀 Comandos Ruta 2

#### Ingesta Inicial (db_externos1 con mxbai)
```bash
python ingest.py --embed mxbai-embed-large:latest --folder db_externos1
```
- Procesa prueba1.pdf, prueba2.pdf, prueba3.pdf
- Crea colección `salud_mxbai_embed_large_latest`
- Genera ~80 chunks

#### Ingesta con Chunk Size Fino (Más Granular)
```bash
python ingest.py --embed mxbai-embed-large:latest --folder db_externos1 --chunk-size 600
```
- Chunks pequeños (~150-200 chunks)
- Mejor para preguntas específicas de procedimientos

#### Ingesta con Chunks Muy Pequeños
```bash
python ingest.py --embed mxbai-embed-large:latest --folder db_externos1 --chunk-size 400
```
- Máxima granularidad
- Ideal para recuperación ultra-específica

#### Evaluación RAGAS - Ruta 2
```bash
python evaluate_ragas.py --test-version v2 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest
```
- Carga contexto de db_externos1
- Evalúa contra preguntas de test_dataset_v2

#### Lanzar Chatbot (app.py con Prompt 2)
```bash
# Modificar app.py: cambiar prompt en load_pipeline()
python rag_pipeline.py --system-prompt prompt2.txt
streamlit run app.py
```

#### Orquestación Completa
```bash
python run_all.py --skip-ingest --test-version v2 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest
```

---

## Comandos y Flujos

### Flujo de Desarrollo Típico

#### Flujo Completo (Primero): Ingesta + Evaluación

**Ruta 1:**
```bash
# Paso 1: Limpiar e ingestar
python ingest.py --embed mxbai-embed-large:latest

# Paso 2: Evaluar
python evaluate_ragas.py --test-version v2 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest

# Paso 3: Revisar métricas
cat ragas_official_mxbai-embed-large-latest___gemma3-4b_*.csv | grep -E "faithfulness|answer_relevancy"

# Paso 4: Probar en UI
streamlit run app.py
```

**Ruta 2:**
```bash
# Paso 1: Ingestar desde carpeta
python ingest.py --embed mxbai-embed-large:latest --folder db_externos1

# Paso 2: Evaluar con chunks más granulares si es necesario
python ingest.py --embed mxbai-embed-large:latest --folder db_externos1 --chunk-size 600
python evaluate_ragas.py --test-version v2 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest

# Paso 3: Probar UI con prompt2.txt
streamlit run app.py
```

#### Flujo Rápido (Iteración): --skip-ingest

```bash
# Sin reingestar (ChromaDB ya existe)
python evaluate_ragas.py --test-version v2 --rag-llm qwen3:8b --rag-embed mxbai-embed-large:latest

# Cambiar modelo LLM rápidamente
python evaluate_ragas.py --test-version v3 --rag-llm llama3.1:latest --rag-embed mxbai-embed-large:latest
```

#### Flujo Multi-Modelo: Benchmark

```bash
# run_all.py ejecuta ingesta + evaluación automáticamente
python run_all.py --test-version v5 --rag-llm gemma3:4b --rag-embed mxbai-embed-large:latest

# Con skip-ingest para solo cambiar modelo
python run_all.py --skip-ingest --test-version v5 --rag-llm qwen3:8b
```

### Parámetros CLI Comunes

#### ingest.py
| Parámetro | Descripción | Default | Ejemplo |
|-----------|-------------|---------|---------|
| `--embed` | Modelo embedding Ollama | qwen3-embedding:4b | mxbai-embed-large:latest |
| `--pdf` | Ruta PDF individual | ./Salud1.pdf | ./docs/otro.pdf |
| `--folder` | Carpeta con PDFs | - | db_externos1 |
| `--chunk-size` | Tamaño máximo chunk (chars) | 3000 | 600, 400 |
| `--dry-run` | Solo parsear, no ingesta | False | --dry-run |
| `--ollama-url` | URL Ollama | GPU univ | http://localhost:11434 |

#### evaluate_ragas.py
| Parámetro | Descripción | Default | Ejemplo |
|-----------|-------------|---------|---------|
| `--rag-llm` | LLM del RAG | gemma3:4b | qwen3:8b, llama3.1:latest |
| `--rag-embed` | Embedding del RAG | mxbai-embed-large:latest | nomic-embed-text:latest |
| `--test-version` | Dataset de prueba | v2 | v3, v4, v5 |
| `--judge` | LLM juez RAGAS | qwen2.5:14b | - |
| `--judge-embed` | Embedding juez | mxbai-embed-large:latest | - |

#### run_all.py
| Parámetro | Descripción | Default |
|-----------|-------------|---------|
| `--rag-llm` | LLM del RAG | gemma3:4b |
| `--rag-embed` | Embedding RAG | mxbai-embed-large:latest |
| `--test-version` | Dataset prueba | v2 |
| `--skip-ingest` | Saltarse ingesta | False |
| `--force-ingest` | Forzar ingesta sin preguntar | False |

---

## Modelos y Configuración

### Ollama - GPU Universitaria
**URL:** `http://10.4.191.115:11434`  
**Estado:** Producción  
**Modelos disponibles:**

#### LLMs de Aplicación
- `qwen3:8b` ⭐ Default app.py (0.846-0.914 faithfulness)
- `gemma3:4b` (0.758-0.918 faithfulness)
- `llama3.1:latest` (0.892 faithfulness)
- `qwen2.5:7b` (0.780 faithfulness)
- `llama3:latest`
- `neural-chat:latest`
- `starling-lm:latest`

#### Embeddings de Aplicación
- `mxbai-embed-large:latest` ⭐ Default eval (dimensión: 1024)
- `nomic-embed-text:latest` (dimensión: 768)

#### LLM Juez RAGAS
- `qwen2.5:14b` - Evaluador de métricas de RAGAS

### Ollama - Local (Opcional)
**URL:** `http://localhost:11434`  
Para desarrollo local sin GPU.

### ChromaDB
**Ruta:** `./chroma_db/`  
**Persistencia:** Disco local  
**Colecciones activas:**
- `salud_mxbai_embed_large_latest` (Ruta 1 + 2 según ingesta)
- `salud_nomic_embed_text_latest`

---

## Evaluación RAGAS

### Métricas

**1. Faithfulness** (Lealtad al contexto)
- ¿La respuesta es fiel a la información del contexto?
- Rango: 0-1, Umbral: ≥ 0.70
- Mejores: gemma3:4b (0.918), qwen3:8b (0.914)

**2. AnswerRelevancy** (Relevancia de respuesta)
- ¿La respuesta responde la pregunta?
- Rango: 0-1, Umbral: ≥ 0.70
- Mejores: qwen2.5:7b (0.767), llama3.1:latest (0.744)

**3. ContextPrecision** (Precisión de recuperación)
- ¿El contexto recuperado es relevante?
- Rango: 0-1, Umbral: ≥ 0.70
- Mejores: qwen3:8b (0.955), gemma3:4b (0.959)

**4. ContextRecall** (Cobertura de recuperación)
- ¿El contexto cubre la respuesta esperada?
- Rango: 0-1, Umbral: ≥ 0.70
- Mejores: qwen3:8b (0.900), gemma3:4b (0.931)

### Resultados Recientes (Mayo 2026)

#### gemma3:4b + mxbai — corrida del 2026-05-17
```
faithfulness:        0.758
answer_relevancy:    0.668
context_precision:   0.649
context_recall:      0.667
Tiempo: 7651.2s (~2h 8min)
```
> NOTA (2026-09-07): esta corrida es de un dataset de **46 preguntas** (una
> versión de v5 que ya no existe en disco), no de 78. El CSV se movió a
> `results/evaluations/_no_reproducible/`. Para promedios reproducibles y
> actualizados ver `results/evaluations/README.md`.

### Generación de Datasets de Prueba

**Via tools/build_external_dataset.py** (utilidad one-off, ver carpeta `tools/`):
```bash
python tools/build_external_dataset.py --version 5
```
- Extrae preguntas del PDF, genera respuestas con LLM.
- El `test_dataset_v5.py` que quedó en disco tiene **78 preguntas** (no 120).

---

## Flujos de Troubleshooting

### ChromaDB: Colección No Encontrada
```
Error: Collection [salud_mxbai_embed_text] does not exist
```
**Solución:**
```bash
# Reingestar con el embedding correcto
python ingest.py --embed mxbai-embed-large:latest
```

### Ollama: Conexión Rechazada
```
Error: No se pudo conectar a Ollama en http://10.4.191.115:11434
```
**Solución:**
```bash
# Verificar que Ollama esté corriendo en GPU universitaria
# Si usas local:
python ingest.py --ollama-url http://localhost:11434
```

### Modelo No Disponible
```
Error: Ollama responde 404: el modelo 'gemma3:4b' no está instalado
```
**Solución:**
```bash
# Descargar en GPU universitaria
ollama pull gemma3:4b
```

---

## Resumen de Rutas

| Aspecto | Ruta 1 (UNAL) | Ruta 2 (EAN) |
|--------|---------------|------------|
| **Institución** | UNAL - Área de Salud La Paz | Universidad Ean |
| **PDF Fuente** | db_externos/Salud1.pdf | db_externos1/prueba*.pdf |
| **System Prompt** | prompt1.txt | prompt2.txt |
| **Colección ChromaDB** | salud_mxbai_embed_large_latest | salud_mxbai_embed_large_latest |
| **Ingesta Comando** | `python ingest.py --embed mxbai-embed-large:latest` | `python ingest.py --embed mxbai-embed-large:latest --folder db_externos1` |
| **Test Dataset Default** | test_dataset_v2 (15 q) | test_dataset_v2 (15 q) |
| **Reglas Emergencia** | Trigger restrictivo | Trigger amplio (crisis psicológica) |
| **Tono** | Funcionario amable | Empático, profesional |
| **UI Active** | `streamlit run app.py` | `streamlit run app.py` (con prompt2.txt) |
| **Status** | Producción | Desarrollo/Testing |

---

## Notas Operacionales

1. **GPU Universitaria:** Por defecto todos los scripts apuntan a `http://10.4.191.115:11434`. Para local, usar `--ollama-url http://localhost:11434`.

2. **ChromaDB Persistente:** Los chunks se almacenan en `./chroma_db/` en disco. No se pierden entre ejecuciones.

3. **System Prompt Switching:** Para cambiar de Ruta 1 → Ruta 2, editar `rag_pipeline.py` línea ~1000 para cargar `prompt2.txt` en lugar de `prompt1.txt`.

4. **Evaluación Larga:** Evaluaciones con dataset v5 (~78 preguntas) toman ~2 horas. Usar v2 (~15 q) para testing rápido.

5. **Dimensiones de Embedding:**
   - `mxbai-embed-large`: 1024 dims (más denso, mejor recuperación)
   - `nomic-embed-text`: 768 dims (más ligero)

6. **Historial Conversacional:** app.py mantiene historial en sesión Streamlit. Se limpia al reiniciar.

7. **Backup de Colecciones:** Para hacer backup, copiar carpeta `./chroma_db/` completa.

---

**Documento generado:** Mayo 24, 2026  
**Contacto técnico:** ronald@example.com

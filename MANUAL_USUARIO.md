#  MANUAL DE USUARIO - Sistema RAG Área de Salud UNAL La Paz


##  TABLA DE CONTENIDOS

1. [Introducción](#introducción)
2. [Requisitos Previos](#requisitos-previos)
3. [Instalación y Configuración](#instalación-y-configuración)
4. [Componentes Principales](#componentes-principales)
5. [Cómo Correr el Chatbot](#cómo-correr-el-chatbot)
6. [Cómo Ingestar PDFs](#cómo-ingestar-pdfs)
7. [Cómo Correr RAGAS (Evaluación)](#cómo-correr-ragas-evaluación)
8. [Pipeline Completo (run_all.py)](#pipeline-completo-run_allpy)
9. [Referencia de Códigos](#referencia-de-códigos)
10. [S.O.S](#sos)

---

##  Introducción

Este sistema es un **Chatbot RAG (Retrieval Augmented Generation)** diseñado para responder preguntas sobre servicios de salud de la Universidad Nacional de Colombia - Sede La Paz.

**Características principales:**
-  Respuestas basadas en documentos PDF (no alucinaciones)
-  Múltiples interfaces (CLI, Streamlit, WebHook)
-  Evaluación con métricas RAGAS (Faithfulness, AnswerRelevancy, ContextPrecision, ContextRecall)
-  Arquitectura optimizada con Gemma3 4B y embeddings mxbai-embed-large
-  Base de datos vectorial con ChromaDB

---

##  Requisitos Previos

### Software Necesario
- **Python 3.10+**
- **Ollama** ejecutándose en el servidor (local o remoto)
  - Descarga: https://ollama.ai
  - Comando por defecto: `ollama serve`

### Modelos Requeridos en Ollama

Tras evaluar diversas combinaciones de modelos LLM y embeddings, la arquitectura que demostró el mejor rendimiento para este sistema fue:

- **LLM (Generador de respuestas):** `gemma3:4b`
- **Embeddings (Vectorización de documentos):** `mxbai-embed-large:latest`

### Instalar Modelos en Ollama

```bash
ollama pull gemma3:4b
ollama pull mxbai-embed-large:latest
```

---

##  Instalación y Configuración

### 1. Clonar o Descargar el Proyecto

```bash
cd c:\Users\estudiantes\Documents\RONALD\ TDG\Main
```

### 2. Crear Entorno Conda (si no existe)

```bash
# Crear nuevo entorno
conda create -n bot python=3.10

# Activar entorno
conda activate bot
```

### 3. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 4. Verificar Conexión a Ollama

```bash
python -c "import requests; print(requests.get('http://localhost:11434/api/tags').json())"
```

---

##  Componentes Principales

### 📂 Estructura del Proyecto

```
Main/
├── src/
│   ├── core/
│   │   ├── rag_pipeline.py          # Motor RAG (recuperación + generación)
│   │   └── ingest.py                # Ingesta de PDFs en ChromaDB
│   ├── interfaces/
│   │   ├── app.py                   # Streamlit (GUI web)
│   │   └── chatbot_cli.py           # CLI (línea de comandos)
│   ├── integration/
│   │   └── webhook.py               # Integración WhatsApp
│   └── utils/
│       ├── build_external_dataset.py
│       └── generate_pdf.py
│
├── evaluation/
│   ├── evaluate_ragas.py            # Evaluación RAGAS principal
│   ├── eval_quick.py                # Evaluación rápida
│   ├── evaluate.py                  # Otras evaluaciones
│   └── datasets/
│       ├── test_dataset_v2.py       # 15 preguntas
│       └── test_dataset_v5.py       # 78 preguntas
│
├── data/
│   ├── pdfs/
│   │   ├── source/                  # PDFs para ingestar
│   │   └── reference/               # PDFs de referencia
│   └── vector_store/chroma_db/      # Base de datos vectorial
│
├── results/
│   ├── evaluations/                 # CSV resultados RAGAS
│   └── reports/
│
├── config/
│   └── prompts/
│       ├── prompt1.txt              # Sistema prompt UNAL
│       └── prompt2.txt              # Sistema prompt EAN
│
├── run_all.py                       #  Orquestador 
├── requirements.txt                 # Dependencias
└── README.md
```

---

##  Cómo Correr el Chatbot

### Opción 1: Interfaz Streamlit (GUI Recomendada)

**Comando:**
```bash
streamlit run src/interfaces/app.py
```

**Características:**
- Chat conversacional visual
- Historial persistente en sesión
- Botón para reiniciar conversación
- Se abre automáticamente en `http://localhost:8501`

**Parámetros configurables en `app.py`:**
```python
OLLAMA_URL  = "http://10.4.191.115:11434"  # URL del servidor Ollama
LLM_MODEL   = "gemma3:4b"                  # Modelo generador
EMBED_MODEL = "mxbai-embed-large:latest"   # Modelo embeddings
```

---

### Opción 2: Interfaz CLI (Línea de Comandos)

**Comando básico:**
```bash
python src/interfaces/chatbot_cli.py
```

**Con opciones personalizadas:**
```bash
# Cambiar modelo LLM
python src/interfaces/chatbot_cli.py --llm llama3:latest

# Mostrar contextos recuperados
python src/interfaces/chatbot_cli.py --show-contexts

# Cambiar embedding
python src/interfaces/chatbot_cli.py --embed nomic-embed-text-latest

# Cambiar URL de Ollama
python src/interfaces/chatbot_cli.py --ollama-url http://10.4.191.115:11434
```

**Opciones disponibles:**
```
--llm MODELO              Modelo LLM a usar (default: gemma3:4b)
--embed MODELO            Modelo embedding (default: mxbai-embed-large:latest)
--ollama-url URL          URL del servidor Ollama
--show-contexts           Mostrar documentos recuperados
--top-k N                 Número de documentos a recuperar (default: 3)
```

**Comandos especiales en la interfaz:**
- `salir` - Terminar el chatbot
- `limpiar` - Reiniciar la conversación
- `ctx` - Mostrar últimos contextos

---

##  Cómo Ingestar PDFs

### Paso 1: Preparar los PDFs

1. Coloca tus archivos PDF en: `data/pdfs/source/`
2. Los PDFs deben contener información sobre servicios de salud

### Paso 2: Ejecutar Ingesta

**Ingesta básica (PDF por defecto Salud1.pdf):**
```bash
python src/core/ingest.py
```

**Con un PDF específico:**
```bash
python src/core/ingest.py --pdf mi_documento.pdf
```

**Con modelo embedding específico:**
```bash
python src/core/ingest.py --embed mxbai-embed-large:latest
python src/core/ingest.py --embed nomic-embed-text-latest
python src/core/ingest.py --embed bge-m3:latest
```

**Modo prueba (sin guardar en BD):**
```bash
python src/core/ingest.py --dry-run
```

**Con PDF personalizado y embedding:**
```bash
python src/core/ingest.py --pdf data/pdfs/source/otro_doc.pdf --embed nomic-embed-text-latest
```

### Paso 3: Verificar Ingesta

Los documentos se guardan en: `data/vector_store/chroma_db/`

ChromaDB crea colecciones con nombre: `salud_[nombre_embedding]`

Ejemplo:
- `salud_mxbai_embed_large_latest`
- `salud_nomic_embed_text_latest`

---

##  Cómo Correr RAGAS (Evaluación)

### ¿Qué es RAGAS?

RAGAS = Retrieval Augmented Generation Assessment System

**Métricas evaluadas:**
1. **Faithfulness** - ¿La respuesta es fiel a los chunks recuperados? (sin alucinaciones)
2. **AnswerRelevancy** - ¿La respuesta responde la pregunta del usuario?
3. **ContextPrecision** - ¿Los chunks recuperados son relevantes?
4. **ContextRecall** - ¿Los chunks cubren toda la información necesaria?

### Comando Básico

```bash
python evaluation/evaluate_ragas.py
```

Usa configuración por defecto:
- Juez LLM: `qwen2.5:14b`
- RAG LLM: `gemma3:4b`
- Embedding: `mxbai-embed-large:latest`
- Dataset: `v2` (15 preguntas)
- Servidor: `http://10.4.191.115:11434`

### Cambiar Modelos

```bash
# Con Llama3 como RAG LLM
python evaluation/evaluate_ragas.py --rag-llm llama3:latest

# Con neural-chat
python evaluation/evaluate_ragas.py --rag-llm neural-chat:latest

# Con gemma2
python evaluation/evaluate_ragas.py --rag-llm gemma2:latest

# Con juez más potente (qwen3.5:35b)
python evaluation/evaluate_ragas.py --judge qwen3.5:35b
```

### Cambiar Dataset de Prueba

```bash
# Dataset v2 (15 preguntas - DEFAULT)
python evaluation/evaluate_ragas.py --test-version v2

# Dataset v5 (78 preguntas)
python evaluation/evaluate_ragas.py --test-version v5
```

### Combinaciones Completas

```bash
# neural-chat con test v5
python evaluation/evaluate_ragas.py --rag-llm neural-chat:latest --test-version v5

# gemma2 con test v5
python evaluation/evaluate_ragas.py --rag-llm gemma2:latest --test-version v5

# llama3 con test v2
python evaluation/evaluate_ragas.py --rag-llm llama3:latest --test-version v2

# openhermes con test v2
python evaluation/evaluate_ragas.py --rag-llm openhermes:2.5 --test-version v2

# Juez personalizado con todos los cambios
python evaluation/evaluate_ragas.py \\
    --rag-llm llama3:latest \\
    --rag-embed nomic-embed-text-latest \\
    --judge qwen3.5:35b \\
    --embed-judge mxbai-embed-large:latest \\
    --test-version v4 \\
    --rag-url http://localhost:11434
```

### Opciones Disponibles

```
--judge MODELO              Modelo evaluador (default: qwen2.5:14b)
--embed-judge MODELO        Modelo embedding para juez (default: mxbai-embed-large:latest)
--rag-llm MODELO            Modelo LLM del pipeline (default: gemma3:4b)
--rag-embed MODELO          Modelo embedding RAG (default: mxbai-embed-large:latest)
--ollama-url URL            URL servidor juez (default: http://10.4.191.115:11434)
--rag-url URL               URL servidor RAG (default: http://10.4.191.115:11434)
--test-version {v2,v5}        Dataset a usar (default: v2)
```

### Resultados

Los resultados se guardan en: `results/evaluations/`

Nombre archivo: `ragas_official_[embed]___[rag_llm]_[timestamp].csv`

Ejemplo: `ragas_official_mxbai-embed-large-latest___neural-chat-latest_20260530_195000.csv`

---

##  Pipeline Completo (run_all.py)

El archivo `run_all.py` es el **orquestador maestro** que:
1. Verifica disponibilidad de modelos en Ollama
2. Ingesta PDFs en ChromaDB (si no existe la colección)
3. Corre evaluación RAGAS automáticamente
4. Genera reporte con resultados

### Uso Básico

```bash
python run_all.py
```

Utiliza configuración por defecto:
- LLM: `gemma3:4b`
- Embedding: `mxbai-embed-large:latest`
- Juez: `qwen2.5:14b`
- Dataset: `v2`

### Con Dataset Diferente

```bash
# Con test v2 (15 preguntas - DEFAULT)
python run_all.py --test-version v2

# Con test v5 (78 preguntas)
python run_all.py --test-version v5
```

### Con Modelos Personalizados

```bash
# Cambiar LLM del RAG
python run_all.py --rag-llm llama3.1:8b-instruct-q4_K_M

# Cambiar juez
python run_all.py --judge qwen3.5:35b

# Todos personalizados
python run_all.py \\
    --rag-llm neural-chat:latest \\
    --judge qwen2.5:14b \\
    --test-version v5
```

### Opciones Avanzadas

```bash
# Saltar ingesta (usar colección existente)
python run_all.py --skip-ingest

# Forzar re-ingesta aunque colección exista
python run_all.py --force-ingest

# Con URL Ollama personalizada
python run_all.py --ollama-url http://localhost:11434
```

### Flujo Completo Ejemplo

```bash
# Paso 1: Verificar modelos disponibles
python run_all.py --test-version v2

# Paso 2: Si funciona, probar con v5
python run_all.py --test-version v5 --skip-ingest

# Paso 3: Con neural-chat
python run_all.py --rag-llm neural-chat:latest --test-version v5 --skip-ingest

# Paso 4: Con gemma2
python run_all.py --rag-llm gemma2:latest --test-version v5 --skip-ingest
```

---

##  Referencia de Códigos

### 1. RAG Pipeline (src/core/rag_pipeline.py)

```python
from src.core.rag_pipeline import load_pipeline

# Cargar pipeline
pipeline = load_pipeline(
    llm_model="gemma3:4b",
    embed_model="mxbai-embed-large:latest",
    ollama_url="http://localhost:11434",
    top_k=3  # Número de documentos a recuperar
)

# Hacer pregunta
response = pipeline.query("¿Qué servicios ofrece el área de salud?")
print(response)
```

### 2. Ingesta (src/core/ingest.py)

```python
from src.core.ingest import ingest

# Ingestar documento
ingest(
    pdf_path="data/pdfs/source/Salud1.pdf",
    embed_model="mxbai-embed-large:latest",
    ollama_url="http://10.4.191.115:11434"
)
```

### 3. Evaluación RAGAS (evaluation/evaluate_ragas.py)

```bash
# Ejemplo más complejo
python evaluation/evaluate_ragas.py \
    --rag-llm llama3:latest \
    --rag-embed mxbai-embed-large:latest \
    --judge qwen2.5:14b \
    --embed-judge mxbai-embed-large:latest \
    --test-version v5 \
    --rag-url http://10.4.191.115:11434 \
    --ollama-url http://10.4.191.115:11434
```

---

##  Tabla de Referencia Rápida

### Arquitectura del Sistema

| Componente | Modelo | Función |
|------------|--------|---------|
| LLM | `gemma3:4b` | Generación de respuestas |
| Embeddings | `mxbai-embed-large:latest` | Vectorización de documentos |

### Datasets Disponibles

| Version | Preguntas | Origen | Tipo |
|---------|-----------|--------|------|
| v2 | 15 | Manual | Baseline |
| v5 | 78 | Automático | Completo |

---

## <a id="sos"></a> S.O.S

### Error: "No module named 'src'"

**Solución:**
```bash
# Asegúrate de estar en la carpeta Main/
cd c:\Users\estudiantes\Documents\RONALD\ TDG\Main

# Ejecuta desde allí
python run_all.py
```

### Error: "Connection refused to Ollama"

**Solución:**
1. Verifica que Ollama está ejecutándose:
```bash
ollama serve
```

2. Prueba conexión:
```bash
curl http://localhost:11434/api/tags
```

3. Si usas servidor remoto, cambia la URL:
```bash
python run_all.py --ollama-url http://10.4.191.115:11434
```

### Error: "Modelo no encontrado"

**Solución:**
1. Verifica modelos disponibles:
```bash
ollama list
```

2. Descarga el modelo:
```bash
ollama pull gemma3:4b
ollama pull mxbai-embed-large:latest
```

### ChromaDB Colección no existe

**Solución:**
1. Ejecuta ingesta:
```bash
python src/core/ingest.py
```

2. O usa run_all.py sin --skip-ingest

### Respuestas malas o vagas

**Soluciones:**
1. Aumenta `top_k` en rag_pipeline (default: 3)
2. Cambia a modelo más potente (ej: llama3 en lugar de gemma3)
3. Verifica que los PDFs se ingestionaron correctamente
4. Ejecuta RAGAS para evaluar qué está fallando

---


<p align="center">
  <img src="docs/img/banner.svg" alt="Chatbot de Salud — UNAL Sede La Paz" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white" alt="Python 3.10">
  <img src="https://img.shields.io/badge/LLM-Ollama%20local-000000?logo=ollama&logoColor=white" alt="Ollama">
  <img src="https://img.shields.io/badge/vector%20store-ChromaDB-FF6F61" alt="ChromaDB">
  <img src="https://img.shields.io/badge/evaluaci%C3%B3n-RAGAS-6A5ACD" alt="RAGAS">
  <img src="https://img.shields.io/badge/canal-Google%20Chat-00AC47?logo=googlechat&logoColor=white" alt="Google Chat">
  <img src="https://img.shields.io/badge/estado-prototipo-orange" alt="Estado: prototipo">
</p>

<p align="center">
  <a href="#3-instalación">Instalación</a> ·
  <a href="docs/despliegue/GUIA_PUESTA_EN_MARCHA.md">Guía paso a paso</a> ·
  <a href="docs/despliegue/ANEXO_A_google_chat.md">Despliegue en Google Chat</a> ·
  <a href="docs/A_arquitecturas_rag/2.3_comparacion_resultados.md">Resultados</a>
</p>

# Chatbot RAG — Área de Salud, UNAL Sede La Paz

Chatbot que responde preguntas de estudiantes sobre los servicios del Área de
Salud de Bienestar (excusas médicas, póliza de accidentes, portabilidad de EPS,
salud mental, derechos sexuales y reproductivos, emergencias en campus). Responde
**solo** con lo que dice la base de conocimiento oficial y corre 100 % local
(Ollama + ChromaDB). Se usa desde **Google Chat** con cuentas `@unal.edu.co`.

### Resultados en una mirada

| Sistema (dataset v5, 78 preguntas, media de 3 corridas) | Fidelidad | Recall ctx | Latencia |
|---|---|---|---|
| Línea base heredada | 0.893 | 0.950 | 15.6 s |
| **Agentic RAG elegido** (qwen3.5:4b + Qwen3-Reranker-0.6B) | **0.920** | 0.944 | **7.5 s** |

Bootstrap pareado (IC 95 %): misma calidad, la mitad del tiempo. Prueba con 27
usuarios reales: utilidad 4.5/5 y confianza 4.7/5.

Este README explica **cómo instalarlo, desplegarlo y usarlo**. Los resultados del
trabajo de grado están en el informe final (`docs/informe_final/`) y en
[`docs/`](docs/README.md).

> **Estado:** prototipo funcional en entorno controlado, no es un despliegue
> institucional. La rama `master` contiene la configuración elegida: **Agentic
> RAG "anterior" + modelos nuevos** (`qwen3.5:4b` + `Qwen3-Reranker-0.6B`).

---

## Contenido

1. [Arquitectura](#1-arquitectura)
2. [Requisitos](#2-requisitos)
3. [Instalación](#3-instalación)
4. [Configuración](#4-configuración)
5. [Ingesta de la base de conocimiento](#5-ingesta-de-la-base-de-conocimiento)
6. [Uso](#6-uso)
7. [Evaluación con RAGAS](#7-evaluación-con-ragas)
8. [Pruebas unitarias](#8-pruebas-unitarias)
9. [Estructura del repositorio](#9-estructura-del-repositorio)
10. [Datos y privacidad](#10-datos-y-privacidad)
11. [Anexos](#11-anexos)

---

## 1. Arquitectura

```mermaid
flowchart TD
    A([Estudiante en Google Chat]) --> B[Servidor FastAPI<br/>publica «Escribiendo...»]
    B --> C{Enrutador semántico}
    C -- saludo / fuera de tema / síntoma --> F[Respuesta fija]
    C -- pregunta --> D[Recuperación adaptativa<br/>simple: vectorial · compleja: + HyDE]
    D --> E[Reranker Qwen3-Reranker-0.6B<br/>20 candidatos → 6]
    E --> G{Puntaje máximo}
    G -- "≥ 0.90" --> S[Síntesis qwen3.5:4b<br/>DSPy, reglas + few-shot]
    G -- "0.30 a 0.90" --> V[Verificador llama3.2] --> S
    G -- "< 0.30" --> R[Reintento con HyDE] --> E
    R -. "sigue < 0.10" .-> F
    S --> T[Chequeo de teléfonos<br/>no fundamentados]
    T --> Z([Respuesta en Google Chat])

    subgraph Ingesta [Ingesta, una vez]
      K[Salud1_fuente.md] --> L[Docling: chunks por sección] --> M[mxbai-embed-large] --> N[(ChromaDB)]
    end
    N -.-> D
```

Puntos clave:

- **Sin contexto relevante no se inventa:** si ningún fragmento supera 0.10 tras
  reintentar, se responde con un texto fijo de derivación sin llamar al modelo.
  Los mensajes emocionales, de violencia o de urgencia siempre van al modelo.
- **Memoria:** últimos 4 turnos por conversación; se borra tras 30 min sin escribir.
- **Línea base** (`src/rag/baseline/`): el RAG clásico heredado (enrutador + HyDE
  + reranker). Se conserva sin cambios como referencia de la comparación.

Diseño detallado: [`docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md`](docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md).

---

## 2. Requisitos

| Componente | Usado en el proyecto | Mínimo razonable |
|---|---|---|
| Sistema operativo | Windows 11 (servidor GPU del laboratorio) | Windows, Linux o macOS |
| GPU | NVIDIA RTX A5000 (24 GB) | GPU de 8 GB para el chatbot; 16 GB+ para evaluar con el juez de 14B |
| Python | 3.10.20 | 3.10 (**no** 3.12+: `ragas` no tiene wheels en Windows) |
| [Ollama](https://ollama.com) | servidor local en el puerto 11434 | — |
| Disco | ~35 GB (modelos de Ollama + caché de Hugging Face) | — |

Modelos de Ollama:

| Modelo | Rol | ¿Necesario para el chatbot? |
|---|---|---|
| `qwen3.5:4b` | Generación de la respuesta | Sí |
| `llama3.2:latest` | Hipótesis HyDE y verificador | Sí |
| `mxbai-embed-large:latest` | Embeddings (ingesta y búsqueda) | Sí |
| `qwen3:14b` | Juez RAGAS | Solo para evaluar |

El reranker `Qwen/Qwen3-Reranker-0.6B` se descarga solo desde Hugging Face la
primera vez (con `sentence-transformers`).

---

## 3. Instalación

```powershell
git clone https://github.com/jmarquezch18-boop/RAG_jere.git
cd RAG_jere

# Entorno virtual con Python 3.10
py -3.10 -m venv .venv
.venv\Scripts\activate                     # Linux/macOS: source .venv/bin/activate

# Dependencias: versiones exactas probadas (recomendado)
pip install -r requirements-lock.txt
python tools/fix_ragas_vertexai_shim.py    # obligatorio: sin esto `import ragas` falla

# (alternativa) versiones mínimas, sin fijar
# pip install -r requirements.txt

# Modelos
ollama pull qwen3.5:4b
ollama pull llama3.2:latest
ollama pull mxbai-embed-large:latest
ollama pull qwen3:14b                      # solo si vas a evaluar
```

> **Disco C: lleno (Windows):** se puede mover la caché de Hugging Face con
> `$env:HF_HOME = "D:\ruta\_hf_cache"` y los modelos de Ollama con
> `OLLAMA_MODELS`. La carpeta `_hf_cache/` ya está en `.gitignore`.

---

## 4. Configuración

### 4.1 Archivo único: `src/config.py`

Toda la configuración (modelos, rutas, umbrales) vive en
[`src/config.py`](src/config.py). Para ver la configuración activa:

```powershell
python src/config.py
```

| Parámetro | Valor | Qué controla |
|---|---|---|
| `LLM_MODEL` | `qwen3.5:4b` | Generador (razonamiento desactivado con `think=False`) |
| `HYDE_MODEL` / `AGENTIC_VERIFIER_MODEL` | `llama3.2:latest` | HyDE y verificador |
| `EMBED_MODEL` | `mxbai-embed-large:latest` | Embeddings; define el nombre de la colección |
| `RERANK_MODEL` | `Qwen/Qwen3-Reranker-0.6B` | Cross-encoder |
| `TOP_K` / `RERANK_POOL_K` | 6 / 20 | Fragmentos al LLM / candidatos al reranker |
| `AGENTIC_SCORE_HIGH` / `AGENTIC_SCORE_LOW` | 0.90 / 0.30 | Umbrales CRAG |
| `JUDGE_LLM` / `JUDGE_EMBED` | `qwen3:14b` / `mxbai-embed-large:latest` | Juez RAGAS |
| `PDF_PATH` | `data/pdfs/reference/Salud1_fuente.md` | Fuente de conocimiento (validada por el Área de Salud) |

> Si cambias `EMBED_MODEL` tienes que volver a hacer la ingesta (sección 5).

### 4.2 Variables de entorno

| Variable | Obligatoria para | Ejemplo |
|---|---|---|
| `OLLAMA_URL` | Todo (no tiene valor por defecto a propósito) | `http://localhost:11434` |
| `GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL` | Google Chat | `<cuenta>@<proyecto>.iam.gserviceaccount.com` |
| `GOOGLE_CHAT_WEBHOOK_URL` | Google Chat (modo webhook, recomendado) | `https://<dominio-fijo>.ngrok-free.app` |
| `GOOGLE_CHAT_PUBSUB_SUBSCRIPTION` | Google Chat (modo Pub/Sub) | `projects/<id>/subscriptions/<nombre>` |
| `PYTHONUNBUFFERED` | Recomendada para los servidores | `1` |

```powershell
$env:OLLAMA_URL = "http://localhost:11434"     # PowerShell
export OLLAMA_URL=http://localhost:11434       # bash
```

---

## 5. Ingesta de la base de conocimiento

El repositorio ya trae la colección de ChromaDB construida
(`data/vector_store/chroma_db/`), así que **no hace falta ingestar para
empezar**. Hay que hacerlo solo si cambia la fuente o el modelo de embedding:

```powershell
python src/core/ingest.py --dry-run     # solo muestra las secciones, no toca nada
python src/core/ingest.py               # reconstruye la colección
```

Para actualizar el contenido: editar `data/pdfs/reference/Salud1_fuente.md`,
volver a ingestar y reiniciar el servidor del chatbot. Cada cambio de contenido
debería revisarlo el Área de Salud.

> ChromaDB deja carpetas huérfanas de colecciones anteriores tras cada
> reconstrucción; se pueden borrar (ver Anexo B).

---

## 6. Uso

### 6.1 Google Chat (forma principal de uso)

Resumen. Si es la primera vez, sigue la
**[guía de puesta en marcha](docs/despliegue/GUIA_PUESTA_EN_MARCHA.md)**. El
detalle técnico está en el **[Anexo A](docs/despliegue/ANEXO_A_google_chat.md)**.

Hay dos cosas que **no están en el repositorio** y hay que preparar en cada PC:
**ngrok** (programa, token secreto y dominio fijo) y el archivo de arranque
**`lanzar_google_chat.bat`**, que se crea a partir de
`tools/plantilla_lanzar_google_chat.bat`.

```powershell
# 1. Credenciales (vencen: repetir cada día de uso)
gcloud auth application-default login

# 2. Túnel con dominio fijo hacia el puerto 8080
ngrok http --url=<dominio-fijo>.ngrok-free.app 8080

# 3. Servidor (en otra terminal)
$env:OLLAMA_URL = "http://localhost:11434"
$env:GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL = "<cuenta>@<proyecto>.iam.gserviceaccount.com"
$env:GOOGLE_CHAT_WEBHOOK_URL = "https://<dominio-fijo>.ngrok-free.app"
$env:PYTHONUNBUFFERED = "1"
python -m uvicorn src.channels.google_chat.server:app --host 0.0.0.0 --port 8080
```

Luego, en Google Chat, buscar la app y escribirle. Comandos dentro del chat:

| Escribir | Efecto |
|---|---|
| cualquier pregunta | Respuesta del chatbot (primero aparece "Escribiendo...") |
| `reportar` o `feedback` | Guarda la última pregunta y respuesta en `logs/chat_feedback.md` para revisarla |

Sin túnel: el modo **Pub/Sub** (`python -m src.channels.google_chat.pubsub_worker`)
no necesita URL pública. Ver el Anexo A, sección A.6.

### 6.2 Desde Python (Agentic RAG)

```python
from src.rag.agentic import load_agentic_pipeline

rag = load_agentic_pipeline()                       # variante A1-rápida
pred = rag(question="¿Cómo activo la póliza de accidentes?")
print(pred.answer)
print(pred.step_timings)        # decisión CRAG, puntaje máximo, llamadas al LLM, tiempos
```

### 6.3 Terminal y Streamlit (línea base)

Estas dos interfaces cargan la **línea base**, no el Agentic. Sirven para
pruebas locales y demostraciones rápidas.

```powershell
python src/interfaces/chatbot_cli.py --show-contexts
streamlit run src/interfaces/app.py                 # http://localhost:8501
```

---

## 7. Evaluación con RAGAS

Métricas: fidelidad, relevancia de respuesta, precisión y recall de contexto.
Datasets: `v2` (15 preguntas) y `v5` (78 preguntas), validados por el Área de Salud.

```powershell
# Agentic RAG (configuración elegida)
python evaluation/evaluate_ragas.py --arch agentic --test-version v5

# Línea base
python evaluation/evaluate_ragas.py --arch baseline --test-version v5

# Orquestador (ingesta si falta + evaluación de la línea base)
python run_all.py --skip-ingest --test-version v2
```

- Los CSV quedan en `results/2_agentic/` o `results/1_baseline/`.
- Una corrida de v5 con el juez de 14B tarda varias horas. Para seguir el avance: `python tools/ver_progreso.py`.
- Para comparar contra un segundo juez: `tools/rejudge_with_second_judge.py`. Para resumir varias corridas: `tools/mostrar_comparacion.py`.
- Los resultados oficiales son la media de 3 corridas por dataset.
- **Ojo con la línea base:** `config.py` cambia los modelos de las dos
  arquitecturas a la vez. En `master` (modelos nuevos), `--arch baseline` **no**
  reproduce la línea base del informe. Para eso hay que usar el tag
  `baseline-limpio-v1`.

---

## 8. Pruebas unitarias

```powershell
python -m pytest tests/
```

No necesitan Ollama, ChromaDB ni GPU; tardan unos segundos. Cubren el
enrutador, la deduplicación y el rerank, el chequeo de teléfonos no
fundamentados y el enrutador semántico. Detalle en [`tests/README.md`](tests/README.md).

---

## 9. Estructura del repositorio

```
src/config.py              configuración única
src/core/ingest.py         ingesta (Docling → chunks → ChromaDB)
src/rag/baseline/          línea base heredada (referencia, no modificar)
src/rag/agentic/           Agentic RAG A1-rápida (configuración elegida)
src/channels/google_chat/  server.py (webhook) y pubsub_worker.py (Pub/Sub)
src/interfaces/            chatbot_cli.py y app.py (Streamlit), con la línea base
evaluation/                evaluate_ragas.py y datasets v2 / v5
tests/                     pruebas unitarias (pytest)
tools/                     utilidades: encuesta, calibración CRAG, latencias, comparaciones
data/                      fuente de conocimiento y ChromaDB
results/                   CSV de RAGAS por arquitectura y comparaciones
docs/                      plan, frentes A y B, despliegue, informe final, bitácoras
run_all.py                 orquestador ingesta + evaluación
```

`MANUAL_USUARIO.md` es el manual del sistema heredado. Usa modelos anteriores
(`gemma3:4b`); para la versión actual vale este README.

---

## 10. Datos y privacidad

- Los mensajes de salud son **datos sensibles** (Ley 1581 de 2012). El prototipo
  avisa a quien agrega el bot que no debe escribir datos personales reales.
- El servidor guarda logs locales en `logs/`: conversaciones, reportes y
  encuesta. **Nunca se suben al repositorio** (están en `.gitignore`).
- No se versionan claves, credenciales, scripts de arranque con datos de la
  cuenta (`lanzar_google_chat.bat`) ni datos reales de estudiantes.
- Pasos institucionales pendientes para producción: ver el Anexo A, sección A.9.

---

## 11. Anexos

| Anexo | Contenido |
|---|---|
| [Guía de puesta en marcha](docs/despliegue/GUIA_PUESTA_EN_MARCHA.md) | Paso a paso para quien nunca ha montado el chatbot, con el `.bat` de arranque |
| [A. Despliegue en Google Chat](docs/despliegue/ANEXO_A_google_chat.md) | Proyecto de Google Cloud, cuenta de servicio, túnel, modo Pub/Sub, encuesta, hoja de ruta a producción |
| [B. Solución de problemas](docs/despliegue/ANEXO_B_solucion_problemas.md) | Errores conocidos y cómo se resolvieron |
| [Comparación de arquitecturas](docs/A_arquitecturas_rag/2.3_comparacion_resultados.md) | Resultados RAGAS y elección |
| [Historial de experimentos](docs/A_arquitecturas_rag/2.4_historial_experimentos.md) | Todo lo probado, con cifras |
| [Requisitos y normativa de mensajería](docs/B_mensajeria/requisitos_y_normativa.md) | WhatsApp, Telegram y Google Chat; Ley 1581 |
| [Limpieza del sistema heredado](docs/bitacoras/LIMPIEZA_DE_JUAN.md) | Cómo se hizo reproducible la línea base |

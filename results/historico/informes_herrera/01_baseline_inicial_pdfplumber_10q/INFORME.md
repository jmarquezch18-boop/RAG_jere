# Checkpoint — Baseline v2: todas las métricas sobre 0.70

**Fecha del checkpoint:** 23 de abril de 2026
**Autor:** Ronald — Pasantía Universidad Nacional de Colombia, Sede de La Paz
**Pipeline:** Chatbot del Área de Salud (RAG + DSPy + Chroma + Ollama)

---

## 1. Objetivo del checkpoint

Consolidar el estado actual del pipeline RAG como baseline estable antes de
empezar la segunda fase de optimización, cuya meta es llevar las cuatro
métricas de RAGAS por encima de **0.90**.

Este documento deja constancia de la configuración, los resultados exactos
por pregunta, las decisiones que permitieron superar el umbral de 0.70 y los
puntos débiles identificados de cara al siguiente iterado.

---

## 2. Configuración al momento del checkpoint

| Componente | Valor |
|---|---|
| Modelo de generación (RAG) | `qwen2.5:14b` |
| Modelo HyDE (hipótesis) | `llama3.2:latest` (3B) |
| Modelo de embedding | `qwen3-embedding:4b` |
| Juez RAGAS (LLM) | `qwen2.5:14b` |
| Juez RAGAS (embedding) | `nomic-embed-text:latest` |
| Servidor Ollama | `http://<IP-GPU-universidad>:11434` (GPU universidad A2000 16 GB) |
| Vector store | ChromaDB local (`./chroma_db`) |
| TOP_K retriever | 6 |
| Dataset de evaluación | `test_dataset_v2.py` (10 preguntas) |
| `max_workers` RAGAS | 1 (secuencial para no saturar la GPU) |
| `timeout` RAGAS | 1200 s |
| `max_retries` RAGAS | 20 |

## 3. Resultados — promedios globales

| Métrica | Valor | Umbral 0.70 | Umbral 0.90 (objetivo) |
|---|---|---|---|
| Faithfulness | **0.821** | ✓ | faltan 0.079 |
| Answer relevancy | **0.770** | ✓ | faltan 0.130 |
| Context precision | **0.740** | ✓ | faltan 0.160 |
| Context recall | **0.900** | ✓ | en el umbral |
| Timeouts | **1** (sobre 40 evaluaciones) | — | — |
| Tiempo de evaluación | **1 968 s** (~33 min) | — | — |

## 4. Resultados por pregunta

| # | Pregunta (resumen) | Faith | AR | CP | CR |
|---|---|---|---|---|---|
| Q1 | Desmayo de un compañero en el campus (sábado noche) | 0.833 | 0.754 | 0.608 | 1.000 |
| Q2 | Caída en bicicleta, activar póliza de accidentes | 0.600 | 0.715 | 0.867 | 1.000 |
| Q3 | Gripe + clínica privada + convalidación | 1.000 | 0.748 | 1.000 | 0.667 |
| Q4 | Portabilidad EPS 8 meses en La Paz | 1.000 | 0.858 | 1.000 | 1.000 |
| Q5 | Viernes + dolor de cabeza (fuera de horario) | 0.750 | 0.905 | 0.780 | 1.000 |
| Q6 | Estrés + opciones no-psicoterapia | 1.000 | 0.544 | 0.333 | 0.833 |
| Q7 | Ideación suicida de un amigo en el campus | 0.400 | 0.799 | 1.000 | 1.000 |
| Q8 | Ataques de ansiedad en la madrugada | 1.000 | 0.769 | 0.806 | 0.800 |
| Q9 | Tiempo de respuesta del Área de Salud | 1.000 | 0.827 | 0.412 | NaN |
| Q10 | Planificación familiar y asesoría DSR | 0.625 | 0.781 | 0.590 | 0.800 |

## 5. Progresión de corridas (histórico)

| Corrida | Faith | AR | CP | CR | Timeouts | Cambio clave |
|---|---|---|---|---|---|---|
| 1 | 0.778 | 0.639 | 0.762 | 0.967 | 5 | dataset v2 inicial |
| 2 | 0.863 | 0.594 | 0.755 | 0.862 | 3 | fix JSON + num_predict 4096 |
| 3 | 0.877 | 0.685 | 0.679 | 0.904 | 2 | Rule 4 (documentos) condicionada |
| **4** | **0.821** | **0.770** | **0.740** | **0.900** | **1** | **Rule 7 concisión + TOP_K 6 + Q9 reescrita** |

## 6. Decisiones arquitectónicas que llevaron sobre el umbral

### 6.1 Prompt del sistema (rag_pipeline.py)

- **Regla 5 (DOCUMENTOS) condicionada.** La lista de los ocho requisitos del
  documento médico ya no se despliega en cada respuesta, solo cuando el
  estudiante pregunta explícitamente por los requisitos. Esto recortó los
  claims NLI que debía verificar el juez y detuvo los timeouts estructurales
  de las preguntas de convalidación.

- **Regla 7 (ESTRUCTURA) condicionada.** Se eliminó la obligación de
  responder siempre en el formato "qué es → pasos → plazo → contacto". Ahora
  el bot responde solo lo preguntado.

- **Regla 7b (CONCISIÓN).** Añadida como regla explícita de longitud
  mínima. Prohíbe preámbulos del tipo "entiendo tu situación..." y
  cláusulas finales del tipo "además recuerda que...". Esta fue la
  intervención de mayor impacto sobre `answer_relevancy`.

### 6.2 Retriever

- **TOP_K pasó de 8 a 6.** Los chunks 7 y 8 aportaban ruido que el juez
  RAGAS calificaba como "irrelevante", deprimiendo `context_precision`. La
  reducción también acortó el tiempo de evaluación en ~25%.

- **HyDE con modelo pequeño.** La generación de la hipótesis HyDE pasó a
  `llama3.2:latest` (3B), manteniendo `qwen2.5:14b` para la respuesta. Esto
  liberó VRAM, redujo latencia por pregunta y no afectó la calidad de la
  recuperación.

### 6.3 Dataset de evaluación

- **Q3 simplificada.** Se retiró la parte "qué requisitos debe cumplir el
  papel" y se redujo el ground truth para mantener el número de claims NLI
  por debajo del punto donde el juez colapsa.

- **Q4 reducida.** Se recortaron los detalles de "datos mínimos que debe
  contener la solicitud de portabilidad" y el fragmento sobre urgencias,
  dejando el concepto principal (portabilidad + rango temporal + notificar
  por web o correo).

- **Q9 reescrita por completo.** La versión anterior preguntaba por la
  excepción al plazo de 30 días; los documentos no contienen esa excepción
  de forma clara, por lo que el bot respondía con el fallback de
  "no tengo esa información", y AnswerRelevancy lo castigaba con 0.000. La
  nueva pregunta apunta al plazo de respuesta del Área de Salud (5 días
  hábiles), que sí está en los documentos.

### 6.4 Configuración del juez

- **`format="json"` desactivado.** Con `qwen2.5:14b`, activar el formato
  JSON forzado en Ollama provocaba que el modelo devolviera JSON
  sintácticamente válido pero con envoltura `{code, data}` que rompía el
  esquema esperado por RAGAS. Se eliminó y se delegó el formato al prompt
  de sistema `_ANTI_WRAPPER`.

- **`num_predict=4096`.** Antes `1024` truncaba las respuestas del juez en
  preguntas con muchos claims NLI. 4096 da margen suficiente.

- **`max_retries=20`, `timeout=1200`.** Pasar de los valores por defecto a
  estos permitió absorber reintentos puntuales sin marcar la pregunta como
  fallida.

---

## 7. Puntos débiles identificados para la próxima iteración

Para subir de 0.77 a ≥0.90 hay que atacar los casos específicos que están
empujando el promedio hacia abajo. En orden de impacto:

### 7.1 Faithfulness (0.82 → 0.90)

Los casos que más bajan la media son **Q7 (0.400)** y **Q2 (0.600)**.

- **Q7** (ideación suicida): el bot menciona pasos o recursos que no están
  literalmente en los chunks recuperados. Opciones: (a) ampliar el chunk
  específico de "riesgo suicida" en la base; (b) ajustar el prompt para que
  no rellene con información general de emergencia cuando el tema es
  ideación suicida; (c) añadir una regla explícita para citar el CRUE 320
  565 31 59 sólo si aparece en contexto.

- **Q2** (póliza accidentes): el bot añade detalles de cobertura que no
  aparecen en el chunk recuperado. Revisar qué chunks está devolviendo el
  retriever para esta pregunta concreta.

### 7.2 Context precision (0.74 → 0.90)

Casos críticos: **Q6 (0.333)**, **Q9 (0.412)**, **Q10 (0.590)**.

- **Q6** (estrés + no psicoterapia): el retriever trae chunks de crisis
  mental y atención general, pero la pregunta es sobre acompañamiento
  informal. Habría que enriquecer el índice con chunks más específicos
  sobre "orientación breve" o "acompañamiento sin diagnóstico".

- **Q9** (plazo 5 días hábiles): el retriever trae varios chunks de
  convalidación pero la respuesta específica está en un solo fragmento. Un
  reranker en la capa posterior al retriever podría priorizarlo.

- **Q10** (planificación familiar): similar a Q6, los chunks sobre DSR son
  dispersos. Revisar la segmentación del PDF para esta sección.

### 7.3 Context recall (0.90 → 0.95+)

Ya está en el umbral. El único caso problemático es **Q9 con NaN** por el
timeout puntual del juez. Subir `max_retries` a 30 o mover el juez a un
modelo más estable (`qwen3.5:35b`) debería eliminar el NaN.

### 7.4 Answer relevancy (0.77 → 0.90)

Caso crítico: **Q6 (0.544)**. Correlaciona con el `context_precision`
bajo de esa misma pregunta — el bot responde sobre psicoterapia formal
cuando la pregunta pide alternativas. Al mejorar la recuperación para Q6,
la relevancia también debería subir.

---

## 8. Plan para la fase 0.90+

1. **Reranker BGE o Cohere encima del retriever actual.** Con TOP_K=10-12
   del retriever y reranker que devuelva los 5-6 mejores, se espera que
   `context_precision` suba a 0.85+ sin comprometer `context_recall`.

2. **Resegmentación del PDF fuente** con chunks más pequeños y solapamiento
   mayor en las secciones de salud mental y DSR, para aliviar Q6 y Q10.

3. **Validación cruzada con juez `qwen3.5:35b`** para descartar que las
   métricas estén siendo penalizadas por limitaciones del juez
   `qwen2.5:14b` y no del pipeline.

4. **Añadir 5 preguntas más al dataset** (total 15) para reducir la
   varianza por pregunta. Con 10 preguntas, un solo caso malo mueve el
   promedio 0.04-0.05 puntos.

5. **Evaluar un embedder alternativo** (`bge-m3` multilingüe) como
   comparación contra `qwen3-embedding:4b`, para verificar que el cuello
   de botella no está ahí.

---

## 9. Archivos de referencia en este checkpoint

- `INFORME.md` — este documento.
- `ragas_baseline_v2.csv` — CSV con resultados completos por pregunta, con
  las columnas `question`, `retrieved_contexts`, `response`, `reference`,
  `faithfulness`, `answer_relevancy`, `context_precision`,
  `context_recall`.

Para reproducir la corrida exacta:

```bash
python run_all.py --skip-ingest --judge qwen2.5:14b
```

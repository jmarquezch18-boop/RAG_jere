# Checkpoint v3 — Post-migración Docling + chunking fino

**Fecha del checkpoint:** 28 de abril de 2026
**Autor:** Ronald — Pasantía Universidad Nacional de Colombia, Sede de La Paz
**Pipeline:** Chatbot del Área de Salud (RAG + DSPy + Chroma + Ollama)

---

## 1. Objetivo del checkpoint

Consolidar el primer salto significativo después del baseline v2 (corrida 4
del 23 de abril). En esta iteración se aplicaron cuatro cambios mayores:

1. Migración del parser PDF de **pdfplumber → Docling**, con el objetivo de
   poder probar el chatbot con cualquier dataset sin adaptar heurísticas.
2. **Chunking fino** (1500 chars) en secciones de salud mental y DSR para
   atacar las preguntas Q6, Q7 y Q10 del INFORME anterior.
3. Cambio de `dspy.ChainOfThought` → `dspy.Predict` y reducción de demos
   few-shot de 8 a 5, para reducir tokens generados.
4. **Corrección del ground truth de Q10**: el baseline tenía "oficina 201"
   donde el PDF decía "oficina 202", y mencionaba detalles que el PDF no
   contiene. Reescrito a lo que la sección "Activación de rutas por salud"
   realmente dice.

Adicionalmente, se cachean en `__init__` del retriever los documentos y
metadatos de ChromaDB, ahorrando ~200-400 ms por consulta.

---

## 2. Configuración al momento del checkpoint

| Componente | Valor |
|---|---|
| Modelo de generación (RAG) | `qwen2.5:14b` |
| Modelo HyDE (hipótesis) | `llama3.2:latest` (3B) |
| Modelo de embedding | `qwen3-embedding:4b` |
| Reranker (cross-encoder) | `BAAI/bge-reranker-v2-m3` (568M) |
| Juez RAGAS (LLM) | `qwen2.5:14b` |
| Juez RAGAS (embedding) | `nomic-embed-text:latest` |
| Servidor Ollama | `http://<IP-GPU-universidad>:11434` (GPU universidad A2000 12 GB) |
| Vector store | ChromaDB local (`./chroma_db`) |
| Parser PDF | **Docling 2.x** (reemplaza pdfplumber) |
| TOP_K retriever | 6 (después del rerank) |
| RERANK_POOL_K | 20 (chunks que ve el cross-encoder) |
| Chunks totales | **47** (vs ~35 del baseline v2) |
| Secciones con chunking fino (1500 chars) | Linea Vital, Primera escucha, Crisis de salud mental, Riesgo suicida |
| Dataset de evaluación | `test_dataset_v2.py` (10 preguntas, Q10 corregida) |
| `max_workers` RAGAS | 1 (secuencial para no saturar la GPU) |
| `timeout` RAGAS | 1500 s |
| `max_retries` RAGAS | 30 |

---

## 3. Resultados — promedios globales

| Métrica | v2 (baseline) | v3 (esta corrida) | Δ | Umbral 0.90 |
|---|---|---|---|---|
| Faithfulness | 0.821 | **0.821** | =  | faltan 0.079 |
| Answer relevancy | 0.770 | **0.733** | **−0.037** | faltan 0.167 |
| Context precision | 0.740 | **0.902** | **+0.162** 🎯 | faltan ~0.000 ✓ |
| Context recall | 0.900 | **0.927** | **+0.027** | en zona |
| Timeouts | 1 | **0** | −1 | — |

**Promedio simple v2:** 0.808 → **v3:** 0.846 (**+0.038**).

---

## 4. Resultados por pregunta

| # | Pregunta (resumen) | Faith | AR | CP | CR |
|---|---|---|---|---|---|
| Q1 | Desmayo de un compañero en el campus (sábado noche) | 0.800 | 0.757 | **1.000** | 1.000 |
| Q2 | Caída en bicicleta, activar póliza de accidentes | 0.667 | 0.704 | 0.722 | 1.000 |
| Q3 | Gripe + clínica privada + convalidación | 0.867 | 0.671 | 1.000 | **1.000** |
| Q4 | Portabilidad EPS 8 meses en La Paz | 0.875 | 0.870 | 0.967 | 1.000 |
| Q5 | Viernes + dolor de cabeza (fuera de horario) | **0.333** ⚠ | 0.859 | 1.000 | **0.600** ⚠ |
| Q6 | Estrés + opciones no-psicoterapia | 1.000 | 0.677 | **1.000** 🎯 | 0.667 |
| Q7 | Ideación suicida de un amigo en el campus | **1.000** 🎯 | **0.527** ⚠ | 1.000 | 1.000 |
| Q8 | Ataques de ansiedad en la madrugada | 0.833 | 0.880 | 0.667 | 1.000 |
| Q9 | Tiempo de respuesta del Área de Salud | 1.000 | 0.673 | **1.000** 🎯 | **1.000** 🎯 |
| Q10 | Planificación familiar y asesoría DSR | 0.833 | 0.709 | 0.667 | 1.000 |

🎯 = mejora significativa vs v2.   ⚠ = regresión que requiere atención.

---

## 5. Cambios decisivos en este checkpoint

### 5.1 Migración a Docling

`ingest.py` reescrito completamente. La función pública `load_sections()`
mantiene la misma firma `[(title, content, page), ...]` para no romper el
resto del pipeline. Se añadió:

- Detección de títulos truncados (Docling parte algunos headings de dos
  líneas; los unimos en post-proceso).
- Soporte de tablas exportadas a markdown como parte del contenido.
- Flag `--dry-run` que parsea sin tocar Ollama ni ChromaDB.
- Flag `--pdf` para indexar cualquier PDF, no solo Salud1.pdf.
- Flag `--ollama-url` para desacoplar de la GPU universitaria.

Backup del parser anterior: `ingest_pdfplumber.py.bak`.

### 5.2 Chunking fino para salud mental y DSR

En `_max_chunk_chars()`, las secciones cuyo título contiene palabras de
salud mental (`mental`, `psico`, `escucha`, `vital`, `suicid`, `ansied`,
`estres`, `emocion`, `duelo`, `crisis`) o DSR (`sexual`, `reproductiv`,
`planificacion`, `dsr`, `anticoncep`) se dividen en chunks de máximo
**1500 chars** en vez de los 2500 default. Esto produjo cuatro secciones
en modo fino para Salud1.pdf: Linea Vital, Primera escucha, Crisis de
salud mental, Riesgo suicida.

### 5.3 Corrección de Q10 ground truth

El ground truth anterior tenía dos problemas:

1. Decía "oficina 201" pero el PDF dice **oficina 202**.
2. Mencionaba detalles (correo, distinción con medicina general por
   enfermedad) que no están en la sección DSR del PDF.

Reescrito para reflejar fielmente lo que dice "Activación de rutas por
salud": asesoría con medicina general sobre DSR, hábitos, articulación
con red de atención y aseguramiento; martes 8-12 m en oficina 202 bloque
20; agendamiento por enlace de Google Calendar.

### 5.4 Pipeline más liviano

- `dspy.ChainOfThought` → `dspy.Predict`: elimina el campo `reasoning`
  que se generaba antes del answer, reduciendo ~30-40 % de tokens
  generados por consulta.
- Demos few-shot 8 → 5: se eliminaron las redundantes con el system
  prompt (formato Excel, número AP solo, correo solo). Quedaron las
  cinco críticas: convalidación, plazos, Primera Escucha, negación con
  history, emergencia en campus.

### 5.5 Caché del retriever

`HyDERetriever.__init__` ahora trae `collection.get(...)` una sola vez
y pre-normaliza con `_strip_accents().lower()` documentos y secciones.
Antes esto se hacía en cada `__call__`. Ahorro estimado: 200-400 ms
por consulta.

---

## 6. Análisis de los movimientos

### 6.1 Las grandes ganancias

**Q6 (estrés sin psicoterapia)**: CP 0.333 → 1.000. El chunking fino en
Primera Escucha y Crisis de salud mental hizo que el retriever encontrara
los chunks correctos en vez de traer ruido de psicoterapia formal. Era
exactamente el caso problemático del INFORME anterior.

**Q7 (ideación suicida)**: Faith 0.400 → 1.000. El bot ahora cita
literalmente CRUE 320 565 31 59 sin rellenar con conocimiento general.
Era el peor caso de faithfulness del baseline.

**Q9 (plazo de respuesta)**: CP 0.412 → 1.000, CR NaN (timeout) → 1.000.
Doble ganancia: el reranker priorizó el chunk con "5 días hábiles" y el
juez ya no se cuelga.

**Q1 (desmayo sábado)**: CP 0.608 → 1.000. El reranker BGE filtró ruido.

**Q10 (planificación familiar)**: Faith 0.625 → 0.833, CR 0.800 → 1.000.
La corrección del ground truth alineó la métrica con la realidad.

### 6.2 Las regresiones

**Q5 (viernes dolor de cabeza)** ⚠: Faith 0.750 → **0.333**, CR 1.000 →
**0.600**. La pregunta tiene síntomas leves que la Regla 3 del prompt
interpreta como emergencia y dispara la respuesta de AP 320 524 11 08
sin contextualizar el horario lun-jue 8-12 ni la alternativa de EPS para
viernes. El bot pierde la mitad del ground truth y hace un claim ("para
dolor de cabeza llama AP") que no está en los chunks.

**Q7 AR**: Faith perfecta pero AR 0.799 → 0.527. La respuesta del bot
es estructurada y correcta, pero la métrica AnswerRelevancy genera
preguntas inversas demasiado procedurales que no matchean con la
intención urgente y personal de "qué hago". Esto parece más un quirk
de la métrica con respuestas en lista que un problema real del bot.

---

## 7. Plan para la próxima iteración

### 7.1 Atacar Q5 — fix de Regla 3 (alto impacto)

La Regla 3 del system prompt dispara emergencia para cualquier mención
de "siento mal", sin distinguir síntomas leves de urgencias reales.
Opciones, en orden de preferencia:

1. **Suavizar Regla 3**: añadir condición que pida que la pregunta indique
   urgencia (verbos como "se desmayó", "está inconsciente", "qué hago
   AHORA") en vez de solo síntomas. Para "dolor de cabeza" + "hay
   servicio" deja al retriever responder.
2. **Reescribir como router pre-retrieval**: detectar emergencia con un
   regex/clasificador antes del retrieval e inyectar el chunk de AP
   forzadamente solo cuando dispare. Esto saca dependencia del prompt.
3. **Quitar Regla 3 entera y confiar en chunks**: el chunk de "Área
   Protegida" ya tiene la info; si el retriever lo encuentra, responde.

### 7.2 Q7 AR — probablemente no hay fix concreto

El AR bajo aquí parece artefacto de la métrica con respuestas estructuradas.
La respuesta es factualmente correcta y fiel. Antes de tocar el prompt
habría que verificar si reformular como prosa en vez de lista numerada
mejora AR sin perder Faith. Riesgo: perder claridad en una respuesta
crítica.

### 7.3 Reducir dependencia del system prompt (estratégico)

Para que el chatbot sea probable con otros datasets sin reescritura
profunda, separar `_INSTRUCTIONS` en dos:

- **Behavioral**: idioma, no especular, trazabilidad, datos exactos,
  estructura mínima, manejo de saludos. Reusable en cualquier dominio.
- **Domain-specific**: Reglas 3, 4, 5, 12 (emergencias, convalidación,
  documentos, hechos fijos). Configurables por dataset.

Esto convierte la adaptación a un dataset nuevo en "edita un archivo de
~50 líneas + corre ingest" en vez de las 1-2 horas actuales de
reescritura profunda.

### 7.4 Resolver Q2 (CP -0.14)

CP de Q2 (caída bicicleta) bajó. Antes era 0.867, ahora 0.722. El
reranker pudo haber filtrado un chunk útil. Investigar cuáles chunks
está devolviendo el retriever en esa pregunta.

### 7.5 Ampliar dataset

Subir test_dataset_v2 de 10 a 15 preguntas reduciría la varianza por
pregunta (hoy un solo caso malo mueve el promedio 0.04-0.05).

---

## 8. Archivos de este checkpoint

- `INFORME.md` — este documento.
- `ragas_v3.csv` — CSV completo de la corrida con `question`,
  `retrieved_contexts`, `response`, `reference`, `faithfulness`,
  `answer_relevancy`, `context_precision`, `context_recall`.

Para reproducir la corrida exacta:

```bash
# en tu PC (ingest local con Docling)
python ingest.py --ollama-url http://localhost:11434

# en la red de la U (RAGAS contra GPU universidad)
python run_all.py --skip-ingest --ollama-url http://<IP-GPU-universidad>:11434
```

---

## 9. Estado del proyecto

Consolidado: tres de cuatro métricas RAGAS sobre 0.82, una sobre 0.90,
recall sobre 0.92. Promedio simple **0.846**. Cero timeouts en esta
corrida. Pipeline reproducible end-to-end en menos de 50 minutos.

Pendiente: alcanzar el umbral 0.90 en las cuatro métricas. Las
intervenciones identificadas (suavizar Regla 3, ampliar dataset,
investigar Q2) son acotadas y no requieren cambios estructurales.

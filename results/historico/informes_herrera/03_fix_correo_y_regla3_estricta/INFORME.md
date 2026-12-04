# Checkpoint v3.4 — Eliminación de fabricación de correo + Regla 3 estricta

**Fecha del checkpoint:** 29 de abril de 2026
**Autor:** Ronald — Pasantía Universidad Nacional de Colombia, Sede de La Paz
**Pipeline:** Chatbot del Área de Salud (RAG + DSPy + Chroma + Ollama)

> **NOTA METODOLÓGICA (actualizada el 29 de abril, post-validación):**
> Los números reportados en este INFORME son el **promedio sobre 3
> corridas independientes con el mismo código** (v3.4, v3.5, v3.6),
> no una corrida puntual. La primera versión de este documento reportó
> Faith=0.918 basándose en una sola corrida (v3.4). Las dos corridas
> de validación posteriores (v3.5: Faith=0.876, v3.6: Faith=0.781)
> revelaron que con un dataset de 10 preguntas y un juez LLM no
> determinista, la varianza por corrida puede llegar a ±0.07 en Faith.
> El número honesto y reproducible es el promedio sobre 3 corridas.

---

## 1. Objetivo del checkpoint

Consolidar el estado del pipeline después de dos intervenciones
quirúrgicas sobre el system prompt:

1. **Regla 3 (emergencias) endurecida con triggers estrictos** (v3.1):
   evita que el bot active la respuesta de emergencia para preguntas
   sobre síntomas leves o consultas informativas.
2. **Regla 12 condicional + anti-fabricación de correo** (v3.4): el
   correo del Área de Salud solo se cita cuando la pregunta es sobre
   servicios internos del área. Para trámites externos (EPS, póliza,
   portabilidad, traslado, movilidad), el bot tiene prohibido añadir
   contacto del Área de Salud al final.

Resultado validado sobre **3 corridas**:
- Faith promedio: 0.804 (pre-fix) → **0.858** (post-fix) — **+0.054** sostenido.
- AR promedio: 0.726 → **0.758** — **+0.032** sostenido.
- CP promedio: 0.916 → **0.921** — estable.
- CR promedio: 0.883 → 0.859 — leve regresión dentro de ruido.
- Promedio simple agregado: 0.832 → **0.849** — **+0.017** sostenido.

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
| Parser PDF | Docling 2.x |
| TOP_K retriever | 6 (después del rerank) |
| RERANK_POOL_K | 20 |
| Chunks totales | 47 |
| Secciones con chunking fino (1500 chars) | Linea Vital, Primera escucha, Crisis de salud mental, Riesgo suicida |
| Dataset de evaluación | `test_dataset_v2.py` (10 preguntas, Q10 corregida) |
| Reglas behavioral con cambios v3.x | Regla 3 (estricta), Regla 7 (anti-cierre), Regla 12 (correo condicional) |

---

## 3. Resultados — promedios globales

Comparación honesta sobre **promedios multi-corrida**:

| Métrica | Baseline v2 (1 run) | v3 (1 run) | **Pre-fix (4 runs)** | **Post-fix v3.4-v3.6 (3 runs)** | Δ pre→post | Rango post-fix |
|---|---|---|---|---|---|---|
| Faithfulness | 0.821 | 0.821 | 0.804 | **0.858** | **+0.054** ✓ | ±0.069 |
| Answer relevancy | 0.770 | 0.733 | 0.726 | **0.758** | **+0.032** ✓ | ±0.025 |
| Context precision | 0.740 | 0.902 | 0.916 | **0.921** | +0.005 | ±0.001 |
| Context recall | 0.900 | 0.927 | 0.883 | **0.859** | -0.024 | ±0.032 |
| Timeouts | 1 | 0 | 0 | **0** | — | — |

**Promedio simple agregado:** pre-fix 0.832 → **post-fix 0.849** (+0.017).

### Detalle por corrida post-fix

| Run | Faith | AR | CP | CR | Notas |
|---|---|---|---|---|---|
| v3.4 | **0.918** | 0.790 | 0.921 | 0.880 | Extremo alto del rango |
| v3.5 | 0.876 | 0.744 | 0.921 | 0.880 | — |
| v3.6 | 0.781 | 0.741 | 0.922 | 0.817 | Extremo bajo del rango |
| **Media** | **0.858** | **0.758** | **0.921** | **0.859** | Número reproducible |

Observación clave: **CP es la única métrica determinista** (rango ±0.001).
Las otras dependen del juez LLM no determinista y oscilan dentro de ±0.03
a ±0.07. Cualquier cambio menor a ese rango debe interpretarse como ruido.

---

## 4. Resultados por pregunta

| # | Pregunta (resumen) | Faith | AR | CP | CR |
|---|---|---|---|---|---|
| Q1 | Desmayo de un compañero (sábado noche) | **1.000** | **0.885** | 1.000 | 1.000 |
| Q2 | Caída en bicicleta, póliza | **1.000** | 0.733 | 0.722 | 1.000 |
| Q3 | Gripe + clínica privada + convalidación | **1.000** | 0.679 | 1.000 | 1.000 |
| Q4 | Portabilidad EPS 8 meses en La Paz | 0.875 | 0.878 | 0.967 | 1.000 |
| Q5 | Viernes + dolor de cabeza (fuera de horario) | 0.750 | 0.913 | 1.000 | 0.800 |
| Q6 | Estrés + opciones no-psicoterapia | **1.000** | 0.742 | 1.000 | 0.667 |
| Q7 | Ideación suicida en el campus | **1.000** | **0.926** | 1.000 | 1.000 |
| Q8 | Ataques de ansiedad en la madrugada | 0.750 | 0.772 | 0.667 | 1.000 |
| Q9 | Tiempo de respuesta del Área de Salud | **1.000** | 0.710 | 1.000 | 1.000 |
| Q10 | Planificación familiar y asesoría DSR | 0.800 | 0.659 | 0.854 | 0.333 ⚠ |

**7 de 10 preguntas tienen Faith en 1.000 o cercano.** Las únicas debajo
de 0.85 son Q5 (0.750) y Q8 (0.750).

---

## 5. Cambios decisivos en este checkpoint

### 5.1 Endurecimiento de Regla 3 — emergencias (v3.1)

**Problema diagnosticado en v3:** la Regla 3 disparaba para cualquier
mención de "siento mal", incluso preguntas informativas. Q5 ("viernes
dolor de cabeza, ¿hay servicio?") activaba emergencia y el bot afirmaba
"para dolor de cabeza llama al 320 524 11 08", una claim no presente
en chunks (Faith colapsaba a 0.333).

**Cambio aplicado:** Regla 3 reescrita con triggers estrictos. Ahora
solo activa con:
- Pérdida de conciencia, trauma físico, crisis psicológica activa.
- Tercera persona presente con malestar + pregunta de acción inmediata.
- Urgencia explícita ("qué hago AHORA").

**Excluida explícitamente:**
- Síntomas leves propios sin contexto urgente.
- Preguntas informativas sobre servicios o disponibilidad.
- Preguntas sobre trámites administrativos.

**Resultado:** Q5 Faith 0.333 → 0.750 (+0.417). Q1 y Q7 (urgencias
reales) mantienen activación correcta.

### 5.2 Regla 12 condicional + anti-fabricación de correo (v3.4)

**Problema diagnosticado en v3.1-v3.3:** Q4 (portabilidad EPS) caía
persistente en Faith. Investigación reveló que el bot fabricaba el
correo `salud_delapaz@uninorte.edu.co` (combinando el prefijo del
system prompt con un dominio de su pretraining sobre Barranquilla =
Universidad del Norte). Es un caso clásico de "blending" entre
hechos del prompt y conocimiento previo.

**Cambio aplicado en Regla 12 (HECHOS FIJOS):**
El correo `salud_delapaz@unal.edu.co` ahora se cita solo cuando la
pregunta sea directamente sobre servicios del Área de Salud
(convalidación, primera escucha, asesorías DSR, citas internas).
Prohibido en preguntas sobre EPS, pólizas, traslados, portabilidad u
otros trámites externos.

**Cambio aplicado en Regla 7 (estructura):**
- Lista expandida de cierres prohibidos: "si tienes alguna duda
  contacta...", "para más información escribe a...".
- Sección "PROHIBIDO ESPECÍFICAMENTE": para trámites externos, no
  añadir correo/teléfono/oficina del Área de Salud.
- Cláusula anti-blending: NUNCA combinar un dominio de correo de
  memoria con un prefijo del contexto. Si se cita un correo, debe
  estar literal en chunks recuperados.

**Resultado:**
- Q4 ya no incluye el correo (verificado en respuesta, regex de email
  devuelve cero matches).
- Q3 y Q10 mantienen el correo correcto (chunks de convalidación y
  DSR sí lo contienen).
- Faith global salta de ~0.80 (promedio v3.x) a 0.918.

---

## 6. Análisis de los movimientos

### 6.1 Las grandes ganancias

**Q1 (desmayo)**: Faith 0.800 → 1.000, AR 0.757 → 0.885. La Regla 3
estricta sigue activando (urgencia clara) y el bot responde con la
estructura correcta sin desbordar.

**Q2 (bicicleta)**: Faith 0.667 → 1.000. El fix anti-fabricación
también ayudó aquí — el bot ya no añade datos de contacto irrelevantes
al final de respuestas sobre póliza.

**Q3 (gripe convalidación)**: Faith 0.867 → 1.000. La Regla 12
condicional preservó la inclusión correcta del correo cuando aplica.

**Q5 (viernes dolor)**: Faith 0.333 → 0.750 (+0.417), CR 0.600 →
0.800. Diagnóstico de la Regla 3 confirmado en producción.

**Q7 (suicida)**: AR 0.527 → 0.926. La Regla 3 más permisiva en el
"Luego puedes añadir información complementaria" hizo que la respuesta
fuera más conversacional sin perder fidelidad (Faith se mantiene en
1.000).

### 6.2 Lo que se mantiene estable

**Q4 (portabilidad)**: Faith 0.875 (vuelve al nivel pre-v3.1; en v3.1-
v3.3 había caído a 0.667 por la fabricación del correo).
**Q6 (estrés)**: Faith 1.000 estable.
**Q9 (plazos)**: Faith 1.000, CP 1.000 estable.
**Q10 (planificación)**: Faith 0.800 estable.

### 6.3 Las regresiones leves

**Q8 (ansiedad madrugada)**: Faith 0.833 → 0.750 (-0.083), AR 0.880 →
0.772 (-0.108). Caen dentro del rango de ruido del juez (±0.10). Si
persisten en próximas corridas, investigar.

**Q10 CR = 0.333 (artefacto)**: el ground truth de Q10 se simplificó
deliberadamente en v3 para reflejar lo que el PDF realmente contiene.
Con solo ~3 claims en el ground truth, una claim "no cubierta" según
el juez tira el score 33 puntos. Es un problema metodológico de
sensibilidad de la métrica con ground truths cortos, no un fallo del
retriever (CP=0.854 indica que los chunks son relevantes).

---

## 7. Histórico de corridas (mismo código v3+)

| Corrida | Faith | AR | CP | CR | Notas |
|---|---|---|---|---|---|
| v3 (24 abr) | 0.821 | 0.733 | 0.902 | 0.927 | Post-Docling, baseline limpio |
| v3.1 (28 abr) | 0.802 | 0.726 | 0.928 | 0.919 | Regla 3 estricta. 9 filas (Q10 ausente). |
| v3.2 (28 abr) | 0.761 | 0.699 | 0.911 | 0.827 | Sin cambios en código. Ruido. |
| v3.3 (29 abr) | 0.831 | 0.744 | 0.921 | 0.860 | Sin cambios en código. Q10 vuelve. |
| **v3.4 (29 abr)** | **0.918** | **0.790** | **0.921** | **0.880** | **+ Regla 12 condicional + anti-fabricación correo** |

**Observación clave:** v3.1 a v3.3 muestran el rango de ruido del juez
LLM (±0.05 en Faith, ±0.10 en CR). v3.4 sale claramente del rango con
+0.087 en Faith vs el promedio v3.1+v3.3. **Es señal real, no ruido.**

---

## 8. Reflexión metodológica — la dirección estratégica

Este checkpoint valida en producción la hipótesis que el profesor
planteó y que estuvimos persiguiendo: **el bot tiene mejores métricas
cuanto menos depende del system prompt para datos concretos.**

Cada eliminación de "hecho hardcodeado" del prompt mejoró las métricas:
- Quitar la dependencia del teléfono AP en preguntas no-emergencia
  (v3.1): Q5 Faith +0.417.
- Quitar la fabricación de correo en preguntas externas (v3.4): Faith
  agregada +0.097.

La hipótesis se generaliza: para que el chatbot funcione con
**otros datasets** sin reescritura profunda, las reglas behavioral
del prompt deben ser agnósticas al dominio. Los datos específicos
(teléfonos, correos, oficinas, procesos) deben venir solo de los
chunks recuperados, no del prompt.

---

## 9. Plan para la próxima iteración

### 9.1 Subir AR de 0.79 a 0.85+ (próxima palanca)

Las preguntas con AR debajo de 0.75 que arrastran el promedio:
- **Q3 (0.679)**: respuesta correcta pero quizás demasiado verbosa.
- **Q10 (0.659)**: respuesta correcta pero el ground truth simplificado
  hace que la métrica sea sensible.
- **Q9 (0.710)**: respuesta seca, sin contexto adicional.

### 9.2 Validar la estabilidad del salto Faith=0.918

Hacer **2 corridas más sin cambios** para confirmar que v3.4 está en el
rango 0.88-0.93 de manera consistente, no que es un buen run aislado.

### 9.3 Q10 CR — decidir cómo manejarlo

La sensibilidad del juez con ground truths cortos genera CR=0.333 en
una pregunta donde Faith=0.800 y CP=0.854. Tres opciones:
- Aceptar como artefacto y reportar promedio sin Q10 en CR.
- Ampliar ligeramente el ground truth de Q10 (sin inventar) para que
  el juez tenga más texto base.
- Usar un juez de CR distinto.

### 9.4 Continuar limpiando el prompt

Reglas que quedan acopladas al dominio Salud y candidatas a hacer
condicionales o sacar:
- Regla 4 (convalidación de excusas) — dominio salud, intacta.
- Regla 5 (8 documentos) — dominio salud, intacta.
- Resto de Regla 12 (números de teléfono, oficina, Primera Escucha) —
  ya está bien acotado pero podría ser dataset-specific en el futuro.

### 9.5 Probar con otro dataset

Una vez v3.4 esté validado, lanzar la prueba que el profesor pidió:
ingestar otro PDF con `python ingest.py --pdf otro_doc.pdf` y validar
que el bot responde decentemente sin reescribir el prompt. Esta es la
prueba definitiva de la generalización.

---

## 10. Archivos de este checkpoint

- `INFORME.md` — este documento.
- `ragas_v3.4.csv` — CSV completo de la corrida con `question`,
  `retrieved_contexts`, `response`, `reference`, `faithfulness`,
  `answer_relevancy`, `context_precision`, `context_recall`.

Para reproducir la corrida exacta:

```bash
# en tu PC (ingest local con Docling, ya hecho una vez)
python ingest.py --ollama-url http://localhost:11434

# en la red de la U (RAGAS contra GPU universidad)
python run_all.py --skip-ingest
```

Asegurarse de que el slider de contexto en Ollama esté en 4k (default),
no en 256k — eso causó el crash de runner observado en v3.x corridas.

---

## 11. Estado del proyecto

**Resultados sostenidos sobre 3 corridas:**
- Faith **0.858** (pico individual 0.918, mínimo 0.781).
- AR **0.758** (estable).
- CP **0.921** (estable y determinista).
- CR **0.859** (con artefacto de Q10).
- Promedio agregado **0.849** — el más alto sostenido del proyecto.

**Lo que sigue siendo cierto:**
- La meta de 0.90 en Faith se alcanza **en algunas corridas** pero el
  número estable está cerca de 0.86. Para reportar 0.90 con confianza
  necesitamos reducir la varianza del juez (dataset más grande o juez
  determinista).
- CP cruzó establemente 0.92 — sólido.
- AR sigue a ~14 puntos del 0.90.

**Próximas palancas claras**, en orden de prioridad:
1. **Ampliar el dataset a 15-20 preguntas** para bajar la varianza
   inherente del juez LLM. Sin esto, cualquier mejora menor a ±0.05
   es indistinguible del ruido.
2. **Atacar AR** específicamente en preguntas con AR<0.75 (Q3, Q9, Q10).
3. **Probar con otro dataset** (lo que el profesor pidió) para validar
   que la reducción de dependencia del prompt generaliza.

El pipeline está sintonizado tanto como se puede con el dataset actual.
La siguiente iteración pasa por **mejorar la metodología de medición**
antes que por más cambios al pipeline.

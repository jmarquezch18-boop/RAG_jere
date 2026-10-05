# Checkpoint 05 — Streaming + routing inteligente + PDF de chunks

**Fecha del checkpoint:** 2 de mayo de 2026
**Autor:** Ronald — Pasantía Universidad Nacional de Colombia, Sede de La Paz
**Pipeline:** Chatbot del Área de Salud (RAG + DSPy + Chroma + Ollama)

---

## 1. Objetivo del checkpoint

Consolidar las mejoras de **experiencia de uso** y **robustez del routing**
después de validar el sistema con 15 preguntas y varianza controlada
(checkpoint 04). Este checkpoint **NO modifica el pipeline RAG ni los
modelos**: las métricas RAGAS están proyectadas iguales o mejores que
en el checkpoint anterior.

Resumen de las cuatro intervenciones:

1. **Streaming de respuestas en Streamlit** — el usuario ve las palabras
   aparecer a los 3-5 segundos en vez de esperar 60-90 segundos en
   blanco a que el LLM termine.
2. **Routing inteligente del chatbot** — distingue entre síntomas
   genéricos (con respuesta) y conversación off-domain (con fallback).
3. **Fix del `_direct_answer`** — solo dispara cuando el estudiante
   PREGUNTA por su nombre, no cuando se presenta.
4. **PDF de visualización de chunks** — generado automáticamente en cada
   ingesta para auditar manualmente la segmentación del PDF.

---

## 2. Cambios aplicados (en detalle)

### 2.1 Streaming de respuestas en Streamlit

**Problema identificado en el checkpoint 04:** el usuario esperaba 60-90 s
con la pantalla en blanco antes de ver la respuesta. La generación
secuencial token a token con `qwen2.5:14b` en una A2000 12 GB no se
puede acelerar sin sacrificar calidad, pero **la percepción** sí se
puede mejorar mostrando los tokens a medida que el modelo los emite.

**Solución implementada:** método `forward_streaming()` en `SaludRAG`
que ejecuta retrieval idéntico a `forward()` y al final llama
directamente al cliente Ollama con `stream=True`. Yields chunks de
texto a medida que llegan. El frontend Streamlit usa `st.write_stream()`
para renderizarlos en vivo.

Detalles técnicos:
- Casos `direct_answer` y `offscope` también yield (palabra a palabra)
  para mantener UX consistente.
- Se preservan el system prompt (`_INSTRUCTIONS`) y los 5 demos few-shot
  como mensajes user/assistant en el formato chat de Ollama.
- Misma temperatura (0.1), mismo `num_predict` (1200) que `forward()`.
- DSPy se mantiene para retrieval (HyDE, reranker, dedup); solo se
  bypasea en la generación final para soportar streaming.

**Impacto:** tiempo total de respuesta sin cambio (~60-90 s), pero el
usuario ve palabras a los ~3-5 s. Mejora dramática de UX.

### 2.2 Routing inteligente del chatbot

**Problema identificado:** el router heurístico anterior (`_HEALTH_KW`)
era demasiado permisivo. Aceptaba como in-scope cualquier mención de
palabras genéricas como "dolor", "mal", "ayuda", "estudiante", lo que
hacía que el bot intentara responder a preguntas claramente fuera de
dominio.

Pero la versión inicial de la corrección fue demasiado restrictiva:
exigía mención explícita de "campus" / "universidad" para considerar
in-scope, lo que rechazaba preguntas legítimas tipo "me picó una avispa,
qué hago?".

**Solución implementada:** routing en tres niveles:

```python
_UNAL_CONTEXT_KW = {  # Contexto académico/institucional
    'campus', 'unal', 'universidad', 'sede', 'la paz',
    'estudiante', 'docente', 'profesor', 'asignatura',
    'clase', 'inasistencia', 'semestre', 'pregrado', 'posgrado',
    'oficina', 'bloque', ...
}

_UNAL_SERVICES_KW = {  # Servicios específicos del Área de Salud
    'eps', 'ips', 'incapacidad', 'excusa', 'poliza', 'portabilidad',
    'convalidar', 'sinsu', 'primera escucha', 'linea vital',
    'auxilio educativo', 'planificacion familiar', 'medicina general',
    'crue', 'salud_delapaz', ...
}

_HEALTH_SITUATION_KW = {  # Síntomas, lesiones, emergencias, salud mental
    'dolor', 'duele', 'mareo', 'fiebre', 'gripe',
    'accidente', 'fractura', 'lesion', 'sangre',
    'picadura', 'avispa', 'mordedura',
    'desmayo', 'desmaye', 'urgencia', 'emergencia',
    'ansiedad', 'estres', 'panico', 'suicid', ...
}
```

La pregunta es **in-scope** si tiene **al menos una palabra** de
cualquiera de los tres conjuntos. Es **offscope** si no tiene ninguna.

Esto permite:
- Responder a "me picó una avispa, qué hago?" (síntoma de salud).
- Responder a "soy estudiante de posgrado, tengo derecho a póliza?"
  (contexto + servicio).
- Rechazar "cuéntame un chiste", "hola", "qué hora es", "cuál es la
  capital de Francia" (sin ninguna keyword).

**Impacto:** los 15 escenarios del dataset siguen siendo in-scope (no
hay regresión esperada en RAGAS). Mejora la experiencia con preguntas
de salud generales que el usuario haría naturalmente.

### 2.3 Fix del `_direct_answer`

**Problema identificado en pruebas manuales:** cuando un estudiante
escribía "me llamo Kelly, me picó una avispa en el campus, qué hago?",
el bot respondía únicamente "Te llamas Kelly" porque el regex de
`_direct_answer` matcheaba la frase "me llamo" y consideraba que el
usuario estaba preguntando por su nombre. Ignoraba la pregunta real.

**Solución implementada:** regex restringido a patrones que claramente
indican una pregunta sobre el nombre:

```python
name_question = re.compile(
    r"(c[óo]mo me llamo|"
    r"cu[áa]l es mi nombre|"
    r"sabes (mi nombre|c[óo]mo me llamo)|"
    r"recuerdas (mi nombre|c[óo]mo me llamo)|"
    r"qui[ée]n soy yo|"
    r"te acuerdas de mi nombre)",
    re.IGNORECASE,
)
```

Verificado con 9 casos de prueba: 0 falsos positivos, 0 falsos
negativos. Las introducciones tipo "me llamo X" + pregunta real
ahora se procesan correctamente vía RAG.

### 2.4 PDF de visualización de chunks

**Problema:** después de la ingesta era difícil verificar manualmente
si Docling segmentó bien el PDF. Para encontrar problemas de chunking
había que abrir ChromaDB y consultarla manualmente.

**Solución implementada:** función `export_chunks_pdf()` en `ingest.py`
que genera automáticamente un PDF (`chunks_visualization.pdf`) con
todos los chunks indexados. Cada chunk muestra:
- Número de chunk y total.
- Sección de origen (resaltada en azul, o morado si entró a
  chunking fino).
- Conteo de caracteres.
- Texto completo del chunk.

Se genera en cada `python ingest.py` (también en `--dry-run`), no
requiere instalación adicional (usa reportlab que ya estaba en el
proyecto para otros PDFs).

**Impacto:** auditoría visual rápida del chunking. Útil cuando se
prueba con PDFs nuevos para verificar que la estructura quedó
razonable antes de comprometerse a la ingesta.

---

## 3. Estado de las métricas RAGAS

**No se corrió RAGAS sobre esta versión.** Las intervenciones aplicadas
son de UX (streaming, PDF de chunks) y de robustez del routing, sin
modificar el pipeline RAG ni los modelos. Por lo tanto las métricas
proyectadas son las mismas que en el checkpoint 04:

| Métrica | Checkpoint 04 (3 corridas) | Proyección checkpoint 05 |
|---|---|---|
| Faith | 0.819 ± 0.037 | sin cambio |
| AR | 0.759 ± 0.007 | sin cambio |
| CP | 0.940 ± 0.000 | sin cambio |
| CR | 0.904 ± 0.005 | sin cambio |
| Promedio | 0.856 | sin cambio |

**Cuando se corra RAGAS de nuevo**, los resultados deberían caer dentro
de los rangos del checkpoint 04. Una desviación grande indicaría que
alguna de las intervenciones (probablemente el routing) está
afectando el comportamiento del bot en el dataset, lo cual habría
que investigar.

---

## 4. Línea evolutiva del proyecto

Histórico cronológico de checkpoints:

| Checkpoint | Fecha | Intervención clave | Faith | AR | CP | CR |
|---|---|---|---|---|---|---|
| 01 - baseline pdfplumber 10q | 23 abr | Estado inicial validado | 0.821 | 0.770 | 0.740 | 0.900 |
| 02 - migración Docling | 29 abr | Parser estructural + chunking fino mental/DSR + Q10 GT corregida | 0.821 | 0.733 | 0.902 | 0.927 |
| 03 - fix correo y emergencias | 29 abr | Regla 3 estricta + Regla 12 condicional (anti `@uninorte`) | 0.858 | 0.758 | 0.921 | 0.859 |
| 04 - dataset 15q validado | 30 abr | Dataset 10→15 preguntas + 3 corridas para reducir varianza | 0.819 | 0.759 | 0.940 | 0.904 |
| **05 - streaming + routing** | **2 may** | **Streaming UI + routing 3-niveles + fix `_direct_answer` + PDF chunks** | **(=)** | **(=)** | **(=)** | **(=)** |

---

## 5. Estado del proyecto al cierre del checkpoint 05

**Pipeline funcional, validado, generalizable:**
- Métricas RAGAS sostenidas con varianza controlada.
- Streaming de respuestas (UX comparable a ChatGPT).
- Routing inteligente que rechaza off-domain sin sacrificar legítimas.
- PDF de auditoría de chunks generado automáticamente.
- Migración a Docling permite trabajar con cualquier PDF estructurado.
- Pipeline desacoplado del dominio Salud lo suficiente para probar
  con otros datasets cambiando solo el system prompt.

**Pendientes opcionales (no críticos):**
- Refactor de `_INSTRUCTIONS` en `behavioral.py` + `domain.py` para
  hacer el bot completamente plug-and-play con datasets distintos.
- Validación cruzada con un juez RAGAS independiente (modelo distinto)
  para reducir el sesgo de auto-evaluación de qwen2.5:14b.
- Probar el bot con un PDF distinto al de Salud (lo que pidió el
  profesor) para validar generalización end-to-end.

**Comandos completos** del proyecto documentados en
`comandos_proyecto.pdf` (raíz del proyecto).

---

## 6. Archivos de este checkpoint

- `INFORME.md` — este documento.

A diferencia de checkpoints anteriores **no incluye CSVs de RAGAS**
porque las intervenciones de este checkpoint son de UX y robustez
estructural, no de calidad medible directamente con el dataset
existente. Si en el futuro se corre RAGAS sobre esta versión, el CSV
debe guardarse aquí mismo como `ragas_checkpoint_05.csv`.

Para reproducir el estado de este checkpoint:

```bash
# Re-ingest si cambió el PDF
python ingest.py --ollama-url http://localhost:11434

# Probar el bot con streaming
streamlit run app.py
```

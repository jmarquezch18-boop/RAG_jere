# Resumen consolidado del TDG

_Generado el 2026-09-28 a partir de varias sesiones de Claude Code que trabajaron en distintas partes del proyecto (arquitectura, RAG, entorno/paquetes, accesos). Este archivo se puede seguir actualizando a medida que lleguen más resúmenes o avances._

## Estado general

- Esta máquina (D:\TDG-juan) es el servidor GPU de la universidad, con una RTX A5000.
- El sistema RAG vive en `D:\TDG-juan\RAG`.
- Todo el trabajo del pipeline base está commiteado y pusheado a GitHub (rama `master`, tag `baseline-limpio-v1`).

## Bugs de entorno corregidos (no eran del código del usuario)

- `ragas` estaba roto por un import obsoleto de `langchain-community` — parcheado.
- Disco `C:` casi sin espacio — todo redirigido a `D:`.
- `torch` corría en CPU en vez de GPU — corregido, ahora usa la RTX A5000.
- Bug silencioso en `evaluate_ragas.py`: disfrazaba una excepción real como "sin contexto". Combinado con el disco lleno, causó que dos corridas completas de evaluación fallaran 100% durante ~15 horas antes de diagnosticarse. Ya corregido.
- El juez RAGAS se cambió de `qwen2.5:14b` a `qwen3:14b` a pedido del usuario.

## Objetivo 1 — línea base (resultados oficiales del Paso 6)

3x dataset v2 (15 preguntas) + 3x v5 (78 preguntas), sin errores:

| Dataset | faithfulness | answer_relevancy | context_precision | context_recall | latencia |
|---|---|---|---|---|---|
| v2 (15 preguntas, 3x) | 0.804 | 0.615 (bajo umbral) | 0.763 | 0.884 | 17.9s |
| v5 (78 preguntas, 3x) | 0.845 | 0.662 (bajo umbral) | 0.807 | 0.864 | 16.4s |

- Validación cruzada con un juez independiente (`llama3.1:8b`): discrepancias grandes — `answer_relevancy` cambia de veredicto según el juez (con el segundo juez queda arriba del umbral). Documentado como hallazgo/limitación real del TDG, no como algo resuelto.
- Instrumentación de latencia por paso del pipeline: el paso más caro es la hipótesis HyDE (~7s de ~16s totales), más que la generación final de la respuesta.

## Pendientes

- **Actividad 1.2 (ground truth)** — HECHO por sesión `tdg-juan-90`: se generó `RAG/docs/Validacion_Ground_Truth_Actividad_1.2.docx`, un documento Word con las 93 preguntas y ground truths (v2 + v5) en tabla, con columnas "¿Correcta?" y "Comentarios/corrección" para que Yency lo revise y firme/corrija. Falta: que el usuario se lo envíe a Yency (por Gmail) y ella lo confirme.
- **Actividad 1.3** (satisfacción en prueba piloto controlada): el plan firmado la exige y se venía omitiendo. El usuario decidió resolverlo hablando con Yency y de paso diseñar la prueba piloto.
  - **Continuará mañana** (pausado por el usuario el 2026-09-28): falta diseñar el protocolo del piloto antes de hablar con Yency — quién y cuántos estudiantes lo prueban, qué tareas/preguntas fijas le harán al chatbot, y un instrumento corto de satisfacción (tipo CSAT/UMUX-lite de ~5 ítems) que respondan justo después. La sesión ofreció redactar ese protocolo + encuesta como documento (igual que se hizo para 1.2) pero el usuario prefirió retomarlo después.
- **Objetivo 2** (arquitectura Agentic RAG multi-agente): NO se ha empezado. Según el cronograma del plan debería estar arrancando ya (checkpoint Objetivo 2: 2026-11-07).
- Quedó ofrecida (sin confirmar) una agenda/briefing corto para la reunión con Yency.
- Se resolvió: "Yency" es la tutora del Área de Salud del TDG (dato recuperado de este mismo archivo tras que el usuario preguntara "¿quién es Yency?"). El "objetivo de la semana" pendiente de mostrarle a Yency resultó ser justo la validación de ground truth (Actividad 1.2, ya resuelta arriba). El chat previo llamado "github access chat" sigue sin poder recuperarse (no existe en las sesiones locales activas).

## Notas de otras sesiones (aún sin respuesta al momento de este resumen)

Se pidió resumen a estas sesiones adicionales y todavía no respondieron; si llegan, actualizar este archivo:
- "TDG architecture analysis and reproducibility"
- "RAG retry"
- "Environment and packages analysis"
- "RAG powershell administrator permissions"
- "Pending items"

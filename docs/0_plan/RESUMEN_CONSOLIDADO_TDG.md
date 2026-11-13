# Resumen consolidado del TDG

_Actualizado: 2026-11-13. Reemplaza la versión del 2026-09-28 (quedó obsoleta — no reflejaba
Objetivo 2 ni Frente B, que en ese momento no habían empezado). Este documento da la foto
completa del estado actual; el detalle día a día vive en los documentos que enlaza._

## Qué es esto

Trabajo de grado (pasantía, UNAL Sede La Paz, 2026-2S): chatbot RAG del Área de Salud de
Bienestar Universitario. Dos frentes — **A** comparar una línea base RAG clásica contra un
Agentic RAG multi-agente (Objetivos 1 y 2); **B** llevar ese sistema a un canal de mensajería
real (Objetivo 3). Repo público (`github.com/jmarquezch18-boop/RAG_jere`) — nada de datos
reales de estudiantes ni credenciales en el código versionado (ver `CLAUDE.md`).

## Frente A — Arquitecturas RAG (Objetivos 1 y 2): implementado y medido

Tres sistemas sobre el mismo KB (contenido oficial del Área de Salud, validado por Yency):

| Sistema | Qué es |
|---|---|
| **Línea base** | RAG clásico heredado (Herrera Acuña), limpiado — referencia fija, nunca se le cambia el comportamiento |
| **Agentic anterior** | Enrutador + HyDE adaptativo + CRAG, versión original (2026-10-06) |
| **Agentic robusto** | Lo mismo + enrutador semántico, demos con contexto real, heurística de fundamentación — la versión endurecida tras encontrar fugas de datos reales |

Las tres se midieron formalmente con RAGAS (faithfulness, answer relevancy, context
precision/recall) sobre 93+15 preguntas, varias repeticiones cada una, y también con modelos
nuevos (`qwen3.5:4b` + `Qwen3-Reranker-0.6B`) como variante aparte sin fusionar. Historial
completo de los 30 experimentos (buenos y malos, con cifras) en
[`2.4_historial_experimentos.md`](../A_arquitecturas_rag/2.4_historial_experimentos.md);
análisis e interpretación en
[`2.3_comparacion_resultados.md`](../A_arquitecturas_rag/2.3_comparacion_resultados.md).

**Hallazgo central:** no hay un ganador único. "Anterior" es ~2x más rápido con calidad
similar o mejor, pero alucina datos reales (teléfonos de ejemplos few-shot) con más
frecuencia que "robusto", que es más lento pero más seguro. Se presenta como un trade-off
consciente, no se elige un ganador para el informe final.

**2026-11-11/12 — ronda de pruebas adversariales (preguntas reales de estudiante, no el
dataset fijo) contra "Agentic anterior":** encontró y corrigió varios huecos reales que el
dataset de evaluación nunca habría mostrado — "anterior" nunca había conectado el enrutador
semántico (seguía con el heurístico de palabras clave original), lo que hacía que crisis
emocionales y síntomas coloquiales rebotaran en seco (`offscope`); el generador hacía una
especie de triage médico no autorizado; el horario de un consultorio citado del KB resultó
inconsistente en el propio documento fuente. Todo corregido y validado (E26-E30 en el
historial). **Importante:** esto cambia el comportamiento real de "anterior" frente a la
Corrida 6 — falta una corrida formal nueva si se va a citar en el informe después de este fix.

> **Estado de git al momento de este resumen:** E26-E30 están commiteados y probados en
> vivo, pero en **dos pull requests todavía abiertos, sin fusionar a `master`**: [#30
> (documentación)](https://github.com/jmarquezch18-boop/RAG_jere/pull/30) y [#31 (código:
> router, instructions.py, KB)](https://github.com/jmarquezch18-boop/RAG_jere/pull/31). El
> código ya está sincronizado también en la rama `agentic-v1-anterior-modelos-nuevos`
> (commits `62303d4`…`ea8e611`). Se dejaron abiertos a propósito (decisión del estudiante,
> 2026-11-13) — fusionarlos es el primer paso antes de dar por "cerrada" esta ronda.

**Pendiente real (no bloqueante):** confirmación puntual de Yency sobre un ítem de 1.2; el
piloto de satisfacción (1.3, protocolo ya redactado, falta reclutamiento); decidir con el
director cómo presentar el trade-off de 3 puntas; decidir si los modelos nuevos se fusionan
a pesar de la caída de `context_precision`. Lista completa en [`PENDIENTES.md`](../../PENDIENTES.md).

## Frente B — Mensajería (Objetivo 3): prototipo end-to-end funcionando

**Decisión de canal (2026-10-11):** Google Chat en vez de WhatsApp/Telegram — más viable en
un entorno con Google Workspace institucional. El plan firmado deja margen para esto
("viabilidad de otros canales se evaluará durante la ejecución").

**Arquitectura** (`src/channels/google_chat/server.py`): Google Chat manda un evento HTTP;
el servidor crea un mensaje placeholder ("Escribiendo...") con la cuenta de servicio del bot
(por *impersonation* — las credenciales ADC del estudiante piden prestado el permiso de la
cuenta de servicio, porque la organización bloquea descargar una clave JSON permanente), y
edita ese mismo mensaje con la respuesta real una vez el Agentic RAG termina de procesar.
Memoria de conversación en proceso con expiración por inactividad (30 min). Conecta "Agentic
anterior + modelos nuevos".

**Probado en vivo el 2026-11-11/12** con un espacio de Chat real: saludos, síntomas,
preguntas ambiguas/contradictorias, y todos los fixes de Frente A de esa ronda. Dos
funciones agregadas para la fase de prueba:
- Escribir `reportar` justo después de una respuesta rara guarda esa pregunta+respuesta en
  `logs/chat_feedback.md` (fuera del repo — puede tener datos reales de salud de prueba).
- Log completo (`logs/chat_full_log.jsonl`) de TODO intercambio real, para una prueba piloto
  informal que el estudiante va a correr — distinto del piloto formal 1.3, que exige
  anonimato por código de participante y no admite datos reales de salud.

Todo esto (incluidos los dos arreglos de arriba, el mensaje único editado en vez de
duplicado, y que el bot reconozca el nombre real del remitente) está en el mismo PR #31
abierto sin fusionar (ver recuadro de la sección Frente A).

**Limitaciones conocidas de este prototipo (no son bugs, son el "no es despliegue
institucional" explícito del diseño):**
- Las credenciales ADC personales vencen cada cierto tiempo (política de reautenticación de
  Google Workspace) — hay que volver a correr `gcloud auth application-default login`
  periódicamente. Arreglo de fondo (clave de servicio permanente) necesita que alguien con
  rol de Administrador de políticas de organización en Google levante
  `iam.disableServiceAccountKeyCreation` para esa cuenta de servicio puntual — pedido
  pendiente a TI.
- Solo el dueño de la app puede usarla tal como está — para que "todos los estudiantes"
  puedan acceder sin invitación manual uno por uno, la propia consola de Google exige
  publicar la app en Google Workspace Marketplace (proceso aparte, no un simple ajuste de
  visibilidad). Para un piloto acotado, alcanza con agregar a los participantes directo al
  espacio de Chat.
- Servidor y túnel corren manualmente en esta sesión — se caen si pasa mucho tiempo sin
  actividad y hay que reiniciarlos a mano. Para producción real, falta la hoja de ruta de
  [`docs/B_mensajeria/hoja_de_ruta.md`](../B_mensajeria/hoja_de_ruta.md).

**Pendiente:** requisitos/normativa (3.1) con borrador redactado, falta verificar contra
WhatsApp/Telegram y confirmar con Yency/Dirección de Bienestar qué datos se pueden tratar;
decidir si Google Chat reemplaza del todo a WhatsApp/Telegram en el informe o se documentan
los tres como opciones evaluadas.

## Transversal

- Pruebas unitarias agregadas (`tests/`, 27 pruebas, sin necesitar Ollama/ChromaDB).
- Informe final (`docs/informe_final/`) en curso durante todo el periodo, cierre: 2026-12-12.
- Informes de seguimiento 1 y 2 (plan: 2026-10-02 y 2026-11-07) pendientes de entrega —
  acción humana, no de este repo.

## Dónde mirar según lo que necesites

| Necesitas... | Mira... |
|---|---|
| Qué falta hacer, en orden | [`PENDIENTES.md`](../../PENDIENTES.md) |
| Por qué se tomó cada decisión técnica de Frente A, en orden cronológico | [`2.4_historial_experimentos.md`](../A_arquitecturas_rag/2.4_historial_experimentos.md) |
| Cifras y análisis de la comparación de arquitecturas | [`2.3_comparacion_resultados.md`](../A_arquitecturas_rag/2.3_comparacion_resultados.md) |
| Cómo levantar el prototipo de Google Chat | [`src/channels/google_chat/README.md`](../../src/channels/google_chat/README.md) |
| Normativa y requisitos de mensajería | [`docs/B_mensajeria/`](../B_mensajeria/) |
| El plan original firmado | [`plan_trabajo_grado.md`](plan_trabajo_grado.md) |

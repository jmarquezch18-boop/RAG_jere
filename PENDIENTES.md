# Pendientes del TDG

_Actualizado: 2026-11-10 (semana 10-11 de 16 del cronograma). Fuente de las actividades:
`docs/0_plan/plan_trabajo_grado.md`. Estado detallado: `docs/0_plan/RESUMEN_CONSOLIDADO_TDG.md`.
Análisis e interpretación de resultados: `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md`.
Historial cronológico completo de todo lo probado, bueno y malo, desde el día 1:
`docs/A_arquitecturas_rag/2.4_historial_experimentos.md`.
Al terminar algo, tachar aquí (`~~así~~`) o moverlo a "Hecho" y subirlo a git._

## 0. Verificación de la reorganización — HECHO (2026-10-06/07)

La rama de reorganización se verificó, corrigió y ya está unida a `master`. El pipeline
completo corre sin errores (baseline y agentic, ver abajo).

## A. Frente A — Arquitecturas RAG (Objetivos 1 y 2)

**Objetivo 1 (semanas 1–6):**
- [x] Métricas de referencia de la línea base (fidelidad, relevancia, precisión/recall de
  contexto, latencia total y por paso) — corridas 3x sobre v2 y v5, sin errores, con
  validación cruzada de un segundo juez independiente. Ver `docs/bitacoras/LIMPIEZA_DE_JUAN.md` §9.
- [x] **1.2 — Validación de Yency respondida y aplicada (2026-10-18/19).** Ver
  `docs/A_arquitecturas_rag/Validacion_Yency_2026-10-15.md` y
  `BRIEFING_actualizacion_contenido_y_modelos.md` para el detalle de qué cambió: ubicación
  (Fase 2, Bloque 3, piso 3), Línea Vital aclarada como servicio del territorio (no de la
  Sede), Primera Escucha = Área de Acompañamiento Integral, Área Protegida solo dentro del
  campus, Positivamente a tu Lado, póliza #533 Opción 4 (salud mental) además de Opción 5
  (accidentes). Aplicado a `data/pdfs/reference/Salud1_fuente.md` (reemplaza al PDF) y a
  `evaluation/datasets/test_dataset_v2.py`/`v5.py`. **Re-ingestado y verificado (2026-10-19)**
  — `src/config.py::PDF_PATH` ya apunta al `.md` nuevo, colección Chroma reconstruida (54
  chunks), confirmado que las correcciones quedaron en el texto recuperable. Falta solo que
  Yency confirme la consolidación Excusa+Incapacidad (no la marcó en su revisión).
  **Re-corrido completo (2026-10-19/20) — Corrida 4, ver `2.3_comparacion_resultados.md`.**
  18 corridas (3 sistemas × 2 datasets × 3 c/u): línea base, Agentic robusto, y **Agentic
  anterior** (la variante original A1-rápida, sin la robustez de esta semana, corrida de
  nuevo sobre el KB ya corregido — rama `agentic-v1-anterior-kb-nuevo`). Dos hallazgos
  grandes: (1) el Agentic anterior reproduce "casi 2x más rápido, misma calidad o mejor" —
  la ventaja de velocidad no era un artefacto del KB viejo; (2) se revisó retroactivamente
  si los tres alucinan datos no fundamentados (el chequeo que solo tiene el Agentic
  robusto) — **confirmado que línea base (1/219) y Agentic anterior (2/219) sí lo hacen en
  uso real, el Agentic robusto no (0/252).** No hay un ganador único: es un trade-off real
  entre velocidad+riesgo conocido vs. más lento+sin casos confirmados. Pendiente real:
  decidir con el director cómo presentar este trade-off de tres puntas en el informe final.
- [x] **Validación cruzada del juez para la Corrida 4 (2026-10-21).** La Corrida 4 usó un
  solo juez (`qwen3:14b`); se re-calificó una muestra (6 de las 18 corridas, sin re-correr
  el RAG) con `llama3.1:8b` como segundo juez. Resultado: **sesgo sistemático y consistente
  por métrica**, no ruido — Context Recall estable (±0.02-0.08, confirma el patrón ya visto
  en el Objetivo 1), Answer Relevancy la menos confiable (el segundo juez siempre la
  calificó +0.13 a +0.21 más alto, en las 6 muestras sin excepción), Faithfulness más
  estricto con el segundo juez en 5/6. Ver `2.3_comparacion_resultados.md` §"Validación
  cruzada del juez" para el detalle y la recomendación de cómo citar cada métrica en el
  informe final.
- [ ] **Fix de raíz para la fundamentación (2026-10-22), probado en caliente, falta
  validar con una corrida formal.** Se encontró la causa más probable de por qué el
  generador "copiaba" datos de los ejemplos de muestra: los 5 ejemplos usan
  `context=_INSTRUCTIONS` (el mismo texto de instrucciones fijo en los 5) en vez de un
  fragmento real del documento — el modelo nunca tuvo, en sus propios ejemplos, la señal
  de "sacá el dato DE este contexto real". Se creó `src/rag/agentic/demos.py` con los
  mismos 5 ejemplos pero con el contexto real de cada uno (texto copiado del KB ya
  ingestado) — solo para el Agentic RAG, no se toca la línea base. **A diferencia de los
  chequeos de seguridad de antes, este fix no agrega ninguna llamada ni verificación en
  cada pregunta — no cuesta tiempo extra.** Probado a mano con 9 preguntas reales
  (incluida la que antes fallaba 2 de 3 veces): 9/9 sin necesitar bloquear nada, y con
  puntajes de confianza más altos y consistentes que antes (0.98-0.99 vs. variaciones
  grandes). **Pendiente real: correr la comparación formal (como la Corrida 4) para medir
  si de verdad baja la tasa de bloqueo/latencia a nivel agregado** — las pruebas de hoy
  son una señal fuerte pero no un reemplazo de la corrida completa.
  **2026-10-22, extendido también a "agentic anterior":** mismo fix aplicado en la rama
  `agentic-v1-anterior-kb-nuevo` (la variante SIN router semántico, SIN el retry extendido
  de HyDE, SIN chequeo de fundamentación general) — 7/7 preguntas reales sin
  `numeros_sin_fundamento`, incluida la antes-flaky repetida 3 veces de forma consistente.
  Señal de que el fix de raíz por sí solo (sin ninguno de los chequeos caros del robusto)
  ya resuelve la fuga de datos de los ejemplos. Sigue pendiente la corrida formal para
  medir el impacto agregado en ambas variantes.
  **2026-10-23 — quitado el chequeo de fundamentación general del Agentic robusto.** Se
  calibró la distribución real de decisiones CRAG sobre las 108 preguntas (v2+v5) ya con
  el fix de demos puesto: la zona "ambiguo" se dispara en ~25% de las preguntas (21/84), y
  el chequeo de fundamentación general (LLM chico, ver `agents.py::FundamentacionSignature`)
  solo bloqueó 2 de esas 21 — ninguna era fuga de teléfono (el único tipo de caso confirmado
  en producción). Pagaba una llamada LLM extra en 1 de cada 4 preguntas para atrapar, casi
  siempre, nada. Se quitó la llamada (`src/rag/agentic/orchestrator.py`, `grounding_s` queda
  siempre en 0.0); se deja la heurística barata de teléfonos (`_numeros_sin_fundamento`, sin
  LLM) como red de seguridad. Validado: la pregunta real de la Corrida 4 que alucinaba el
  teléfono de Área Protegida volvió a caer en "ambiguo" en la prueba de hoy y la heurística
  barata la bloqueó sola, sin la llamada LLM quitada. CSV de la calibración guardado en
  `results/2_agentic/calibracion_crag_scores_20261023_*.csv`. **No afecta a "agentic
  anterior"** — esa variante nunca tuvo este chequeo (su `grounding_s` siempre fue 0.0 por
  diseño, "variante A3, no implementada"). Pendiente real: la misma corrida formal de
  arriba, ahora también mide el efecto de esto.
  **2026-10-26 — Corrida 5 (muestra: 1 corrida por sistema y dataset, no las 3 completas).**
  Primera medición real de los dos cambios juntos (fix de demos + retiro del chequeo
  general), en las dos variantes del Agentic:

  | | v2 (n=15) F/AR/CP/CR, latencia | v5 F/AR/CP/CR, latencia | Datos no fundamentados |
  |---|---|---|---|
  | Agentic robusto | 0.830/0.560/0.830/0.933, 25.5s | 0.919/0.637/0.822/0.959 (n=69), 18.0s | 0/84 |
  | Agentic anterior | 0.819/0.622/0.815/0.933, 11.0s | 0.948/0.661/0.834/0.927 (n=58 de 70), 7.6s | 0/73 |

  **Lo más importante: 0/157 respuestas con dato no fundamentado en total** (ambas
  variantes, ambos datasets) — el fix de raíz sostiene la ausencia de fuga de datos incluso
  sin el chequeo general que se quitó, confirmando la decisión del 2026-10-23.
  **Dato honesto, no lo que se esperaba:** la latencia de "robusto" en esta muestra
  (25.5s/18.0s) es prácticamente igual a la Corrida 4 (24.9s/18.3s) — el ahorro esperado por
  quitar una llamada LLM en ~25% de las preguntas no se nota claro con una sola corrida
  (ruido normal entre corridas, ver Objetivo 1). Hace falta la corrida formal de 3
  repeticiones para saber si el ahorro es real o se pierde en la varianza.
  **Hallazgo nuevo en "agentic anterior":** en v5 el filtro dinámico descartó 12/70
  preguntas (vs. solo 1/70 en robusto) — sin el `cos_threshold` más bajo de HyDE ni el
  router semántico, más preguntas quedan sin contexto recuperable antes de generar. Esto
  hace que la comparación de "anterior" en v5 sea sobre una muestra más chica y
  potencialmente más fácil (72% de las preguntas en vez de 99%) — hay que mencionarlo si se
  cita la latencia/calidad de "anterior" en el informe final, no es enteramente
  comparable 1 a 1 con robusto en este dataset.
  **2026-11-05/06 — Corrida 6 (formal, 3 reps): cierra el pendiente de arriba para
  "agentic anterior".** Resultados estables, reemplaza a la Corrida 5 como referencia
  citable. **Gap que queda abierto:** "robusto" nunca tuvo una corrida formal de 3 reps
  *sin* el chequeo general (la Corrida 4 todavía lo tenía; se quitó después, el
  2026-10-23) — la única corrida formal de "robusto sin chequeo general" que existe hoy
  es con los modelos nuevos (ver abajo), confundida con ese otro cambio. No urgente, pero
  si se va a citar "robusto" en el informe final con los modelos viejos, falta esa
  corrida. Detalle completo (E01-E20) en
  `docs/A_arquitecturas_rag/2.4_historial_experimentos.md`.
  **2026-11-09/10 — Experimento de modelos nuevos (qwen3.5:4b + Qwen3-Reranker-0.6B),
  muestra + corrida formal, ambas variantes.** Se probó primero `SparkLLM/Spark-X2.6-4B`
  (ya validado en una rama de octubre), pero se descartó por depender de un proveedor
  nuevo sin necesidad real — se usó `qwen3.5:4b` en su lugar (ya conocido en el proyecto
  desde esa misma rama de octubre). Sin fallas en las 16 corridas. **Las 4 comparaciones
  (anterior/robusto × v2/v5) bajan en latencia** (−4% a −23%) — no es solo "anterior", la
  mejora de velocidad aparece en ambas variantes. `context_precision` baja de forma
  consistente en las 4 (−0.011 a −0.067); el resto de métricas se mueve dentro del ruido
  normal entre corridas (ver E01/E04). No hay una variante donde los modelos nuevos sean
  estrictamente mejores o peores en todo. Ramas: `agentic-v1-anterior-modelos-nuevos`,
  `agentic-v2-robusto-modelos-nuevos`. Detalle completo y tabla con las 4 comparaciones
  exactas (E21-E23) en `docs/A_arquitecturas_rag/2.4_historial_experimentos.md`.
  **Pendiente real: decidir con el director si la ganancia de latencia justifica la
  caída de `context_precision` lo suficiente para fusionar a
  `master`/`agentic-v1-anterior-kb-nuevo`, o se deja documentado como alternativa
  evaluada sin adoptar.**
- [ ] **1.3 — Piloto de satisfacción. PROTOCOLO + ENCUESTA YA REDACTADOS (2026-10-19):**
  `docs/A_arquitecturas_rag/1.3_protocolo_piloto_satisfaccion.md` (diseño intra-sujeto ciego y
  contrabalanceado, encuesta UMUX-Lite+CSAT+confianza, 6 tareas fijas, ética/Ley 1581, análisis).
  Es un solo piloto que compara ambas arquitecturas (no uno por arquitectura). **Falta para
  correrlo:**
  - [ ] **Coordinar con Yency el reclutamiento** de 10–12 estudiantes y la(s) fecha(s) — es el
    mayor riesgo de calendario (lead time humano). **Avisarle cuanto antes.**
  - [ ] **Montar el arnés técnico A/B**: interfaz Streamlit que sirva baseline y agentic como
    "Sistema A/B" ciego, con registro de respuestas por participante. (tarea de código corta;
    Claude puede ayudar a montarlo)
  - [ ] Redactar el **consentimiento informado** (documento aparte, fuera del repo público).
  - [ ] Confirmar las decisiones abiertas del §10 del protocolo (N, fechas, presentación A/B).
- [ ] Informe de seguimiento 1 (fecha plan: 2026-10-02) — **la fecha ya pasó.** Hay un
  `docs/informe_final/Informe_Avance_2026-10-06.docx` listo para entregar; falta que el
  usuario lo entregue/comunique formalmente al director (acción humana, no de este repo).

**Objetivo 2 (semanas 5–11):**
- [x] **2.1** Diseño: `docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md` (arquitectura,
  variantes A0–A3, revisión de literatura, contrato de interfaz, riesgos).
- [x] **2.1** Confirmado en código: `HyDERetriever` no tenía forma de omitir la hipótesis, así
  que se implementó una ruta alterna de recuperación directa para preguntas simples — ver
  `src/rag/agentic/orchestrator.py::_retrieve_direct`.
- [x] **2.2** Implementado `src/rag/agentic/` (variante **A1-rápida**: recuperación adaptativa +
  evaluador estilo CRAG con el score del reranker, sin llamada LLM extra salvo en el caso
  ambiguo). Probado manualmente y con el arnés de evaluación real (`--arch agentic`).
- [x] **2.3** Comparación corrida y documentada en
  `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md` (y resumida en
  `results/2_agentic/README.md`): en v5 (dataset grande), calidad dentro de ruido normal
  frente a la línea base, latencia ~50% más rápida. En v2 hubo una regresión real
  identificada y explicada (preguntas "simples" que pierden HyDE).
- [x] Juez RAGAS: se usó `qwen3:14b` para ambas arquitecturas (mismo juez, comparación justa).
- [x] **Regresión de "ayuda fuera de horario laboral" corregida (2026-10-12):** cuando la
  recuperación sin HyDE no deja el score claramente alto, ahora se reintenta con HyDE
  *antes* de llamar al Verificador (antes solo pasaba si el score quedaba muy bajo). Ver
  `src/rag/agentic/orchestrator.py` (comentario "CORREGIDO 2026-10-13").
- [ ] Sigue pendiente, sin bloqueo: decidir si vale la pena implementar la variante "A1"
  llana (verificador siempre activo, sin atajo CRAG) como contraste adicional.
- [x] **Robustez del Agentic RAG, sesión 2026-10-12** (encontrado probando el prototipo de
  Google Chat con mensajes reales, no solo las 93+15 preguntas fijas):
  - Timeout de 120 s por llamada a Ollama (`src/config.py::LLM_TIMEOUT_S`) — antes una
    llamada colgada se quedaba esperando indefinidamente.
  - **Enrutador semántico** para el Agentic RAG (`src/rag/agentic/router.py`): reemplaza el
    enrutador de palabras clave de la línea base (que no se tocó, sigue siendo la
    referencia) por comparación de embeddings contra ejemplos por categoría. Arregla tanto
    casos reales del chat ("vomitando", "viendo borroso" no se reconocían) como **9 de las
    93+15 preguntas de evaluación** que el enrutador de palabras clave clasificaba mal como
    `offscope` (ej. "¿Dónde puedo enviar mi certificado de defunción?") — afecta a ambas
    arquitecturas por igual así que no sesga la comparación, pero sí hace que ambas luzcan
    peor de lo real en las métricas históricas. Limitación conocida: "me siento bien" queda
    mal clasificado (como `simple`, no `offscope`) — bajo riesgo, no se persiguió más para
    no caer en parchar caso por caso.
  - **Chequeo de fundamentación** — variante A3 del diseño original, antes sin implementar.
    Dos capas: una heurística barata (regex de números de teléfono, siempre activa) y un
    chequeo general con LLM chico (`FundamentacionSignature` en `agents.py`, gateado a la
    zona "ambiguo" del CRAG). Confirmado en uso real: el generador citó dos veces un número
    de teléfono real tomado de un ejemplo de muestra fijo (few-shot demo), no del contexto
    recuperado — ahora se bloquea y se deriva al correo en vez de arriesgar un dato mal
    fundamentado.
  - Bug real encontrado y corregido en el **dataset de evaluación** (no en el pipeline):
    `evaluation/datasets/test_dataset_v5.py` Q61 (picadura de avispa) tenía el
    `ground_truth` de "crisis de salud mental" por error de copiado — corregido contra el
    chunk real del KB.
  - Fix adicional de HyDE (2026-10-13): la hipótesis a veces alucinaba diagnósticos médicos
    en vez de imitar el estilo del documento (encontrado con "me duele la espalda"), y un
    umbral de similitud demasiado estricto la descartaba de vuelta a la pregunta cruda. Ver
    `src/rag/agentic/hyde.py` (no toca la línea base).
- [x] **Recalibración de umbrales CRAG + corrida oficial completa (2026-10-13/14).** Tras
  todo lo de arriba, se recalibró (`tools/calibrar_umbrales_crag.py` — los umbrales
  HIGH=0.90/LOW=0.30 siguen sirviendo, no hacía falta cambiarlos) y se corrió la
  comparación oficial completa (v2+v5, 3 corridas c/u). **Resultado importante, ver
  `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md` §"Corrida 3" para el detalle
  completo:** la calidad real mejoró (recall y precisión por encima de la línea base en
  ambos datasets cuando el sistema sí responde), pero **la latencia ya no es la ventaja**
  — v5 pasó de ~2x más rápido a prácticamente igual que la línea base (18.2s vs 16.4s), y
  v2 quedó más lento (24.9s vs 17.9s). Es el costo directo de las nuevas verificaciones de
  seguridad disparándose con más frecuencia. **Pendiente de verdad: decidir con el director
  si esta narrativa (más confiable, ya no más rápido) reemplaza la anterior ("misma
  calidad, el doble de rápido") en el informe final.**
- [ ] Guardar la comparación también en `results/2_comparacion/` (`config.RESULTS_COMPARISON_DIR`)
  — hoy solo vive como markdown en `docs/`, la carpeta de resultados sigue vacía.
- [ ] Compartir el diseño y los resultados con el director (las "decisiones abiertas" del
  diseño original ya se resolvieron en la práctica al implementar, pero vale confirmarlas
  formalmente con él).
- [ ] Informe de seguimiento 2: 2026-11-07 (quedan ~4 semanas).

## B. Frente B — Mensajería (Objetivo 3, semanas 11–15 ≈ 2026-11-02 → 12-04)

**Decisión de canal — cambiada el 2026-10-11:** se eligió **Google Chat** en
vez de WhatsApp/Telegram (más viable para un entorno universitario con
Google Workspace; el plan firmado deja margen para "otros canales", ver
nota de alcance en `src/channels/google_chat/README.md`). Vale la pena
mencionarlo al director aunque no requiere aprobación del Comité (es un
prototipo, no cambia título/objetivos/alcance).

- [x] **3.2 — probado de punta a punta con un espacio de Chat real (2026-10-12).**
  Prototipo en `src/channels/google_chat/`, conecta el Agentic RAG (A1-rápida). Patrón
  asíncrono (acuse "Escribiendo..." con una pequeña pausa a propósito + respuesta real
  publicada después, nunca antes del acuse — ver `_MIN_DELAY_ANTES_DE_PUBLICAR_S`).
  Autenticación por *impersonation* (no clave JSON — la organización de Google bloquea
  crear claves de cuenta de servicio): las credenciales ADC del usuario piden prestado,
  por un rato corto, el permiso de la cuenta de servicio del Chat app.
- [x] **Hallazgo importante:** con la cuenta personal, la *impersonation* nunca funcionó —
  Google bloquea que una cuenta externa al dominio de la organización impersone una cuenta
  de servicio dentro de ella. Repitiendo todo el proceso con la cuenta de la universidad
  (mismo dominio) funcionó a la primera. Proyecto actual: `chatbot-salud-prototipo-unal`.
- [x] Logging de las decisiones internas (CRAG, HyDE, fundamentación) en los logs del
  servidor para cada mensaje real — antes solo se veía en evaluación offline.
- [ ] Con cuenta personal, Google Chat solo deja usar la app al dueño (no se puede
  compartir con otros usuarios) — es una restricción de Google para apps de Chat creadas
  con cuentas no-Workspace, no algo que se pueda configurar distinto. Con la cuenta de la
  universidad sí se puede compartir (campo de visibilidad en Configuration).
- [ ] Decidir si esto reemplaza WhatsApp/Telegram del todo o si se
  documentan los tres como opciones evaluadas (más fiel al plan original).

**Para 3.1 (requisitos y normativa → `docs/B_mensajeria/requisitos_y_normativa.md`):**
**BORRADOR YA REDACTADO (2026-10-19):** requisitos por canal (WhatsApp/Telegram/Google Chat),
normativa (Ley 1581, dato de salud = sensible, transferencia internacional, habeas data) y
recomendación que justifica el pivote a Google Chat. Falta verificar/cerrar los ítems de abajo.
- [ ] Requisitos de la API de WhatsApp: cuenta/app de Meta for Developers, número de pruebas, verificación, plantillas, ventana de 24 h, límites. (Verificar contra la documentación oficial vigente.)
- [ ] Normativa: Ley 1581 de 2012 y política de tratamiento de datos de la UNAL; datos de salud como dato sensible; consentimiento; qué se guarda y qué no; tratamiento por terceros (Meta). Consultar con Yency / Dirección de Bienestar.
- [ ] Quién sería el titular del número y quién autoriza el canal institucionalmente.

**Para 3.2 (prototipo → `src/channels/`):**
- [ ] El pipeline hoy solo se usa desde Streamlit/CLI: crear un servicio mínimo que llame `load_pipeline` y responda texto.
- [ ] El pipeline tarda ~16 s por respuesta; los webhooks de mensajería esperan confirmación rápida. Diseñar respuesta asíncrona (confirmar recepción y enviar la respuesta después).
- [ ] El servidor es interno: para recibir webhooks hace falta una URL pública temporal (túnel) solo para pruebas, sin exponer datos reales.

**Para 3.3:** `docs/B_mensajeria/hoja_de_ruta.md` con pasos y condiciones institucionales para producción.
- [ ] Informe de seguimiento 3 y cierre: 2026-12-04.

## C. Transversal

- [x] **Pruebas unitarias (2026-10-12).** El proyecto no tenía ninguna — se agregó
  `tests/` (pytest, 27 pruebas, no necesitan Ollama/ChromaDB — embeddings simulados donde
  hace falta). Cubre el enrutador de palabras clave de la línea base, los helpers de
  dedup/rerank, la heurística de fundamentación y el mecanismo del enrutador semántico
  del Agentic RAG. Ver `tests/README.md` para qué falta (HyDE, reranker, flujo completo —
  necesitarían el entorno levantado o mocks más grandes).
- [ ] **4.1** Informe final (`docs/informe_final/`), se va escribiendo todo el periodo. Fin del periodo: 2026-12-12.
- [ ] Cualquier cambio de título, objetivos o alcance debe justificarse ante el Comité Académico Asesor (nota del plan firmado).

## Notas

- `config/.claude/settings.json` ya no se versiona (tenía rutas y una IP de otra máquina). Está en `.gitignore`.
- El repo es público: no subir PDFs con cédula/teléfono/firmas ni datos reales de estudiantes (piloto, chats).
- Ollama se reinstaló en esta máquina el 2026-10-15/16 (quedan archivos `unins000.*` en `D:\Ollama\`).
  Tras eso, el servidor dejó de ver los modelos ya descargados (`{"models":[]}` aunque
  `D:\Ollama\models` seguía con ~32 GB de datos) — se arregló reiniciando el proceso
  (`ollama.exe serve`), no hizo falta re-descargar nada. Si vuelve a pasar tras una
  reinstalación/actualización, probar eso primero antes de asumir que los modelos se perdieron.
- ChromaDB no borra del disco las carpetas de colecciones viejas al reconstruir la colección
  (`delete_collection()` + `create_collection()` en `ingest.py`) — quedan huérfanas (identificadas
  por UUID del *segmento*, no de la colección — ver tabla `segments` en `chroma.sqlite3` para saber
  cuál es la viva). Tras cada re-ingesta completa, vale la pena limpiar las que sobren.

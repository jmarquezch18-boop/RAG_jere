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

**Objetivo 1 y 2 — implementación, robustecimiento y comparación: hecho.**
Historial cronológico completo de los 23 experimentos (bueno y malo, con cifras y
evidencia) en [`docs/A_arquitecturas_rag/2.4_historial_experimentos.md`](docs/A_arquitecturas_rag/2.4_historial_experimentos.md).
Esta sección solo lista lo que de verdad sigue abierto:

- [ ] **Yency** no marcó en su revisión de 1.2 si la consolidación Excusa+Incapacidad quedó
  confirmada — falta esa confirmación puntual (ver `Validacion_Yency_2026-10-15.md`).
- [ ] **1.3 — Piloto de satisfacción.** Protocolo y encuesta redactados
  (`docs/A_arquitecturas_rag/1.3_protocolo_piloto_satisfaccion.md`). Falta para correrlo:
  - [ ] Coordinar con Yency el reclutamiento (10–12 estudiantes) — mayor riesgo de calendario.
  - [ ] Montar el arnés técnico A/B (Streamlit, "Sistema A/B" ciego con registro por participante).
  - [ ] Redactar el consentimiento informado (fuera del repo público).
  - [ ] Confirmar las decisiones abiertas del §10 del protocolo (N, fechas, presentación A/B).
- [ ] Decidir con el director cómo presentar el trade-off de 3 puntas (línea base / Agentic
  anterior / Agentic robusto) en el informe final — ver E14 en el historial.
- [ ] **2026-11-11 — "Agentic anterior" nunca tuvo protección de fundamentación en tiempo
  real** (el fix de raíz E16/E17 reduce la fuga pero no la elimina: 1/292 confirmado con
  los modelos nuevos, mismo caso que E14). Se portó la heurística barata a
  `agentic-v1-anterior-modelos-nuevos` (E24-E25). **Falta decidir si se porta también a
  `agentic-v1-anterior-kb-nuevo`** (modelos viejos — Corrida 6, la referencia vigente), que
  tiene el mismo hueco y no se tocó todavía. Y falta re-correr la formal de modelos nuevos
  para confirmar que el fix deja el conteo en 0/292.
- [ ] Gap de medición: "Agentic robusto sin chequeo general" + modelos **viejos** nunca tuvo
  una corrida formal de 3 reps (solo existe mezclada con el cambio de modelos, ver E20-E23)
  — no urgente, pero falta si se va a citar "robusto" con los modelos viejos en el informe.
- [ ] Sin bloqueo: decidir si vale la pena implementar la variante "A1" llana (verificador
  siempre activo, sin atajo CRAG) como contraste adicional.
- [ ] Decidir con el director si la ganancia de latencia de los modelos nuevos
  (`qwen3.5:4b` + `Qwen3-Reranker-0.6B`, −4% a −23% en las 4 comparaciones) justifica la
  caída consistente de `context_precision` (−0.011 a −0.067) para fusionar a
  `master`/`agentic-v1-anterior-kb-nuevo` — ver E21-E23, tabla completa en el historial.
- [ ] Guardar la comparación también en `results/2_comparacion/` (`config.RESULTS_COMPARISON_DIR`)
  — hoy solo vive como markdown en `docs/`, la carpeta de resultados sigue vacía.
- [ ] Compartir el diseño y los resultados con el director (confirmar formalmente las
  "decisiones abiertas" del diseño original, ya resueltas en la práctica al implementar).
- [ ] Informe de seguimiento 1 (plan: 2026-10-02, vencido) e informe de seguimiento 2
  (plan: 2026-11-07, vencido) — acción humana de entrega, no de este repo.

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
- [ ] **2026-11-16 — Limpieza del repo antes de hacerlo público.** El repo está en **privado**
  en GitHub (`CLAUDE.md`, el resumen consolidado y estas notas decían "público"). Mientras
  siga privado no es urgente; si se va a abrir, antes hay que:
  - [ ] `docs/A_arquitecturas_rag/Validacion_Ground_Truth_Actividad_1.2.docx`: tiene el correo
    personal del autor en el encabezado — regenerarlo sin el correo o sacarlo.
  - [ ] `BRIEFING_actualizacion_contenido_y_modelos.md` (raíz): es una nota de trabajo que dice
    no estar pensada para commitear. Sacarla o moverla a `docs/bitacoras/`, y actualizar quien
    la cita (`src/config.py`, `data/pdfs/reference/README.md`,
    `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md`).
  - [ ] IP interna de la GPU escrita a mano en `tools/build_external_dataset.py` (`UNIV_URL`,
    rompe la regla de `OLLAMA_URL`) y citada en el docstring de `evaluation/evaluate_ragas.py`.
  - [ ] `_archive/history_logs/*.txt`: salidas crudas de consola con IPs internas (el
    `.gitignore` ya excluye este tipo de log para lo nuevo).
  - [ ] Cambiar "público" por "privado" en `CLAUDE.md` y en el resumen consolidado (o al
    revés, si se decide abrirlo).
  - Opcional: IPs y usuario de Windows en las bitácoras y en los informes de Herrera (son
    históricos, ver `CLAUDE.md`); `results/1_baseline/Salud1.pdf` (copia del PDF viejo, ya
    reemplazado por `Salud1_fuente.md`; ningún código lo usa).
  - Ojo: borrar en un commit nuevo no lo saca del historial ni de las otras ramas (p. ej.
    `config/.claude/settings.json` sigue en el historial). Sacarlo del todo exige reescribir
    el historial y forzar el push en todas las ramas — irreversible, decidirlo antes de abrirlo.
  - Sin problema: teléfonos y correos institucionales del Área (Área Protegida, Línea Vital,
    CRUE, `@unal.edu.co`) son públicos.

## Notas

- `config/.claude/settings.json` ya no se versiona (tenía rutas y una IP de otra máquina). Está en `.gitignore`.
- El repo está en **privado** en GitHub (verificado 2026-11-16), pero se trabaja como si fuera
  público: no subir PDFs con cédula/teléfono/firmas ni datos reales de estudiantes (piloto,
  chats). Ver la limpieza pendiente en §C.
- Ollama se reinstaló en esta máquina el 2026-10-15/16 (quedan archivos `unins000.*` en `D:\Ollama\`).
  Tras eso, el servidor dejó de ver los modelos ya descargados (`{"models":[]}` aunque
  `D:\Ollama\models` seguía con ~32 GB de datos) — se arregló reiniciando el proceso
  (`ollama.exe serve`), no hizo falta re-descargar nada. Si vuelve a pasar tras una
  reinstalación/actualización, probar eso primero antes de asumir que los modelos se perdieron.
- ChromaDB no borra del disco las carpetas de colecciones viejas al reconstruir la colección
  (`delete_collection()` + `create_collection()` en `ingest.py`) — quedan huérfanas (identificadas
  por UUID del *segmento*, no de la colección — ver tabla `segments` en `chroma.sqlite3` para saber
  cuál es la viva). Tras cada re-ingesta completa, vale la pena limpiar las que sobren.

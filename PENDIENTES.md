# Pendientes del TDG

_Actualizado: 2026-10-11 (semana 8 de 16 del cronograma). Fuente de las actividades:
`docs/0_plan/plan_trabajo_grado.md`. Estado detallado: `docs/0_plan/RESUMEN_CONSOLIDADO_TDG.md`
y `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md`.
Al terminar algo, tachar aquí (`~~así~~`) o moverlo a "Hecho" y subirlo a git._

## 0. Verificación de la reorganización — HECHO (2026-10-06/07)

La rama de reorganización se verificó, corrigió y ya está unida a `master`. El pipeline
completo corre sin errores (baseline y agentic, ver abajo).

## A. Frente A — Arquitecturas RAG (Objetivos 1 y 2)

**Objetivo 1 (semanas 1–6):**
- [x] Métricas de referencia de la línea base (fidelidad, relevancia, precisión/recall de
  contexto, latencia total y por paso) — corridas 3x sobre v2 y v5, sin errores, con
  validación cruzada de un segundo juez independiente. Ver `docs/bitacoras/LIMPIEZA_DE_JUAN.md` §9.
- [ ] **1.2 — BLOQUEADO EN YENCY.** `docs/A_arquitecturas_rag/Validacion_Ground_Truth_Actividad_1.2.docx`
  (93 preguntas) ya se le envió; falta que lo devuelva corregido/firmado. Al llegar: pasar
  sus correcciones a `evaluation/datasets/test_dataset_v2.py` y `v5.py`, y re-correr si cambió algo.
- [ ] **1.3 — BLOQUEADO EN YENCY, a propósito.** El piloto de satisfacción se diseñará y
  correrá junto con la comparación de ambas arquitecturas (un solo piloto, no uno por
  arquitectura) — decisión explícita, no un olvido. Falta: definir con ella cuántos
  estudiantes, qué tareas fijas, y la encuesta corta (CSAT o UMUX-lite, ~5 ítems).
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
- [ ] **Pendiente real, no bloqueado por nadie:** decidir si calibrar/ajustar el enrutador
  para la regresión encontrada (preguntas tipo "ayuda fuera de horario laboral" que se
  clasifican como simples y pierden HyDE), y si vale la pena implementar la variante "A1"
  llana (verificador siempre activo, sin atajo CRAG) como contraste adicional.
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

- [x] **3.2 (parcial)** Prototipo implementado: `src/channels/google_chat/`.
  Conecta el Agentic RAG (A1-rápida). Patrón asíncrono (acuse de recibo
  inmediato + respuesta real publicada después) porque el pipeline tarda
  más de lo que Chat espera para una respuesta síncrona. Probado localmente
  de punta a punta (sin cuenta de servicio real todavía).
- [ ] **3.2** Falta la prueba end-to-end real: crear el proyecto de Google
  Cloud, habilitar la Chat API, cuenta de servicio, túnel público, y
  probarlo desde un espacio de Chat de verdad — requiere que el usuario
  complete esos pasos (ver el README de `google_chat/`, pasos 1-4).
- [ ] Decidir si esto reemplaza WhatsApp/Telegram del todo o si se
  documentan los tres como opciones evaluadas (más fiel al plan original).

**Para 3.1 (requisitos y normativa → `docs/B_mensajeria/requisitos_y_normativa.md`):**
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

- [ ] **4.1** Informe final (`docs/informe_final/`), se va escribiendo todo el periodo. Fin del periodo: 2026-12-12.
- [ ] Cualquier cambio de título, objetivos o alcance debe justificarse ante el Comité Académico Asesor (nota del plan firmado).

## Notas

- `config/.claude/settings.json` ya no se versiona (tenía rutas y una IP de otra máquina). Está en `.gitignore`.
- El repo es público: no subir PDFs con cédula/teléfono/firmas ni datos reales de estudiantes (piloto, chats).

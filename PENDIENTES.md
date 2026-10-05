# Pendientes del TDG

_Actualizado: 2026-10-05 (semana 7 de 16 del cronograma). Fuente de las actividades:
`docs/0_plan/plan_trabajo_grado.md`. Estado detallado: `docs/0_plan/RESUMEN_CONSOLIDADO_TDG.md`.
Al terminar algo, tachar aquí (`~~así~~`) o moverlo a "Hecho" y subirlo a git._

## 0. Primero, al bajar esta rama al servidor (D:\TDG-juan\RAG)

La rama `reorganizar-estructura-frentes-tdg` movió carpetas y rutas. **No se ha podido probar el
pipeline completo** (hace falta Ollama + GPU). Hacerlo antes de seguir:

```powershell
git fetch origin
git checkout reorganizar-estructura-frentes-tdg
$env:OLLAMA_URL = "http://localhost:11434"        # o la URL de Ollama de esta máquina
python src/config.py                               # debe imprimir la config sin error
python run_all.py --skip-ingest --test-version v2  # corrida corta (15 preguntas)
```

- [ ] Verificar que corre y que el CSV nuevo cae en `results/1_baseline/`.
- [ ] Si algo falla por rutas, corregirlo y subir el arreglo a esta rama.
- [ ] Si todo bien: abrir pull request a `master` y unirlo.
- [ ] En GitHub, borrar la rama vieja `claude/cool-lamport-jxn5u6` (Branches → papelera). Ya está contenida en la nueva.

## A. Frente A — Arquitecturas RAG (Objetivos 1 y 2)

**Objetivo 1 (semanas 1–6, debería estar cerrado):**
- [ ] **1.2** Enviar a Yency `docs/A_arquitecturas_rag/Validacion_Ground_Truth_Actividad_1.2.docx` (93 preguntas) y recibirlo corregido/firmado.
- [ ] Pasar sus correcciones a `evaluation/datasets/test_dataset_v2.py` y `v5.py`; si cambia algo, re-correr la línea base.
- [ ] **1.3** Diseñar el piloto de satisfacción: cuántos estudiantes, preguntas/tareas fijas, encuesta corta tras usarlo (CSAT o UMUX-lite, ~5 ítems). Acordarlo con Yency. El plan firmado lo exige.
- [ ] Confirmar que se entregó el informe de seguimiento 1 (fecha plan: 2026-10-02).

**Objetivo 2 (semanas 5–11, hoy debería estar en curso; NO iniciado):**
- [x] **2.1** Borrador del diseño: `docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md` (roles, variantes A0–A3, contrato de interfaz, riesgos).
- [ ] **2.1** Revisar el diseño con el director y cerrar las decisiones abiertas de su §9: framework (recomendado DSPy), número de variantes, qué hacer si la verificación falla, criterios de decisión y umbrales.
- [ ] **2.1** Leer `HyDERetriever` y confirmar si se puede omitir la hipótesis en la 2.ª pasada (no requiere GPU).
- [ ] **2.2** Implementar en `src/rag/agentic/` reutilizando la misma base vectorial (`data/`), el mismo `config.py` y el mismo `evaluation/`; guardar resultados en `results/2_agentic/` (`config.RESULTS_AGENTIC_DIR`).
- [ ] **2.3** Comparar contra `results/1_baseline/` en `results/2_comparacion/`: fidelidad, relevancia, precisión/recall de contexto y latencia (la línea base tarda ~16 s; HyDE es ~7 s de eso).
- [ ] Antes de comparar: decidir el juez RAGAS definitivo (`answer_relevancy` cambia de veredicto según el juez; ver bitácora) y usar el MISMO para ambas arquitecturas.
- [ ] Informe de seguimiento 2: 2026-11-07.

## B. Frente B — Mensajería / WhatsApp (Objetivo 3, semanas 11–15 ≈ 2026-11-02 → 12-04; NO iniciado)

Se puede avanzar ya con la parte documental (3.1), que no necesita código.

**Decisiones por tomar:**
- [ ] Canal del prototipo: WhatsApp Business API (prioridad del plan) vs Telegram (alternativa del plan). Telegram no requiere aprobación de Meta; sirve para probar el flujo primero y dejar WhatsApp como objetivo.
- [ ] Qué pipeline se conecta: el ganador de la comparación (Frente A). Mientras tanto, el baseline sirve de prueba.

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

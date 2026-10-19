# Briefing — Actualización de contenido del KB + experimento de modelos nuevos

_Generado con Claude Code el 2026-10-15. Pégalo en otro chat para dar contexto completo.
No está pensado para commitear tal cual; es una nota de trabajo._

## Contexto del proyecto
Chatbot RAG del Área de Salud (Bienestar, UNAL La Paz). Dos frentes: (A) comparar línea base
RAG vs Agentic RAG; (B) integración con mensajería (ya se eligió Google Chat). Documento fuente
único de la ingesta: `data/pdfs/reference/Salud1.pdf` (62 chunks). Config única: `src/config.py`.
Colección Chroma: `salud_mxbai_embed_large_latest`, embed `mxbai-embed-large:latest`.

## Lo que se quiere actualizar (info nueva, aún NO mostrada a Yency)
De una conversación con Yency + 4 capturas de afiches institucionales:
1. **Línea Vital** (`310 566 82 34`): es un servicio **del territorio, NO de la Sede**.
   (El dataset actual la describe como "servicio de la Sede" → queda MAL.)
2. **Ecosistema Digital "Positivamente a tu Lado"** (positivamente.positiva.gov.co): plataforma
   de orientación/apoyo psicológico 24/7 (Positiva + UNAL). Pasos: usuario "Generación Positiva",
   número de documento, clave = primeros 6 dígitos del documento, módulo "Orientación y
   Acompañamiento Psicológico", activar permisos cámara/mic/audio, "Ir a mi consulta", aceptar
   consentimiento, fila virtual por orden de llegada.
3. **Póliza #533 opción 4** para salud mental (el dataset actual usa opción 5 para trámite de
   póliza → hay que AGREGAR la opción 4).
4. **Servicio Área Protegida**: 24h con Hospital El Socorro E.S.E de San Diego, se activa al
   `320 524 11 08`. (Ya está en el dataset y COINCIDE con la captura. ✓)
5. **Cambio en la ubicación temporal del Área de Bienestar** (pendiente de precisar el dato).

## Hallazgo técnico #1 — Contenido vs Modelos son capas independientes
- Cambiar **contenido** (texto del PDF) → OBLIGA a re-ingestar. No se puede "en código" sin caer
  en hardcodear respuestas en el prompt/few-shot (ya causó un bug: el bot citó un teléfono de un
  ejemplo few-shot en vez del contexto; por eso existe el chequeo de fundamentación).
- Cambiar **modelos** (LLM/reranker, rama `agentic-v3-modelos-nuevos`) → NO re-ingesta, porque
  NO cambia `EMBED_MODEL` (sigue `mxbai-embed-large:latest`). El LLM y el reranker solo actúan
  al momento de consultar. v3 cambia: gemma3:4b→qwen3.5:4b y bge-reranker-v2-m3→Qwen3-Reranker-0.6B.
- Lo que obliga a re-ingestar es cambiar el CONTENIDO o el EMBED_MODEL. Nada más.

## Hallazgo técnico #2 — La ingesta es siempre completa, no incremental
`src/core/ingest.py` hace `delete_collection()` + `create_collection()` + re-embebe los 62 chunks.
No existe "solo lo nuevo". Y es lo correcto: insertar solo lo nuevo dejaría chunks viejos
contradiciendo a los nuevos. Reconstruir todo garantiza consistencia y cuesta minutos.

## Hallazgo técnico #3 — Cómo quedan las comparaciones
| Escenario | Baseline | Agentic | ¿Comparación válida? |
|---|---|---|---|
| Oficial (master, KB viejo) | gemma3:4b+bge | mismo embed | ✅ referencia del TDG |
| master + KB NUEVO | mismos modelos, KB nuevo | mismos modelos, KB nuevo | ✅ sigue justa (re-correr ambas) |
| Rama v3 (modelos nuevos) | qwen3.5:4b+Qwen-rerank | mismos nuevos | ⚠️ ya no es la referencia oficial |
Clave: un cambio de contenido NO sesga baseline↔agentic (comparten el mismo Chroma), pero
invalida la comparabilidad con los números VIEJOS (midieron contra otro KB).

## Hallazgo técnico #5 — Cuántas evaluaciones hay que correr
Una "evaluación" = correr UNA arquitectura sobre el dataset y sacarle métricas RAGAS. La
comparación clásico-vs-agéntico SIEMPRE cuesta 2 evaluaciones (baseline + agentic) sobre la
MISMA config — "re-correr ambas" significa que al cambiar el KB hay que re-correr baseline Y
agentic, no solo el agéntico (si no, comparas KB-nuevo vs KB-viejo = trampa).

Las "3 cosas" de la tabla de arriba son 3 COMPARACIONES; cada una cuesta 2 evaluaciones. Pero no
hace falta correrlas todas. Depende de qué quieras responder:

| Quieres responder… | Evaluaciones nuevas | Total |
|---|---|---|
| Núcleo del TDG (clásico vs agéntico, contenido corregido) | master-baseline + master-agentic | 2 |
| + ¿el AGENTE mejora con modelos nuevos? | añade v3-agentic | 3 |
| + ¿los modelos ayudan también al BASELINE? | añade v3-baseline | 4 |

Con esas 4 evaluaciones salen TODAS las comparaciones:
- master-baseline vs master-agentic → comparación oficial del TDG (KB nuevo, modelos viejos)
- master-agentic vs v3-agentic → ¿los modelos nuevos mejoran el agente?
- master-baseline vs v3-baseline → ¿los modelos mejoran también el baseline?
- v3-baseline vs v3-agentic → clásico vs agéntico con todo nuevo (anexo de la rama v3)

Notas:
- Se re-ingesta el contenido UNA sola vez: v3 no cambia `EMBED_MODEL`, así que lee la MISMA
  colección Chroma que master. No hay que re-ingestar por rama.
- Los números viejos (Corrida 3, KB actual) quedan RETIRADOS, no son evaluaciones a generar:
  al corregir contenido + ground_truth dejan de ser comparables. Se reemplazan, no se comparan.
- Cada "evaluación" de la tabla, con la metodología rigurosa del proyecto, es 3 corridas × 2
  datasets (v2+v5). O sea "3 evaluaciones" ≈ 18 ejecuciones del arnés (estimar tiempo de GPU).

## Hallazgo técnico #4 — Qué es "ground truth"
Respuesta de referencia validada por humano, en `evaluation/datasets/test_dataset_v2.py` y `v5.py`.
Cada pregunta tiene: `question`, `ground_truth` (respuesta ideal) y contextos esperados. RAGAS
compara la respuesta real + chunks recuperados contra eso → 4 métricas (fidelidad, relevancia,
precisión y recall de contexto). Yency valida que los ground_truth sean correctos (actividad 1.2,
BLOQUEADA en ella). Si el contenido cambia, los ground_truth que describen lo viejo quedan mal.

## Plan recomendado (orden)
1. CONTENIDO primero, sobre config de `master` (modelos congelados): juntar correcciones +
   capturas + ubicación, actualizar `Salud1.pdf`, CORREGIR ground_truths (línea vital=territorio,
   póliza opción 4, ubicación), re-ingestar con el embed actual, re-correr baseline + agentic.
   Mostrárselo TODO a Yency en una sola revisión (encaja con la actividad 1.2 bloqueada).
2. MODELOS después, por separado, en la rama v3 (sin re-ingestar): medir "¿mejora el agente con
   mejores piezas?". Correr v3-agentic vs v3-baseline (justo interno) y/o v3-agentic vs
   master-baseline (mejora total). Reportar como anexo/exploración, NO como comparación oficial.
3. NO mezclar (1) y (2): si cambias contenido Y modelos a la vez, no sabrás qué movió las métricas.

## Preguntas abiertas / decisiones pendientes
- ¿Hay fuente editable del `Salud1.pdf` o solo el PDF? (define cómo editar el contenido)
- Dato exacto de la nueva ubicación temporal del Área de Bienestar.
- Privacidad (repo público): 320 524 11 08 y 533 son líneas institucionales de afiche público
  (ya están en el dataset) — confirmar criterio antes de añadir más números.

## HANDOFF 2026-10-15 — estado y pendientes (para correr en el PC de la GPU)

Rama con todo el trabajo: `actualizar-contenido-kb-y-ground-truth` (subida a GitHub).
`master` quedó limpio. Las 4 capturas de pantalla NO se subieron (quedaron solo en el PC local).

### Ya hecho (commiteado en la rama)
- `data/pdfs/reference/Salud1_fuente.md`: fuente editable limpia (reemplaza el PDF).
  Correcciones de frases pegadas, referencias "descrito arriba" auto-contenidas, Excusa+Incapacidad
  consolidadas, + Positivamente (pasos) + póliza #533 Opción 4, ubicación nueva Fase 2 piso 3 of. 531.
- `evaluation/datasets/test_dataset_v2.py` (15 preguntas) y `test_dataset_v5.py` (70):
  7 correos corregidos, 1 URL unida, ubicación->531 (10 GT), Q62/Q74 reescritos, 10 duplicados
  podados, Q2/Q68 reformulados, Q13 reescrito, +Q79/Q80 nuevas, hops recalibrado a 1/1 en v5.
- `docs/A_arquitecturas_rag/Validacion_Yency_2026-10-15.md`: documento para que Yency valide.

### Pendiente 1 — apuntar la ingesta al .md y validar el troceo (dry-run)
NO se pudo correr el dry-run en el PC local: ese Python no tiene `docling`/`requests`/`chromadb`.
En el PC de la GPU (con el entorno del proyecto y Ollama):
```
# PowerShell:
$env:OLLAMA_URL = "http://localhost:11434"
python src/core/ingest.py --pdf data/pdfs/reference/Salud1_fuente.md --dry-run
```
Revisar que las secciones (los `##` del .md) se detecten bien ANTES de re-ingestar de verdad.
Si el troceo se ve bien, cambiar en `src/config.py` el `PDF_PATH` a `Salud1_fuente.md`
(o dejar el `--pdf` explícito en el comando de ingesta).

### Pendiente 2 — re-ingestar (reconstruye la colección Chroma completa)
```
$env:OLLAMA_URL = "http://localhost:11434"
python src/core/ingest.py --pdf data/pdfs/reference/Salud1_fuente.md
```
Recordar: la ingesta borra y recrea la colección `salud_mxbai_embed_large_latest` (no incremental).
Mismo embed (`mxbai-embed-large:latest`) => misma colección => v3 también la usará sin re-ingestar.

### Pendiente 3 — re-correr la comparación (baseline + agentic) sobre el KB nuevo
Re-correr AMBAS arquitecturas (si no, la comparación queda tramposa). Ver "Hallazgo técnico #5"
arriba para cuántas evaluaciones. Los GT de ubicación/opción4/Positivamente (Q79/Q80) SOLO dan
bien con el KB nuevo ya re-ingestado.

### Pendiente 4 — validación de Yency (Pista A) — RESPONDIDA 2026-10-18, aplicada
Yency devolvió `docs/A_arquitecturas_rag/Revisa_Validacion_Yency_2026-10-15-yscv.docx`. Aplicado:
- Ubicación de atención en salud corregida a **Fase 2, Bloque 3, piso 3** (NO era "oficina 531").
- Primera Escucha = **Área de Acompañamiento Integral** (no de Salud); se da en el salón de
  Bienestar. (Yency dio el nombre de la profesional, pero NO se puso en el KB por ser repo público.)
- Área Protegida: nota de que solo funciona **dentro del campus**.
- Q13 (accidente fuera): agregado condicional de que si es **vital** se va a urgencias primero
  y luego se reporta a la póliza. Se **mantiene Opción 5** para accidentes (Yency escribió
  "Opción 4" pero contradecía el afiche y su propia confirmación de que Opción 4 = salud mental).
- Q79 (Opción 4 salud mental), Q80 (Positivamente), póliza Opción 4, Positivamente, Área
  Protegida: confirmados OK por Yency.
- FALTA SOLO: que Yency confirme la consolidación Excusa+Incapacidad (no la marcó).

### Pendiente 5 — experimento de modelos v3 (aparte, opcional)
Rama `agentic-v3-modelos-nuevos` (qwen3.5:4b + Qwen3-Reranker-0.6B, sin re-ingestar). Correrlo
DESPUÉS y por separado, como anexo — no es la comparación oficial.

### Nota de deuda pendiente (decisiones aún abiertas)
- Las 4 capturas de pantalla y este BRIEFING: decidir si van al repo y dónde (hoy el BRIEFING sí
  se subió a la rama para tener el contexto en el otro PC; las capturas no).
- `PDF_PATH` sigue apuntando al PDF viejo en `config.py` — cambiarlo es parte del Pendiente 1.

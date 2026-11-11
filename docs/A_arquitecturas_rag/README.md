# Frente A — Comparación de arquitecturas RAG

Cubre los **Objetivos 1 y 2** del plan (`../0_plan/plan_trabajo_grado.md`).

| Actividad | Qué es | Dónde está / estado |
|---|---|---|
| 1.1 | Revisar y documentar el sistema heredado | `../herencia_herrera/` y `../bitacoras/LIMPIEZA_DE_JUAN.md` — hecho |
| 1.2 | Ground truth validado por la tutora | Validación de Yency respondida y aplicada al KB y los datasets (2026-10-18/19) — ver `Validacion_Yency_2026-10-15.md` |
| 1.3 | Métricas de la línea base + piloto de satisfacción | Métricas hechas (`../../results/1_baseline/`); protocolo y encuesta del piloto redactados (`1.3_protocolo_piloto_satisfaccion.md`) — falta coordinar reclutamiento con Yency y montar el arnés A/B |
| 2.1 | Diseño de la arquitectura multi-agente | [`2.1_diseno_agentic_rag.md`](2.1_diseno_agentic_rag.md) — implementado como variante A1-rápida (no A1-A3 tal cual el diseño original, ver `2.4_historial_experimentos.md`) |
| 2.2 | Implementación y evaluación equivalente | Hecho — `src/rag/agentic/`, probado con el arnés real y con mensajes reales en Google Chat |
| 2.3 | Comparación y selección | Hecho — 6 corridas formales + experimento de modelos nuevos. Análisis completo en [`2.3_comparacion_resultados.md`](2.3_comparacion_resultados.md); historial cronológico de todo lo probado (bueno y malo) en [`2.4_historial_experimentos.md`](2.4_historial_experimentos.md) |

Estado detallado y fechas: `../0_plan/RESUMEN_CONSOLIDADO_TDG.md`. Pendientes reales
(no solo estado): `../../PENDIENTES.md`.

# src/rag/agentic/ — Agentic RAG multi-agente

**Frente A, Objetivo 2** (actividades 2.1 y 2.2). Variante **A1-rápida**
implementada (2026-10-07); A1/A2/A3 todavía no.

```python
from src.rag.agentic import load_agentic_pipeline

rag = load_agentic_pipeline()                 # variant="A1-rapida" por defecto
pred = rag(question="¿Cómo activo la póliza de accidentes?")
print(pred.answer)
print(pred.step_timings)   # incluye crag_decision, crag_max_score, n_llm_calls, etc.
```

Mismo contrato de salida que la línea base (`.answer`, `.retrieved_contexts`,
`.complexity`, `.step_timings`) — ver `../../../docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md`
§6 para el contrato completo.

## Qué hace A1-rápida, en una frase

Reutiliza el router, el retriever HyDE y el reranker de la línea base sin
tocarlos; la diferencia es que **salta la hipótesis HyDE en preguntas
simples** (el paso más caro del pipeline) y usa el **score del reranker**
como evaluador estilo CRAG, sin llamada LLM extra, para decidir si hace
falta re-recuperar o llamar al Verificador (solo en el caso ambiguo).

- `agents.py` — firma DSPy del Verificador (único agente de esta variante).
- `orchestrator.py` — `AgenticRAG` (el módulo DSPy) y `load_agentic_pipeline()`.

## Pendiente

- Calibrar `AGENTIC_SCORE_HIGH` / `AGENTIC_SCORE_LOW` (`src/config.py`) con
  datos reales — son un punto de partida, no están medidos todavía.
- Correrlo contra `evaluation/` y comparar con la línea base
  (Actividad 2.2/2.3) — por ahora solo está implementado y probado
  manualmente, falta la corrida formal.
- Variantes A1 (verificador siempre activo), A2 (+ planificador) y A3
  (+ chequeo de fundamentación), si el tiempo del TDG alcanza.

## Referencias

- Línea base con la que se compara: `../baseline/rag_pipeline.py`
- Configuración compartida: `../../config.py`
- Resultados: `../../../results/2_agentic/` (ruta en `config.RESULTS_AGENTIC_DIR`)
- Diseño y decisiones: `../../../docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md`

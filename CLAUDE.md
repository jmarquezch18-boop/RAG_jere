# Contexto del proyecto (para Claude Code)

Trabajo de grado (pasantía, UNAL Sede La Paz, 2026-2S): chatbot RAG del Área de Salud de Bienestar.
Dos frentes: **A** comparar la línea base RAG contra un Agentic RAG; **B** adelantar la integración con
mensajería (se prototipó en Google Chat). Idioma de trabajo y documentación: español.

**Antes de empezar, lee `PENDIENTES.md`** (qué falta y en qué orden) y el mapa del `README.md`.

## Dónde va cada cosa

- `src/rag/baseline/` línea base (no cambiar su comportamiento: es la referencia de la comparación)
- `src/rag/agentic/` Agentic RAG (Obj. 2) · `src/channels/` mensajería (Obj. 3)
- `src/config.py` única fuente de configuración, incluidas las carpetas `RESULTS_*_DIR`
- `evaluation/` datasets y RAGAS, compartidos para que la comparación sea justa
- `results/1_baseline|2_agentic|2_comparacion|historico/` · `docs/` (ver `docs/README.md`)

## Reglas

- Hay que exportar `OLLAMA_URL` (PowerShell: `$env:OLLAMA_URL = "http://localhost:11434"`); no se hardcodea.
- El repo está en **privado**, pero se trabaja como si fuera público: nada de cédulas, teléfonos, firmas, claves ni datos reales de estudiantes.
- No tocar `master` directamente: trabajar en una rama y unir por pull request.
- Las bitácoras de `docs/bitacoras/` son históricas; no actualizar sus rutas.
- Esta máquina puede ser el servidor GPU de la universidad (Windows, RTX A5000); `D:\TDG-juan\` es de solo lectura fuera de `RAG\`.

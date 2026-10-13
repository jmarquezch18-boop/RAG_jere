# tests/ — pruebas unitarias

Agregado el 2026-10-12. Antes de esto el proyecto no tenía ninguna
prueba automática — todo se verificaba a mano corriendo el pipeline
completo (ver `docs/bitacoras/` y `PENDIENTES.md`).

## Correr las pruebas

```powershell
.venv\Scripts\python.exe -m pytest tests/
```

No necesitan Ollama, ChromaDB, ni GPU corriendo — son pruebas de
funciones puras (texto/lógica), con los embeddings simulados donde hace
falta (`monkeypatch`). Corren en unos segundos.

## Qué cubren (y qué no)

- `test_classify_question.py` — el enrutador de palabras clave de la
  línea base (`src/rag/baseline/rag_pipeline.py`), incluyendo los casos
  reales encontrados el 2026-10-12/13 probando el prototipo de Google
  Chat (ver `PENDIENTES.md`).
- `test_dedup_and_rerank.py` — los helpers de post-procesamiento de la
  línea base (`_deduplicate_passages`, `_rerank_by_keywords`).
- `test_numeros_sin_fundamento.py` — la heurística de fundamentación del
  Agentic RAG (`src/rag/agentic/orchestrator.py`).
- `test_router_semantico.py` — el mecanismo del enrutador semántico del
  Agentic RAG (`src/rag/agentic/router.py`): prueba que "elegir la
  categoría más parecida" funciona, con embeddings simulados — **no**
  prueba la calidad semántica real de los embeddings de Ollama, eso solo
  se puede verificar con el servidor levantado.

**No cubierto todavía** (requeriría Ollama/ChromaDB corriendo, o mockear
mucho más): `HyDERetriever`, `CrossEncoderReranker`, el flujo completo de
`AgenticRAG.forward()`/`SaludRAG.forward()`, el servidor de Google Chat.
Si se agregan pruebas de integración para esto más adelante, separarlas
en un `tests/integration/` o marcarlas con un marker de pytest, para
poder seguir corriendo las unitarias rápido sin necesitar el entorno
completo.

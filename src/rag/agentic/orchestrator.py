"""Orquestador del Agentic RAG — variante A1-rápida.

Ver docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md (§4, §12) para el
diseño completo. Resumen de la variante A1-rápida:

  1. Enrutador semántico (igual al de "robusto", ver router.py; portado
     el 2026-11-11 — antes de eso usaba el heurístico de palabras clave
     de la línea base, igual que ésta sigue haciendo). Clasifica en
     conversacional / offscope / simple / compleja, sin LLM (solo
     embeddings).
  2. Recuperación ADAPTATIVA: en preguntas simples se salta la hipótesis
     HyDE (el paso más caro del pipeline, ~7s de ~16s totales medidos en
     la línea base) y se busca directo; en preguntas complejas se usa
     HyDE igual que hoy.
  3. Evaluación estilo CRAG usando el score crudo del cross-encoder
     (CrossEncoderReranker.score(), sin llamada LLM): score alto →
     sintetizar directo; score bajo → re-recuperar con HyDE (máx. 1 vez);
     score intermedio ("ambiguo") → ahí sí se llama al Verificador LLM.
  4. Síntesis: EXACTAMENTE el mismo generador, system prompt y demos que
     la línea base (se piden prestados de una instancia de SaludRAG) —
     así la comparación mide la orquestación, no un modelo distinto.

No se modifica src/rag/baseline/ (solo se le agregó un método nuevo y
aditivo, CrossEncoderReranker.score() — no se tocó ningún método
existente ni su comportamiento).
"""

import re
import time

import chromadb
import dspy

from src import config as _cfg

# Heurística barata (sin LLM) de teléfonos citados en la respuesta que no
# aparecen en el contexto recuperado — portada desde la rama "robusto"
# (src/rag/agentic/orchestrator.py ahí) el 2026-11-11, tras confirmar con
# una corrida real que el fix de raíz de demos.py (contexto real en los
# few-shot) reduce pero no elimina la fuga: 1/292 en la corrida formal con
# qwen3.5:4b, mismo tipo de pregunta ("emergencia y no puedo asistir a mi
# EPS...") que ya había fallado en la Corrida 4. "Anterior" nunca tuvo
# ninguna protección en tiempo real — con esto deja de estar sin ninguna.
_PHONE_PATTERN = re.compile(r"\b\d{2,3}[ .-]\d{3}[ .-]\d{2}[ .-]\d{2}\b|\b\d{10}\b")


def _numeros_sin_fundamento(answer: str, context: str) -> list[str]:
    """Números con forma de teléfono citados en `answer` que no aparecen
    (ni siquiera sin espacios/separadores) en `context`."""
    encontrados = _PHONE_PATTERN.findall(answer or "")
    if not encontrados:
        return []
    context_compacto = re.sub(r"\D", "", context or "")
    return [
        num for num in encontrados
        if re.sub(r"\D", "", num) not in context_compacto
    ]


from src.rag.baseline import rag_pipeline as bl
from src.rag.agentic.agents import VerificadorSignature
from src.rag.agentic.router import RouterSemantico


class AgenticRAG(dspy.Module):
    """Variante A1-rápida del Agentic RAG. Misma forma de salida que
    SaludRAG (.answer, .retrieved_contexts, .complexity, .step_timings),
    con claves nuevas en step_timings para los pasos propios de esta
    variante (ver abajo en forward())."""

    def __init__(
        self,
        collection: chromadb.Collection,
        reranker: "bl.CrossEncoderReranker",
        hyde_retriever: "bl.HyDERetriever",
        lm,
        verifier_lm,
        embed_model: str,
        pool_k: int,
        k: int,
    ):
        super().__init__()
        self.collection = collection
        self.reranker = reranker
        self.hyde_retriever = hyde_retriever
        self.lm = lm
        self.embed_model = embed_model
        self.pool_k = pool_k
        self.k = k

        # Enrutador semántico (ver src/rag/agentic/router.py) — portado
        # desde "robusto" el 2026-11-11, tras confirmar con preguntas
        # adversariales reales que el enrutador heurístico de la línea
        # base (que esta variante usaba hasta ahora) rebota mensajes
        # genuinos de crisis emocional y síntomas coloquiales como
        # `offscope` (el peor de los tres errores posibles — cero intento
        # de ayudar). Ver E26 en 2.4_historial_experimentos.md.
        self.router = RouterSemantico(embed_model)

        # Verificador: un único dspy.Predict con el modelo liviano (llama3.2,
        # el mismo que ya usa HyDE, para no cargar VRAM extra).
        self.verificador = dspy.Predict(VerificadorSignature)
        self.verifier_lm = verifier_lm

        # Pedir prestado el generador de la línea base (mismo system prompt
        # — las reglas 1-12) en vez de duplicarlo. El retriever que le
        # pasamos no se usa para nada (SaludRAG.__init__ solo lo guarda en
        # un atributo).
        _dummy_retriever = bl.ChromaRetriever(collection, k=k, embed_model=embed_model)
        _demo_source = bl.SaludRAG(_dummy_retriever, lm=lm)
        self.generate = _demo_source.generate

        # PROBADO 2026-10-22 (mismo fix que en agentic-v2-robusto, ver
        # master): los 5 demos de la línea base usan
        # `context=_INSTRUCTIONS` (el mismo texto fijo en los 5) en vez de
        # un fragmento real — el modelo nunca aprendió, de sus propios
        # ejemplos, "sacá el dato DE este contexto". Se reemplazan por los
        # mismos 5 ejemplos con el contexto real de cada uno (demos.py).
        # Se prueba aquí, en la variante rápida, para ver si alcanza sola
        # (sin los chequeos caros del robusto) para no alucinar.
        from src.rag.agentic.demos import construir_demos
        self.generate.demos = construir_demos()

        # AGREGADO 2026-11-11 (mismo fix que en master, ver
        # instructions.py para el porqué completo): sin esto, ante
        # preguntas ambiguas sobre si ir o no al médico, el generador
        # hacía una especie de triage ("no es necesario ir, solo si
        # aparece X síntoma") — una decisión clínica que el Área de Salud
        # no hace. No se toca la línea base (firma nueva, no mutación).
        from src.rag.agentic.instructions import SaludSignatureAgentic
        self.generate.signature = SaludSignatureAgentic

    # ── Recuperación directa (sin HyDE) para preguntas simples ────────────
    def _retrieve_direct(self, query: str) -> list[str]:
        """Búsqueda vectorial directa + reranker, sin generar hipótesis
        HyDE. Es la pieza que el diseño (§12) proponía verificar: como
        HyDERetriever no tiene un flag para desactivar HyDE, esta es la
        alternativa que el propio diseño preveía si no lo tuviera."""
        query_vec = bl._embed(query, self.embed_model)
        results = self.collection.query(
            query_embeddings=[query_vec],
            n_results=self.pool_k,
            include=["documents"],
        )
        candidates = results["documents"][0]
        if self.reranker is not None:
            return self.reranker.rerank(query, candidates, top_k=self.k)
        return candidates[: self.k]

    def forward(self, question: str, chat_history: list[dict] | None = None) -> dspy.Prediction:
        _t_start = time.perf_counter()
        n_llm_calls = 0
        n_retrievals = 0

        # 1-2. Conversacional / nombre del estudiante — idéntico a la línea base.
        student_name = bl.SaludRAG._extract_name(chat_history) if chat_history else None
        direct = bl.SaludRAG._direct_answer(question, student_name)
        if direct is not None:
            direct.complexity = "conversational"
            direct.step_timings = {
                "total_s": time.perf_counter() - _t_start,
                "n_llm_calls": 0,
                "n_retrievals": 0,
            }
            return direct

        # 3. Enrutador semántico (ver router.py) — reemplaza al heurístico
        # de palabras clave de la línea base, portado desde "robusto" el
        # 2026-11-11 (ver nota junto a self.router en __init__).
        _t_routing = time.perf_counter()
        complexity = self.router.classify(question)
        routing_s = time.perf_counter() - _t_routing

        if complexity == "offscope":
            # Invita a reformular en vez de cerrar la puerta — ver nota en
            # master/src/rag/agentic/orchestrator.py sobre por qué (no se
            # encontró un umbral de confianza confiable para distinguir
            # offscope real de una clasificación dudosa, ver E27).
            pred = dspy.Prediction(
                answer=(
                    "No logré identificar tu pregunta como un tema de salud "
                    "o bienestar en la universidad. Si sí lo es, intenta "
                    "contarme con otras palabras qué te pasa o qué "
                    "necesitas — a veces ayuda ser más específico. Si no es "
                    "un tema de salud, escribe a salud_delapaz@unal.edu.co "
                    "para que te orienten."
                ),
                retrieved_contexts=[],
            )
            pred.complexity = "offscope"
            pred.step_timings = {
                "routing_s": routing_s,
                "total_s": time.perf_counter() - _t_start,
                "n_llm_calls": 0,
                "n_retrievals": 0,
            }
            return pred

        query = question

        # 4. Recuperación ADAPTATIVA: sin HyDE en preguntas simples.
        _t_retrieval = time.perf_counter()
        used_hyde = complexity != "simple"
        if used_hyde:
            passages_raw = self.hyde_retriever(query)
            n_llm_calls += 1  # hipótesis HyDE
            hyde_breakdown = dict(getattr(self.hyde_retriever, "last_timings", {}))
        else:
            passages_raw = self._retrieve_direct(query)
            hyde_breakdown = {}
        n_retrievals += 1
        retrieval_s = time.perf_counter() - _t_retrieval

        passages = bl._deduplicate_passages(passages_raw)

        # 5. Evaluación estilo CRAG: el score del reranker decide sin LLM.
        _t_crag = time.perf_counter()
        scores = self.reranker.score(query, passages) if passages else []
        max_score = max(scores) if scores else -999.0
        crag_eval_s = time.perf_counter() - _t_crag

        verify_s = 0.0
        reretrieve_s = 0.0
        can_reretrieve = n_retrievals <= _cfg.AGENTIC_MAX_RERETRIEVALS

        if max_score >= _cfg.AGENTIC_SCORE_HIGH:
            decision = "correcto"
        elif max_score < _cfg.AGENTIC_SCORE_LOW:
            decision = "incorrecto"
            if not used_hyde and can_reretrieve:
                _t_rr = time.perf_counter()
                passages = bl._deduplicate_passages(self.hyde_retriever(query))
                n_retrievals += 1
                n_llm_calls += 1
                used_hyde = True
                reretrieve_s = time.perf_counter() - _t_rr
            # si ya se usó HyDE y sigue bajo: seguir con lo que hay — la
            # regla 10 del system prompt ("no especular") deriva al correo.
        else:
            decision = "ambiguo"
            _t_verify = time.perf_counter()
            chunks_numerados = "\n".join(f"[{i}] {c}" for i, c in enumerate(passages))
            try:
                with dspy.context(lm=self.verifier_lm):
                    verif = self.verificador(question=question, chunks_numerados=chunks_numerados)
                n_llm_calls += 1
                veredicto = (verif.veredicto or "").strip().lower()
                if "insuficiente" in veredicto:
                    if not used_hyde and can_reretrieve:
                        _t_rr = time.perf_counter()
                        passages = bl._deduplicate_passages(
                            self.hyde_retriever(verif.falta or query)
                        )
                        n_retrievals += 1
                        n_llm_calls += 1
                        used_hyde = True
                        reretrieve_s = time.perf_counter() - _t_rr
                else:
                    idx_str = (verif.indices_utiles or "").strip()
                    if idx_str:
                        idxs = [
                            int(x.strip()) for x in idx_str.split(",")
                            if x.strip().isdigit()
                        ]
                        filtered = [passages[i] for i in idxs if 0 <= i < len(passages)]
                        if filtered:
                            passages = filtered
            except Exception:
                # Verificador no interpretable → continuar como si fuera
                # suficiente, tal como define el diseño (§4), y seguir.
                pass
            verify_s = time.perf_counter() - _t_verify

        # 6. Re-ranking léxico + límite por complejidad — idéntico a la línea base.
        passages_reranked = bl._rerank_by_keywords(passages, query)
        limit = 6 if complexity == "simple" else 8
        passages_for_llm = passages_reranked[:limit]
        context = "\n\n---\n\n".join(passages_for_llm)

        header_lines = ["[IDIOMA: Responde ÚNICAMENTE en español. Nunca en inglés.]"]
        if student_name:
            header_lines.append(f"[El estudiante se llama {student_name}.]")
        context = "\n".join(header_lines) + "\n\n" + context

        gen_history = ""
        if chat_history:
            qa_start = next(
                (i for i, m in enumerate(chat_history) if m["role"] == "user"), None
            )
            if qa_start is not None:
                recent_qa = chat_history[qa_start:][-4:]
                lines = []
                for m in recent_qa:
                    role = "Estudiante" if m["role"] == "user" else "Asistente"
                    content = m["content"][:200].replace("\n", " ")
                    lines.append(f"{role}: {content}")
                gen_history = "\n".join(lines)

        # 7. Síntesis — mismo generador/reglas/demos que la línea base.
        _t_gen = time.perf_counter()
        with dspy.context(lm=self.lm):
            pred = self.generate(context=context, chat_history=gen_history, question=question)
        n_llm_calls += 1
        generation_s = time.perf_counter() - _t_gen

        numeros_flagged = _numeros_sin_fundamento(pred.answer, context)
        if numeros_flagged:
            # Mismo criterio que "robusto": mejor una derivación de más que
            # un número de emergencia equivocado (ver nota junto a
            # _numeros_sin_fundamento sobre cuándo se agregó esto aquí).
            print(
                f"[agentic-anterior] BLOQUEADO por fundamentación: la "
                f"respuesta citaba {numeros_flagged}, que no aparece en el "
                f"contexto recuperado para esta pregunta — posible dato "
                f"tomado de un ejemplo de muestra (few-shot demo) en vez "
                f"del contexto real. Se reemplaza por la derivación segura."
            )
            pred.answer = (
                "No tengo información suficiente para responder esto con "
                "seguridad. Te recomiendo escribir a "
                "salud_delapaz@unal.edu.co para una respuesta precisa."
            )

        # Los contextos reportados son los que de verdad llegaron al
        # sintetizador (los verificados/filtrados), no todo lo recuperado
        # — así RAGAS mide precision/recall sobre lo que realmente se usó.
        pred.retrieved_contexts = passages_for_llm
        pred.complexity = complexity
        pred.step_timings = {
            "routing_s": routing_s,
            "retrieval_total_s": retrieval_s,
            "retrieval_hyde_hypothesis_s": hyde_breakdown.get("hyde_hypothesis_s"),
            "retrieval_embed_and_query_s": hyde_breakdown.get("embed_and_query_s"),
            "crag_eval_s": crag_eval_s,
            "crag_decision": decision,
            "crag_max_score": max_score,
            "verify_s": verify_s,
            "reretrieve_s": reretrieve_s,
            "grounding_s": 0.0,  # chequeo general (variante A3, LLM): no implementado, igual que robusto desde 2026-10-23
            "numeros_sin_fundamento": numeros_flagged,  # heurística barata (sin LLM), portada 2026-11-11 — ver nota junto a _numeros_sin_fundamento
            "generation_s": generation_s,
            "total_s": time.perf_counter() - _t_start,
            "n_retrievals": n_retrievals,
            "n_llm_calls": n_llm_calls,
            "used_hyde": used_hyde,
        }
        return pred


def load_agentic_pipeline(
    model: str = None,
    embed_model: str = None,
    hyde_model: str = None,
    verifier_model: str = None,
    variant: str = "A1-rapida",
    use_reranker: bool = True,
) -> AgenticRAG:
    """Fábrica del Agentic RAG — mismo contrato que
    `src.rag.baseline.rag_pipeline.load_pipeline`: devuelve un objeto
    invocable `rag(question=..., chat_history=...)` con `.answer`,
    `.retrieved_contexts`, `.complexity`, `.step_timings`.

    Por ahora solo existe "A1-rapida" (ver diseño §12). Las variantes A1
    (verificador siempre activo, sin el atajo CRAG), A2 (+ planificador) y
    A3 (+ chequeo de fundamentación) quedan para implementar después si el
    tiempo del TDG lo permite — ver PENDIENTES.md.
    """
    if variant != "A1-rapida":
        raise NotImplementedError(
            f"Variante '{variant}' no implementada todavía — solo existe "
            "'A1-rapida'. Ver docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md §12."
        )

    model = model or _cfg.LLM_MODEL
    embed_model = embed_model or _cfg.EMBED_MODEL
    hyde_model = hyde_model or _cfg.HYDE_MODEL
    verifier_model = verifier_model or _cfg.AGENTIC_VERIFIER_MODEL

    lm = bl._make_lm(model)
    hyde_lm = bl._make_lm(hyde_model, max_tokens=_cfg.HYDE_MAX_TOKENS)
    verifier_lm = bl._make_lm(verifier_model, max_tokens=256)

    col_name = bl._collection_name(embed_model)
    client = chromadb.PersistentClient(path=bl.CHROMA_PATH)
    collection = client.get_collection(name=col_name)

    # RAMA agentic-v1-anterior-modelos-nuevos: Qwen3-Reranker-0.6B (ver
    # config.py) devuelve logits crudos sin acotar por defecto — necesita
    # Sigmoid explícito para quedar en la misma escala 0-1 que asumen
    # AGENTIC_SCORE_HIGH/LOW. Si se vuelve a BAAI/bge-reranker-v2-m3, quitar
    # esto (ya da ~0-1 sin ayuda).
    import torch as _torch
    reranker = bl.CrossEncoderReranker(activation_fn=_torch.nn.Sigmoid()) if use_reranker else None
    hyde_retriever = bl.HyDERetriever(
        collection,
        k=bl.TOP_K,
        embed_model=embed_model,
        lm=hyde_lm,
        reranker=reranker,
        pool_k=bl.RERANK_POOL_K,
    )

    return AgenticRAG(
        collection=collection,
        reranker=reranker,
        hyde_retriever=hyde_retriever,
        lm=lm,
        verifier_lm=verifier_lm,
        embed_model=embed_model,
        pool_k=bl.RERANK_POOL_K,
        k=bl.TOP_K,
    )

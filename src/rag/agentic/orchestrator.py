"""Orquestador del Agentic RAG — variante A1-rápida.

Ver docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md (§4, §12) para el
diseño completo. Resumen de la variante A1-rápida:

  1. Enrutador (idéntico a la línea base: conversacional / offscope /
     simple / compleja — sin LLM, reutilizado tal cual).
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
from src.rag.baseline import rag_pipeline as bl
from src.rag.agentic.agents import VerificadorSignature
from src.rag.agentic.demos import construir_demos
from src.rag.agentic.hyde import AgenticHyDERetriever
from src.rag.agentic.instructions import SaludSignatureAgentic
from src.rag.agentic.router import RouterSemantico

# Hallazgo 2026-10-13 (ver docs/A_arquitecturas_rag/2.3_comparacion_resultados.md):
# el generador recibe siempre 5 ejemplos de muestra fijos (few-shot demos,
# prestados de SaludRAG) además del contexto real recuperado. Uno de esos
# ejemplos trae, como dato de muestra, un número de teléfono real (el de
# "Área Protegida"). Se confirmó un caso donde el generador citó ese número
# en una respuesta cuyo contexto REAL no lo contenía — lo tomó del ejemplo,
# no de lo recuperado para esa pregunta. No es grave si el ejemplo tiene el
# dato correcto, pero es un riesgo de fundamentación: el día que ese dato
# cambie en la realidad, el generador seguiría citando el viejo con la
# misma confianza. Esta heurística no lo evita (eso requeriría la variante
# A3 — chequeo de fundamentación — pendiente), pero sí lo DETECTA: compara
# cualquier número con forma de teléfono en la respuesta contra el contexto
# real que se le dio al generador.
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

        # Enrutador semántico (ver src/rag/agentic/router.py) en vez del
        # heurístico de palabras clave de la línea base — generaliza a
        # frases no anticipadas a mano. No se usa en baseline a propósito.
        self.router = RouterSemantico(embed_model)

        # Verificador: un único dspy.Predict con el modelo liviano (llama3.2,
        # el mismo que ya usa HyDE, para no cargar VRAM extra).
        self.verificador = dspy.Predict(VerificadorSignature)
        self.verifier_lm = verifier_lm

        # QUITADO 2026-10-23 — ver nota larga junto a `grounding_s` en
        # forward(). Se dejó `FundamentacionSignature` en agents.py por
        # trazabilidad, pero ya no se instancia ni se llama.

        # Pedir prestado el generador de la línea base (mismo system prompt
        # — las reglas 1-11) en vez de duplicarlo. El retriever que le
        # pasamos no se usa para nada (SaludRAG.__init__ solo lo guarda en
        # un atributo).
        _dummy_retriever = bl.ChromaRetriever(collection, k=k, embed_model=embed_model)
        _demo_source = bl.SaludRAG(_dummy_retriever, lm=lm)
        self.generate = _demo_source.generate

        # NUEVO 2026-10-22 — los 5 demos de la línea base usan
        # `context=_INSTRUCTIONS` (el mismo texto fijo en los 5, no un
        # fragmento real) — el modelo nunca aprendió, de sus propios
        # ejemplos, "sacá el dato DE este contexto"; aprendió "si la
        # pregunta se parece a X, respondé Y" sin mirar el contexto. Es la
        # raíz probable de por qué a veces "copiaba" el número de Área
        # Protegida en preguntas cuyo contexto real no lo tenía. Acá se
        # reemplazan por los mismos 5 ejemplos pero con el contexto real
        # de cada uno (ver demos.py) — no se toca la línea base.
        self.generate.demos = construir_demos()

        # AGREGADO 2026-11-11 — regla 12 solo para el Agentic RAG (ver
        # instructions.py para el porqué completo): sin esto, ante
        # preguntas ambiguas sobre si ir o no al médico, el generador
        # hacía una especie de triage ("no es necesario ir, solo si
        # aparece X síntoma") — una decisión clínica que el Área de Salud
        # no hace. No se toca la línea base (firma nueva, no mutación).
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

        # 3. Enrutador semántico (ver router.py) — reemplaza el heurístico
        # de palabras clave de la línea base. Sigue sin LLM (solo un
        # embedding), pero generaliza a frases no anticipadas a mano.
        _t_routing = time.perf_counter()
        complexity = self.router.classify(question)
        routing_s = time.perf_counter() - _t_routing

        if complexity == "offscope":
            # AGREGADO 2026-11-11 — probando con preguntas adversariales
            # tipo estudiante real encontramos que el router (ni el
            # heurístico ni el semántico, ver calibración en router.py)
            # nunca va a cubrir cada forma posible de pedir ayuda; en vez
            # de perseguir un umbral de confianza (calibrado y no dio una
            # separación limpia entre correcto/incorrecto, ver nota en
            # 2.4_historial_experimentos.md E27) se invita a reformular en
            # el único bucket donde el error sale caro — no cuesta nada
            # cuando el offscope sí era real (capital de Francia, etc.).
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
        # NUEVO 2026-10-13 — hallazgo probando "me duele la espalda": el
        # reranker no conecta bien un síntoma genérico con la pregunta
        # CRUDA (score ~0.0002), pero sí con la HIPÓTESIS de HyDE para esa
        # misma pregunta (score ~0.9998) — la hipótesis ya usa el
        # vocabulario del documento ("oficina 201", "medicina general"),
        # que es justo el puente que el reranker necesita. Por eso, si ya
        # se usó HyDE, se compara contra la hipótesis, no la pregunta cruda.
        def _query_para_score() -> str:
            if used_hyde:
                return getattr(self.hyde_retriever, "last_hypothesis", None) or query
            return query

        def _evaluar_crag(p: list[str]) -> tuple[str, float]:
            q = _query_para_score()
            s = self.reranker.score(q, p) if p else []
            m = max(s) if s else -999.0
            if m >= _cfg.AGENTIC_SCORE_HIGH:
                return "correcto", m
            if m < _cfg.AGENTIC_SCORE_LOW:
                return "incorrecto", m
            return "ambiguo", m

        _t_crag = time.perf_counter()
        decision, max_score = _evaluar_crag(passages)
        crag_eval_s = time.perf_counter() - _t_crag

        verify_s = 0.0
        reretrieve_s = 0.0
        can_reretrieve = n_retrievals <= _cfg.AGENTIC_MAX_RERETRIEVALS

        # CORREGIDO 2026-10-13 — regresión real encontrada en la revisión
        # manual (docs/A_arquitecturas_rag/2.3_comparacion_resultados.md):
        # antes solo se reintentaba con HyDE cuando el score quedaba MUY
        # bajo ("incorrecto"). Un caso real (pregunta sobre ayuda médica
        # fuera de horario laboral) quedó en la zona "ambiguo" con chunks
        # equivocados — el Verificador LLM no pudo rescatarla porque el
        # chunk correcto nunca estuvo en el candidate pool (recuperación
        # directa sin HyDE, no encontró el chunk por diferencia de
        # vocabulario). El Verificador solo puede juzgar lo que ya se
        # recuperó, no puede inventar un chunk mejor. Por eso ahora
        # cualquier resultado que no sea claramente "correcto" dispara un
        # reintento con HyDE antes de gastar la llamada al Verificador.
        if decision != "correcto" and not used_hyde and can_reretrieve:
            _t_rr = time.perf_counter()
            passages = bl._deduplicate_passages(self.hyde_retriever(query))
            n_retrievals += 1
            n_llm_calls += 1
            used_hyde = True
            reretrieve_s = time.perf_counter() - _t_rr
            decision, max_score = _evaluar_crag(passages)

        # NUEVO 2026-10-13 — confirmado en uso real el mismo día (prototipo
        # de Google Chat): cuando ni la recuperación directa ni el
        # reintento con HyDE encuentran algo mínimamente relevante (score
        # por debajo de AGENTIC_SCORE_LOW incluso después del reintento),
        # el generador NO sigue de forma confiable la regla 10 del system
        # prompt ("no especular") — en dos casos reales citó con total
        # confianza un número de teléfono tomado de un ejemplo de muestra
        # en vez de admitir que no tenía la información (detectado por
        # _numeros_sin_fundamento). En vez de confiar en que el LLM se
        # autocontrole, con esta confianza de recuperación se corta ANTES
        # de generar — determinístico, sin riesgo de alucinación.
        if decision == "incorrecto":
            pred = dspy.Prediction(
                answer=(
                    "No tengo información suficiente para responder esto "
                    "con seguridad. Te recomiendo escribir a "
                    "salud_delapaz@unal.edu.co para una respuesta precisa."
                ),
                retrieved_contexts=passages,
            )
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
                "grounding_s": 0.0,
                "numeros_sin_fundamento": [],
                "generation_s": 0.0,
                "total_s": time.perf_counter() - _t_start,
                "n_retrievals": n_retrievals,
                "n_llm_calls": n_llm_calls,
                "used_hyde": used_hyde,
            }
            return pred

        if decision == "ambiguo":
            _t_verify = time.perf_counter()
            chunks_numerados = "\n".join(f"[{i}] {c}" for i, c in enumerate(passages))
            try:
                with dspy.context(lm=self.verifier_lm):
                    verif = self.verificador(question=question, chunks_numerados=chunks_numerados)
                n_llm_calls += 1
                veredicto = (verif.veredicto or "").strip().lower()
                if "insuficiente" not in veredicto:
                    idx_str = (verif.indices_utiles or "").strip()
                    if idx_str:
                        idxs = [
                            int(x.strip()) for x in idx_str.split(",")
                            if x.strip().isdigit()
                        ]
                        filtered = [passages[i] for i in idxs if 0 <= i < len(passages)]
                        if filtered:
                            passages = filtered
                # Si dice "insuficiente": ya no queda otro reintento posible
                # en esta variante (el de HyDE ya se gastó arriba) — seguir
                # con lo que hay, la regla 10 del system prompt deriva al
                # correo si de verdad no alcanza.
            except Exception:
                # Verificador no interpretable → continuar como si fuera
                # suficiente, tal como define el diseño (§4), y seguir.
                pass
            verify_s = time.perf_counter() - _t_verify
        # decision == "correcto": nada más que hacer, se sintetiza directo
        # con los passages ya recuperados.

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
            # NUEVO 2026-10-13 — ya no solo se avisa: se BLOQUEA. Confirmado
            # en uso real que el camino "ambiguo" (con Verificador) también
            # puede, a veces, dejar pasar una respuesta con un dato que no
            # está en el contexto recuperado (ver nota junto a
            # _numeros_sin_fundamento) — no es solo el camino "incorrecto"
            # ya cortado arriba. Mejor una derivación de más que un número
            # de emergencia equivocado.
            print(
                f"[agentic] BLOQUEADO por fundamentación: la respuesta citaba "
                f"{numeros_flagged}, que no aparece en el contexto recuperado "
                f"para esta pregunta — posible dato tomado de un ejemplo de "
                f"muestra (few-shot demo) en vez del contexto real. Se "
                f"reemplaza por la derivación segura."
            )
            pred.answer = (
                "No tengo información suficiente para responder esto con "
                "seguridad. Te recomiendo escribir a "
                "salud_delapaz@unal.edu.co para una respuesta precisa."
            )

        # QUITADO 2026-10-23 — chequeo de fundamentación general (variante A3,
        # LLM chico, gateado a la zona "ambiguo"). Medido con las 108
        # preguntas reales (v2+v5) tras el fix de raíz de demos.py (ver
        # commit "Fix de raiz: demos con contexto real..."): la zona
        # "ambiguo" se dispara en ~25% de las preguntas (21/84), y este
        # chequeo solo bloqueó 2 de esas 21 — ninguna de las 2 era una fuga
        # de teléfono (el único tipo de caso confirmado en producción, ver
        # 2.3_comparacion_resultados.md). O sea: pagaba una llamada LLM
        # extra en 1 de cada 4 preguntas para atrapar, casi siempre, nada —
        # y lo poco que atrapaba ya no es el problema que existía, porque
        # el fix de demos.py lo resuelve en el origen (no en el síntoma).
        # Se deja la heurística barata de arriba (_numeros_sin_fundamento,
        # sin LLM) como red de seguridad — es la que de verdad importa.
        # Pendiente: confirmar con la corrida formal que no hay regresión.
        grounding_s = 0.0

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
            "grounding_s": grounding_s,  # siempre 0.0 — chequeo general (A3) quitado 2026-10-23, ver nota arriba
            "numeros_sin_fundamento": numeros_flagged,  # heurística ligera adicional, ver nota junto a _numeros_sin_fundamento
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

    reranker = bl.CrossEncoderReranker() if use_reranker else None
    # AgenticHyDERetriever, no bl.HyDERetriever: misma lógica de recuperación,
    # pero con la hipótesis corregida para no alucinar diagnósticos médicos
    # (ver src/rag/agentic/hyde.py). No se tocó la línea base.
    #
    # cos_threshold más bajo que el default (0.55): hallazgo 2026-10-13con
    # "me duele la espalda" — la hipótesis correcta ("acude a la oficina
    # 201...") quedó en coseno 0.544 contra la pregunta, justo por debajo
    # del default, y el filtro de "hipótesis fuera de tema" la descartaba
    # de vuelta a la pregunta cruda (que el reranker no conecta con el
    # chunk). 0.45 da margen para síntomas genéricos sin abrir la puerta a
    # hipótesis realmente desviadas (ver diseño del filtro en
    # HyDERetriever.__call__).
    hyde_retriever = AgenticHyDERetriever(
        collection,
        k=bl.TOP_K,
        embed_model=embed_model,
        lm=hyde_lm,
        reranker=reranker,
        pool_k=bl.RERANK_POOL_K,
        cos_threshold=0.45,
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

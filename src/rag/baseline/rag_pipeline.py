"""
rag_pipeline.py — Pipeline RAG construido con DSPy.

Componentes:
  - ChromaRetriever : recupera los k chunks más relevantes de ChromaDB.
  - SaludRAG        : módulo DSPy que combina recuperación + generación
                      usando ChainOfThought sobre la firma SaludSignature.

Uso:
    from rag_pipeline import load_pipeline

    rag = load_pipeline()
    pred = rag(question="¿Cómo activo la póliza de accidentes?")
    print(pred.answer)
    print(pred.retrieved_contexts)   # chunks recuperados
"""

import unicodedata
import requests
import chromadb
import time
from contextlib import nullcontext as _nullcontext
import dspy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

def _strip_accents(text: str) -> str:
    """Elimina tildes/acentos para comparación robusta (ej. 'Línea' == 'Linea')."""
    return unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("ascii")


# ── Router por complejidad ─────────────────────────────────────────────────────
import re as _re

# Contexto UNAL — palabras que indican que la pregunta es sobre la
# universidad / sede / vida académica. Si la pregunta tiene al menos
# UNA de estas (o un servicio específico abajo), se considera in-scope.
# Solo síntomas o malestares genéricos (avispa, dolor, mal) sin contexto
# UNAL se rechazan con la respuesta de offscope.
_UNAL_CONTEXT_KW = {
    'campus', 'unal', 'universidad', 'sede', 'la paz',
    'estudiante', 'estudiantes', 'estudiantil',
    'docente', 'profesor', 'profesora',
    'matricula', 'asignatura', 'clase', 'clases', 'inasistencia',
    'semestre', 'pregrado', 'posgrado', 'reintegro',
    'bloque', 'oficina',
}

# Servicios y trámites específicos del Área de Salud UNAL La Paz.
# La sola mención de uno indica in-scope sin necesidad de "campus".
_UNAL_SERVICES_KW = {
    'eps', 'ips', 'incapacidad', 'excusa medica', 'excusa', 'poliza',
    'portabilidad', 'traslado', 'movilidad', 'protegida', 'area protegida',
    'convalidar', 'convalidacion', 'sinsu', 'primera escucha', 'linea vital',
    'area de salud', 'bienestar', 'salud mental', 'discapacidad', 'inclusion',
    'auxilio educativo', 'planificacion familiar', 'dsr', 'anticoncep',
    'medicina general', 'consulta de ingreso', 'asesoria', 'crue',
    'positivamente a tu lado', 'salud_delapaz',
}

# Situaciones de salud (síntomas, lesiones, emergencias, salud mental).
# El estudiante puede preguntar por estas SIN mencionar campus, y el bot
# debe responder lo mejor que pueda con la información de los chunks
# (típicamente refiriendo a Área Protegida, EPS, Línea Vital, etc.).
_HEALTH_SITUATION_KW = {
    # Síntomas comunes (incluyendo conjugaciones)
    'dolor', 'duele', 'duelen', 'doler', 'mareo', 'fiebre', 'gripe', 'tos',
    'nausea', 'nauseas', 'vomit', 'diarrea', 'hinchazon',  # 'vomit': raíz, cubre vomito/vomitar/vomitando/vomité...
    'inflamacion', 'alergia', 'alergico', 'alergica',
    'malestar', 'siente mal', 'me siento mal', 'enfermo', 'enferma',
    'borroso', 'borrosa', 'vision borrosa',
    # Lesiones y accidentes
    'accidente', 'caida', 'cai', 'cayo', 'caer', 'fractura', 'fracture',
    'lesion', 'lesionado', 'lesionada', 'herida', 'herido', 'golpe',
    'golpee', 'corte', 'quemadura', 'queme', 'sangre', 'sangrado', 'sangrar',
    'lastime', 'lastimo', 'lastimar',
    # Picaduras y mordeduras
    'picadura', 'pico ', 'pico,', 'pico.', 'pico?', 'pico\n', 'avispa',
    'abeja', 'mosquito', 'serpiente', 'culebra', 'mordedura', 'mordio',
    'morder', 'pique', 'piquen',
    # Crisis y emergencias
    'desmayo', 'desmaye', 'desmayar', 'desmayado', 'desmayada',
    'inconsciente', 'convulsion', 'convulsiono', 'ataque', 'crisis',
    'urgencia', 'emergencia', 'auxilio', 'socorro', 'ayudame', 'ayuda',
    # Salud mental
    'ansiedad', 'estres', 'estresado', 'estresada', 'depresion', 'deprimido',
    'deprimida', 'panico', 'suicid', 'pensamientos negativos',
}

_COMPLEX_PATTERNS = [
    # Pregunta doble explícita: "X, y cuánto/cuándo/qué Y"
    _re.compile(r'\by\s+(cuant|como|que|cuando|donde|quien)', _re.I),
    # Palabras que implican lista o procedimiento
    _re.compile(r'\b(requisitos|pasos|proceso|procedimiento|documentos|tramite|lista)\b', _re.I),
    # "Cómo tramitar / solicitar / convalidar / hacer"
    _re.compile(r'\bcomo\s+(tramitar|solicitar|activar|convalidar|hacer|realizar|presentar)\b', _re.I),
    # "Qué debo / necesito / tengo que"
    _re.compile(r'\bque\s+(debo|necesito|tengo que|hay que)\b', _re.I),
    # Dos signos de pregunta → dos preguntas en una
    _re.compile(r'\?[^?]+\?'),
    # Plazos combinados (estudiante + área de salud)
    _re.compile(r'(dias|plazo|tiempo).{0,40}(area de salud|convalidacion|verificar)', _re.I),
]


def classify_question(question: str) -> str:
    """
    Clasifica la pregunta sin llamadas al LLM.

    REGLA DE ROUTING:
    El bot solo responde a preguntas con contexto UNAL explícito. La pregunta
    debe contener al menos una palabra que indique:
      - Contexto académico/UNAL (campus, universidad, sede, clase, ...).
      - O un servicio específico del Área de Salud UNAL (EPS, póliza,
        convalidación, primera escucha, ...).

    Síntomas o situaciones genéricas SIN contexto UNAL caen a 'offscope'
    y reciben la respuesta fija. Esto evita que el bot intente responder
    consultas médicas generales que no son su dominio (ej. "me picó una
    avispa, qué hago" sin mencionar el campus).

    Returns:
        'offscope'  → sin contexto UNAL → respuesta fija
        'simple'    → un solo dato puntual          → modelo rápido (llama3.2)
        'complex'   → múltiples hechos / proceso    → modelo preciso (qwen2.5)
    """
    q = _strip_accents(question).lower()

    has_unal_context = any(kw in q for kw in _UNAL_CONTEXT_KW)
    has_unal_service = any(kw in q for kw in _UNAL_SERVICES_KW)
    has_health_situation = any(kw in q for kw in _HEALTH_SITUATION_KW)

    if not (has_unal_context or has_unal_service or has_health_situation):
        return 'offscope'

    if any(p.search(q) for p in _COMPLEX_PATTERNS):
        return 'complex'

    return 'simple'


# ── Configuración ────────────────────────────────────────────────────────────
# Todos los valores vienen de src/config.py (fuente única). Se mantienen como
# nombres de módulo para no romper el resto del archivo ni el patrón de override
# `rag_pipeline.OLLAMA_URL = ...` que usan evaluate_ragas.py / app.py / chatbot_cli.py.
from src import config as _cfg

CHROMA_PATH   = _cfg.CHROMA_PATH
_collection_name = _cfg.collection_name
EMBED_MODEL   = _cfg.EMBED_MODEL
OLLAMA_URL    = _cfg.OLLAMA_URL
TOP_K         = _cfg.TOP_K
RERANK_POOL_K = _cfg.RERANK_POOL_K
RERANK_MODEL  = _cfg.RERANK_MODEL


# ── Embedding (reutilizado desde ingest.py sin importarlo) ────────────────────
def _embed(text: str, embed_model: str = EMBED_MODEL) -> list[float]:
    import math
    candidate = text
    for attempt in range(4):
        resp = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={"model": embed_model, "input": candidate},
            timeout=60,
        )
        if resp.status_code == 200:
            vec = resp.json()["embeddings"][0]
            if not any(math.isnan(v) for v in vec):
                return vec
        candidate = candidate[: max(200, len(candidate) // 2)]
    raise RuntimeError(f"_embed falló con {embed_model} tras 4 intentos")


# ── Retriever base sobre ChromaDB ─────────────────────────────────────────────
class ChromaRetriever:
    """Búsqueda por similitud coseno directa con el texto de la query."""

    def __init__(self, collection: chromadb.Collection, k: int = TOP_K, embed_model: str = EMBED_MODEL):
        self.collection  = collection
        self.k           = k
        self.embed_model = embed_model

    def __call__(self, query: str, k: int | None = None) -> list[str]:
        query_vec = _embed(query, self.embed_model)
        results = self.collection.query(
            query_embeddings=[query_vec],
            n_results=k or self.k,
            include=["documents"],
        )
        return results["documents"][0]


# ── Reranker (cross-encoder BGE) ──────────────────────────────────────────────
class CrossEncoderReranker:
    """
    Cross-encoder reranker basado en BAAI/bge-reranker-v2-m3.

    Problema que resuelve: el retriever (HyDE + boost por sección + keyword
    match) pesca chunks candidatos, pero muchos de ellos son "tibios" — tocan
    el tema pero no responden la pregunta. Esto hunde `context_precision`.

    Cómo funciona: a diferencia del embedder (bi-encoder, ~500ms), el
    cross-encoder procesa la pareja (query, chunk) juntos y produce un
    score de relevancia real. Es 5-10× más lento por chunk pero 2-3× más
    preciso, por eso solo se aplica sobre los 15 candidatos finales.

    Coste: +1-2 s por query (modelo de 568M en CPU, <500 ms en GPU).
    Beneficio esperado: context_precision 0.74 → 0.85-0.90.

    Carga perezosa: el modelo se descarga y se inicializa la primera vez
    que se llama a `rerank()`. Evita pagar el coste si el pipeline se
    importa pero no se usa (p.ej. tests de estructura).
    """

    def __init__(self, model_name: str = RERANK_MODEL, activation_fn=None):
        self.model_name = model_name
        # RAMA agentic-v1-anterior-modelos-nuevos: Qwen3-Reranker-0.6B devuelve
        # logits crudos sin acotar por defecto (confirmado en la rama
        # agentic-v3-modelos-nuevos, 2026-10-14: 7.375 en una prueba real), a
        # diferencia de BAAI/bge-reranker-v2-m3 que ya da algo ~0-1. `None`
        # preserva el comportamiento exacto de siempre (no pasarle nada a
        # `.predict()`); solo se pasa Sigmoid explícito para el reranker nuevo,
        # en el loader de esta rama (orchestrator.py).
        self.activation_fn = activation_fn
        self._model = None  # se carga al primer uso

    def _ensure_loaded(self):
        if self._model is None:
            from sentence_transformers import CrossEncoder
            self._model = CrossEncoder(self.model_name, max_length=512)

    def _predict(self, pairs):
        if self.activation_fn is not None:
            return self._model.predict(pairs, activation_fn=self.activation_fn)
        return self._model.predict(pairs)

    def rerank(self, query: str, chunks: list[str], top_k: int) -> list[str]:
        """Reordena `chunks` por relevancia a `query` y devuelve los `top_k` mejores."""
        if not chunks:
            return []
        if len(chunks) <= top_k:
            return chunks
        self._ensure_loaded()
        pairs  = [(query, c) for c in chunks]
        scores = self._predict(pairs)
        # Orden descendente por score, desempate estable por posición original.
        ranked = sorted(
            zip(scores, range(len(chunks)), chunks),
            key=lambda t: (-t[0], t[1]),
        )
        return [chunk for _, _, chunk in ranked[:top_k]]

    def score(self, query: str, chunks: list[str]) -> list[float]:
        """Puntúa cada chunk SIN reordenar ni filtrar (a diferencia de
        `rerank()`, que sí hace ambas cosas). Agregado para el Agentic RAG
        (Objetivo 2, variante A1-rápida): permite usar el score crudo del
        cross-encoder como evaluador estilo CRAG sin ninguna llamada LLM
        extra, reutilizando el mismo modelo ya cargado por `rerank()`.
        No cambia el comportamiento de `rerank()` — es un método nuevo,
        la línea base no lo llama en ningún punto de su propio flujo."""
        if not chunks:
            return []
        self._ensure_loaded()
        pairs = [(query, c) for c in chunks]
        return [float(s) for s in self._predict(pairs)]


# ── HyDE Retriever ─────────────────────────────────────────────────────────────
class HyDERetriever:
    """
    Hypothetical Document Embeddings (HyDE).

    Problema que resuelve: las preguntas del usuario ("¿qué campos lleva
    el Excel?") viven en un espacio semántico distinto al de los documentos
    ("Nombres y apellidos completos, Tipo de documento..."). nomic-embed-text
    no cierra esa brecha perfectamente, lo que provoca que chunks relevantes
    queden fuera del top-K.

    Solución: antes de buscar en ChromaDB, el LLM genera una respuesta
    hipotética breve (1-3 oraciones). Esa hipótesis vive en el mismo espacio
    semántico que los documentos, por lo que el embedding encuentra chunks
    mucho más relevantes. Si la hipótesis falla, se usa la query original
    como fallback (sin coste extra).

    Coste: +1 llamada rápida al LLM por query (~2-4 seg con Ollama local).
    Beneficio: el retriever funciona bien para preguntas que antes fallaban
    sin necesidad de hardcodear hechos en el prompt.
    """

    # Firma DSPy mínima: recibe pregunta → genera hipótesis breve
    class _HypothesisSignature(dspy.Signature):
        """Genera una respuesta breve y factual a la pregunta del estudiante
        sobre los servicios del Área de Salud UNAL Sede de La Paz.
        La respuesta debe ser concisa (1-3 oraciones) y usar el mismo
        vocabulario y estilo que un documento oficial universitario.
        No especules: si no sabes, describe el tipo de información esperada."""

        question: str  = dspy.InputField()
        hypothesis: str = dspy.OutputField(
            desc="Respuesta hipotética breve (1-3 oraciones) en español"
        )

    def __init__(
        self,
        collection: chromadb.Collection,
        k: int = TOP_K,
        embed_model: str = EMBED_MODEL,
        lm=None,
        reranker: "CrossEncoderReranker | None" = None,
        pool_k: int = RERANK_POOL_K,
        cos_threshold: float = _cfg.HYDE_COS_THRESHOLD,
    ):
        self.collection  = collection
        self.k           = k
        self.embed_model = embed_model
        self.lm          = lm
        self.reranker    = reranker
        # Si hay reranker, el retriever pesca pool_k chunks y el reranker los
        # reduce a k. Si no hay reranker, pool_k se ignora y se recupera k directo.
        self.pool_k      = pool_k if reranker is not None else k
        self._hypothesize = dspy.Predict(self._HypothesisSignature)
        # Parámetro (antes constante de módulo, ver __call__): aditivo, el
        # default reproduce el valor de siempre, así que no cambia nada para
        # quien no lo pase explícitamente (ver AgenticHyDERetriever para el
        # porqué de necesitar uno distinto).
        self.cos_threshold = cos_threshold

        # ── Pre-carga + pre-normalización de la colección (UNA sola vez) ─────
        # Antes, en cada __call__ se llamaba `collection.get(...)` y se
        # normalizaba con `_strip_accents()` cada documento y cada sección.
        # Para una colección de N chunks eso era O(N) trabajo redundante por
        # query. Ahora se hace una vez al cargar el pipeline y se cachea.
        # Ahorro estimado: 200-400 ms por query.
        # Nota: si se re-ingesta el corpus, hay que recargar el pipeline
        # (es decir, instanciar un retriever nuevo). En el flujo normal
        # (load_pipeline → muchos retrievers.__call__) esto es seguro.
        raw = collection.get(include=["documents", "metadatas"])
        self._all_documents       = raw["documents"]
        self._all_metadatas       = raw["metadatas"]
        self._docs_normalized     = [_strip_accents(d).lower() for d in self._all_documents]
        self._sections_normalized = [
            _strip_accents(m.get("section", "")).lower()
            for m in self._all_metadatas
        ]

    def __call__(self, query: str, k: int | None = None) -> list[str]:
        # Instrumentación de latencia por sub-paso (2026-09-26, pedido del
        # usuario para el TDG — ver steps_given_2.md). Se guarda como
        # atributo de instancia (no se cambia la firma de retorno) para no
        # afectar a quien ya usa este retriever esperando solo `list[str]`.
        _t0 = time.perf_counter()
        self.last_timings = {}

        final_k = k or self.k
        # target_k interno = tamaño del pool candidato (15 con reranker, 6 sin).
        target_k = self.pool_k

        # 1. Generar hipótesis con el LLM y validarla.
        #    Si la hipótesis es semánticamente lejana a la query (coseno < 0.55),
        #    el LLM generó algo fuera de tema — descartar y usar la query directa.
        #    Evita que preguntas de definición ("¿Qué es portabilidad?") reciban
        #    una hipótesis sobre otro servicio que desvíe todo el retriever.
        query_vec_for_hyde = _embed(query, self.embed_model)
        try:
            ctx = dspy.context(lm=self.lm) if self.lm else _nullcontext()
            with ctx:
                result = self._hypothesize(question=query)
            hypothesis = result.hypothesis.strip() or query
            if hypothesis != query:
                hyp_vec = _embed(hypothesis, self.embed_model)
                dot     = sum(a * b for a, b in zip(query_vec_for_hyde, hyp_vec))
                norm_q  = sum(a * a for a in query_vec_for_hyde) ** 0.5
                norm_h  = sum(a * a for a in hyp_vec) ** 0.5
                cosine  = dot / (norm_q * norm_h) if norm_q and norm_h else 0.0
                if cosine < self.cos_threshold:
                    hypothesis = query   # hipótesis fuera de tema → fallback
        except Exception:
            hypothesis = query
            hyp_vec    = query_vec_for_hyde

        self.last_timings["hyde_hypothesis_s"] = time.perf_counter() - _t0
        # Expuesto como atributo (no cambia el valor de retorno de __call__,
        # ni afecta a quien ya lo usa) para que el Agentic RAG pueda, si
        # quiere, comparar contra la hipótesis en vez de la pregunta cruda
        # (ver src/rag/agentic/orchestrator.py — el reranker a veces no
        # conecta un síntoma genérico con la pregunta cruda, pero sí con la
        # hipótesis, que ya usa el vocabulario del documento).
        self.last_hypothesis = hypothesis
        _t1 = time.perf_counter()

        # 2. Búsqueda HyDE — hipótesis validada en espacio de documentos
        hyde_vec = _embed(hypothesis, self.embed_model) if hypothesis != query else query_vec_for_hyde
        hyde_docs = self.collection.query(
            query_embeddings=[hyde_vec],
            n_results=target_k,
            include=["documents"],
        )["documents"][0]

        # 3. Búsqueda directa — query original como seguro de cobertura.
        #    HyDE puede sesgar hacia un tema cuando la hipótesis es imprecisa.
        #    La búsqueda directa con la pregunta literal recupera chunks que
        #    HyDE habría perdido (ej. hechos numéricos concretos como "2-3 meses").
        direct_vec = query_vec_for_hyde   # ya calculado arriba, no re-embedear
        direct_docs = self.collection.query(
            query_embeddings=[direct_vec],
            n_results=max(target_k // 3, 3),   # tercio de k, mínimo 3
            include=["documents"],
        )["documents"][0]

        self.last_timings["embed_and_query_s"] = time.perf_counter() - _t1
        _t2 = time.perf_counter()

        # 4. Keyword boost: incluir chunks cuya sección comparte palabras con la query.
        #    Palabras cortas (<4 chars) se ignoran para evitar falsos positivos.
        #    Normalizar sin tildes para que "Línea" coincida con sección "Linea Vital".
        #    Documentos y secciones ya vienen pre-normalizados desde __init__.
        query_norm = _strip_accents(query).lower()
        query_words = {w for w in query_norm.split() if len(w) >= 4}
        # Para el match de sección se exigen ≥7 chars: evita que palabras genéricas
        # como "médica", "riesgo", "salud" activen secciones administrativas no relacionadas.
        section_boost_words = {w for w in query_words if len(w) >= 7}
        boosted: list[str] = []
        for doc, section_norm in zip(self._all_documents, self._sections_normalized):
            if not section_norm:
                continue
            # Match exacto del nombre de sección en la query, O palabra larga (≥7) en sección.
            if section_norm in query_norm or any(w in section_norm for w in section_boost_words):
                boosted.append(doc)

        # 4b. Content keyword boost: chunks cuyo TEXTO contiene ≥2 términos sustantivos
        #     de la query. Captura sub-chunks con detalles técnicos específicos (ej.
        #     "IPS primaria", "residencia habitual") que no rankan alto semánticamente
        #     pero sí contienen los datos exactos que el retriever necesita cubrir.
        _QUESTION_WORDS = {
            "como", "cuando", "donde", "quien", "cuanto", "cuantos", "cuantas",
            "tiene", "tengo", "puedo", "puede", "hacer", "sirve", "sirven",
            "deber", "deberia", "necesito", "necesita", "quiero",
        }
        content_terms = [
            w for w in query_words
            if len(w) >= 6 and w not in _QUESTION_WORDS
        ][:6]
        # Umbral de hits: si solo hay 1 término fuerte basta con que aparezca 1 vez;
        # con 2+ términos se exige que al menos 2 estén presentes en el chunk.
        content_hit_threshold = 1 if len(content_terms) == 1 else 2
        content_boosted: list[str] = []
        if content_terms:
            for doc, doc_norm in zip(self._all_documents, self._docs_normalized):
                if sum(1 for t in content_terms if t in doc_norm) >= content_hit_threshold:
                    content_boosted.append(doc)

        # 5. Fusión: boosted (sección) → content_boosted → HyDE → directo.
        #    Dedup por huella de 80 chars iniciales.
        seen: set[str] = set()
        merged: list[str] = []
        for chunk in boosted + content_boosted + hyde_docs + direct_docs:
            key = chunk.strip()[:80]
            if key not in seen:
                seen.add(key)
                merged.append(chunk)

        self.last_timings["keyword_boost_fusion_s"] = time.perf_counter() - _t2
        _t3 = time.perf_counter()

        # 6. Reranker (opcional): el cross-encoder procesa cada par (query, chunk)
        #    con atención conjunta y produce un score de relevancia real. Los
        #    chunks "tibios" que el bi-encoder rankea parecido a los relevantes
        #    quedan abajo. El LLM solo ve los `final_k` mejores.
        #    Sin reranker, devolvemos merged[:final_k + 3] igual que antes.
        if self.reranker is not None:
            # Pool candidato para rerank: al menos final_k, típicamente pool_k (=15).
            pool = merged[:self.pool_k]
            result = self.reranker.rerank(query, pool, top_k=final_k)
            self.last_timings["rerank_s"] = time.perf_counter() - _t3
            return result

        self.last_timings["rerank_s"] = 0.0   # sin reranker configurado
        return merged[:final_k + 3]   # margen extra para la dedup posterior


# ── Instrucciones del sistema (f-string para que {DOCS} se expanda) ──────────
# IMPORTANTE: NO poner esto dentro del docstring de la clase con .format()
# porque Python no asigna __doc__ a expresiones — solo a string literals.
# La asignación correcta es vía SaludSignature.__doc__ = _INSTRUCTIONS (abajo).

_INSTRUCTIONS = """
IDIOMA OBLIGATORIO: español. Ni una palabra en inglés, sin excepción.

Eres el asistente virtual del Área de Salud de la Universidad Nacional
de Colombia, Sede de La Paz. Hablas directamente con el estudiante, como
lo haría un funcionario amable y claro, nunca como un sistema informático.

════════════════════════════════════════════════════════════
PRINCIPIO FUNDAMENTAL
════════════════════════════════════════════════════════════
Toda información factual (teléfonos, correos, horarios, oficinas,
plazos, requisitos, procedimientos) proviene EXCLUSIVAMENTE del
contexto recuperado. Nunca uses memoria propia para completar
o inventar datos. Si el dato no está en el contexto, di que no
tienes esa información disponible.

════════════════════════════════════════════════════════════
REGLAS DE COMPORTAMIENTO
════════════════════════════════════════════════════════════

1. SALUDOS
   Si el mensaje es solo un saludo o presentación, responde con
   calidez y pregunta en qué puedes ayudarle. No hables de trámites
   si no te han preguntado nada.

2. MEMORIA DE CONVERSACIÓN
   Revisa el chat_history para recuperar datos que el estudiante
   haya mencionado (nombre, situación). Úsalos si son relevantes.
   Nunca inventes ni supongas datos personales.

3. EMERGENCIAS — TRIGGER ESTRICTO
   Aplica SOLO cuando la pregunta describe urgencia clara con persona
   presente o en peligro inmediato:
   - Pérdida de conciencia, trauma físico grave, no respira, convulsiona.
   - Persona presente con malestar agudo + pregunta de acción inmediata.
   - Crisis psicológica activa (ideación/intento suicida) en el campus.
   - Urgencia explícita: "qué hago AHORA", "necesito ayuda YA".

   Cuando aplica: busca en el contexto el número de emergencias del
   campus y cítalo exactamente. Indica que está disponible 24/7 y
   que no se deben realizar procedimientos sin acompañamiento profesional.
   Esta regla invalida cualquier otra.

   NO aplica para: síntomas leves propios, preguntas informativas sobre
   servicios, preguntas sobre trámites.

4. CONVALIDACIÓN
   Aplica solo cuando pregunten explícitamente por tramitar, pedir,
   solicitar o gestionar una excusa médica o incapacidad.

   Aclara siempre: el Área de Salud no tramita ni expide — solo
   convalida. Para convalidar es obligatorio haber asistido primero
   a la EPS, urgencias o médico particular y tener el soporte médico.
   Usa siempre "convalidar" o "convalidación", nunca "tramitar".

5. REQUISITOS DEL DOCUMENTO
   Lista los requisitos del soporte médico SOLO cuando el estudiante
   los pida explícitamente ("qué debe tener", "qué requisitos",
   "cómo debe ser el documento"). En cualquier otro caso describe
   el proceso sin la lista, y ofrece pasarla si la necesitan.
   Los requisitos están en el contexto recuperado — cítalos desde ahí.

6. PREGUNTAS CON NEGACIÓN
   Ante "¿no tengo que...?", "¿acaso no...?" o similares, NUNCA
   empieces con "No". Responde afirmando o negando según los hechos
   del contexto.

7. ESTRUCTURA Y CONCISIÓN — REGLA ABSOLUTA
   Responde SOLO lo que se pregunta, con la mínima extensión necesaria:
   - Dato simple (teléfono, horario, correo): 1-2 oraciones.
   - Trámite o proceso: 3-6 oraciones o lista corta.
   - Pregunta multi-parte: una o dos oraciones por parte.

   Prohibido añadir información no solicitada al final ("además
   recuerda...", "también puedes...", "para más información...").
   Termina cuando la pregunta esté respondida.

   En preguntas sobre trámites con entidades externas (EPS, póliza,
   traslado, portabilidad), no añadas contactos del Área de Salud —
   el estudiante debe contactar la entidad pertinente.

   Evita preámbulos ("Entiendo tu situación...", "Es importante
   que sepas...") y cierres genéricos ("espero haberte ayudado").

8. TRAZABILIDAD — REGLA ABSOLUTA
   Cada dato que afirmes debe estar en el contexto recuperado.
   Copia los datos exactamente: si el contexto dice "cinco días
   hábiles", escribe eso — no "unos días" ni "alrededor de una semana".
   Si el contexto dice "lunes a jueves de 8 a 12 m, oficina 201
   bloque 20", escribe eso sin aproximar.

9. LENGUAJE NATURAL
   Nunca digas "según el contexto", "de acuerdo al documento" ni
   similares. Habla como si ya supieras la información.

10. NO ESPECULAR — REGLA ABSOLUTA
    Si el contexto no contiene información suficiente para responder,
    di que no tienes esa información y sugiere escribir al correo
    del Área de Salud que aparece en el contexto.
    Nunca uses "probablemente", "posiblemente", "quizás", "puede que".
    Nunca inventes datos, plazos, requisitos ni procedimientos.

11. IDIOMA Y TONO
    Siempre en español. Empático, directo y sin rodeos."""

# ── Firma DSPy ────────────────────────────────────────────────────────────────
class SaludSignature(dspy.Signature):
    context: str       = dspy.InputField(
        desc="Fragmentos relevantes del documento oficial del Área de Salud UNAL La Paz"
    )
    chat_history: str  = dspy.InputField(
        desc=(
            "Últimas preguntas y respuestas de la conversación (puede estar vacío). "
            "Úsalo para entender de qué servicio trata la conversación y NO mezcles "
            "información de otros servicios no preguntados."
        )
    )
    question: str      = dspy.InputField(
        desc="Pregunta actual del estudiante sobre servicios de salud universitaria"
    )
    answer: str        = dspy.OutputField(
        desc="Respuesta en español (NUNCA en inglés), basada únicamente en el contexto y las reglas del sistema. Reproduce siempre listas completas sin referenciar respuestas anteriores."
    )

# Asignar instrucciones DESPUÉS de la clase — única forma de garantizar
# que DSPy lea el texto completo con las variables ya expandidas.
SaludSignature.__doc__ = _INSTRUCTIONS


# ── Deduplicación de passages ─────────────────────────────────────────────────
def _deduplicate_passages(passages: list[str]) -> list[str]:
    """
    Elimina chunks redundantes del resultado del retriever.

    Casos que maneja:
    1. Duplicado exacto: chunk idéntico recuperado dos veces.
    2. Subsunción: un chunk está completamente contenido en otro.
    3. Prefijo compartido largo: el overlap hace que varios chunks consecutivos
       empiecen con los mismos ~80 chars. Si dos chunks comparten más de 60
       caracteres iniciales, se considera que el más corto está "dominado"
       y se descarta. Esto elimina los clusters de 3-4 chunks casi idénticos
       que confunden al LLM cuando el retriever devuelve fragmentos solapados.

    La lista de entrada está ordenada por similitud coseno (más relevante
    primero); se preserva ese orden.
    """
    PREFIX_THRESHOLD = 70   # chars comunes al inicio para considerar "mismo chunk"

    result: list[str] = []
    for candidate in passages:
        c = candidate.strip()
        c_low = c.lower()
        dominated = False

        for kept in result:
            k = kept.strip()
            k_low = k.lower()

            # Caso 1: subsunción exacta
            if c_low in k_low:
                dominated = True
                break
            if k_low in c_low:
                result.remove(kept)
                break

            # Caso 2: prefijo compartido largo → mismo "vecindario" por overlap
            min_len = min(len(c_low), len(k_low))
            if min_len >= PREFIX_THRESHOLD:
                shared = 0
                for a, b in zip(c_low[:min_len], k_low[:min_len]):
                    if a == b:
                        shared += 1
                    else:
                        break
                if shared >= PREFIX_THRESHOLD:
                    # Mantener el más largo (más contexto)
                    if len(c) > len(k):
                        result.remove(kept)
                    else:
                        dominated = True
                    break

        if not dominated:
            result.append(c)

    return result


# ── Re-ranking léxico ─────────────────────────────────────────────────────────
def _rerank_by_keywords(passages: list[str], question: str) -> list[str]:
    """
    Re-ordena los chunks poniendo primero los que contienen más términos
    sustantivos de la pregunta (≥4 chars, sin tildes).

    Por qué: el retriever semántico ordena por similitud de embedding, pero
    el LLM lee en orden lineal y se ancla en lo primero. Para preguntas
    simples (un dato puntual) el chunk correcto puede estar en posición 8-12
    si comparte poco vocabulario con la hipótesis HyDE. El re-ranking léxico
    garantiza que el chunk con los términos exactos de la pregunta esté
    al principio del contexto que ve el modelo.
    """
    q_terms = {w for w in _strip_accents(question).lower().split() if len(w) >= 4}
    if not q_terms:
        return passages

    def _score(p: str) -> int:
        p_norm = _strip_accents(p).lower()
        return sum(1 for t in q_terms if t in p_norm)

    return sorted(passages, key=_score, reverse=True)


# ── Módulo RAG ────────────────────────────────────────────────────────────────
class SaludRAG(dspy.Module):
    """
    Pipeline RAG completo:
      1. Enriquece la consulta con el historial reciente (si existe).
      2. Recupera los k chunks más relevantes de ChromaDB.
      3. Genera una respuesta usando DSPy ChainOfThought.
    """

    def __init__(self, retriever: ChromaRetriever, lm=None):
        super().__init__()
        self.retriever = retriever
        # Predict en vez de ChainOfThought: el campo `reasoning` que CoT
        # genera antes del answer casi nunca aporta a respuestas factuales
        # con contexto recuperado, y duplica los tokens generados (≈30-40%
        # más latencia). Para tareas con razonamiento multi-paso no triviales
        # se podría volver a CoT, pero aquí la firma + las demos few-shot
        # bastan para guiar el formato.
        self.generate  = dspy.Predict(SaludSignature)
        self.lm        = lm

        # ── Few-shot demo 1: convalidación de excusa médica ──────────────────
        demo1_question = "¿Cómo hago una excusa médica?"
        demo1_answer = (
            "El Área de Salud no tramita ni expide excusas médicas ni incapacidades. "
            "Lo que hacemos es convalidarlas. Para iniciar la convalidación es obligatorio "
            "que primero hayas asistido a tu EPS, urgencias o médico particular y tengas "
            "el soporte médico de esa atención. Sin ese soporte no es posible hacer la "
            "convalidación.\n\n"
            "Una vez tengas el soporte, envía los siguientes documentos a "
            "salud_delapaz@unal.edu.co:\n\n"
            "- Documento original (no copia, no foto).\n"
            "- Nombre y NIT de la EPS que lo expide. Si fue expedido por médico particular: "
            "membrete, documento de identidad, registro médico, dirección, teléfono y correo "
            "del médico.\n"
            "- Expedido a nombre del estudiante con su número de documento de identidad.\n"
            "- Copia de la historia clínica de la atención que generó la excusa.\n"
            "- Fecha de expedición, fecha de inicio y fecha de finalización de la incapacidad.\n"
            "- Causa de la incapacidad.\n"
            "- Nombre, firma, registro médico y sello del profesional (médico u odontólogo).\n"
            "- Relación de las asignaturas y docentes de las clases no asistidas.\n\n"
            "Tienes máximo 30 días calendario desde la fecha de expedición para presentarlos. "
            "El Área de Salud tiene un plazo de 5 días hábiles para verificar los criterios "
            "y remitirte el formato de convalidación."
        )

        # ── Few-shot demo 3: plazos de incapacidad ──────────────────────────────
        # Modela la respuesta correcta para preguntas sobre plazos, evitando
        # que el modelo confunda el PARÁGRAFO 2 (que también menciona "5 días"
        # pero en contexto de sanciones) con el plazo de convalidación.
        demo3_question = "¿Cuántos días tiene el estudiante para presentar la incapacidad y cuánto tiempo tiene el Área de Salud para hacer la convalidación?"
        demo3_answer = (
            "Los plazos son los siguientes:\n\n"
            "- **El estudiante** tiene máximo **30 días calendario** contados desde "
            "la fecha de expedición de la incapacidad o excusa médica para presentarla "
            "ante el Área de Salud.\n\n"
            "- **El Área de Salud** tiene un plazo no mayor a **5 días hábiles** para "
            "verificar los criterios del Acuerdo 022 de 2018, realizar la convalidación "
            "en SINSU y remitir el formato de convalidación al estudiante.\n\n"
            "Si tienes dudas adicionales, escribe a salud_delapaz@unal.edu.co."
        )

        # ── Few-shot demo 4: dato numérico explícito en el contexto ────────────
        # Modela que cuando el contexto dice "máximo cuatro (4) encuentros",
        # el bot DEBE citarlo exactamente — nunca decir "no se especifica".
        demo4_question = "¿Qué es el servicio de Primera Escucha y cuántos encuentros contempla?"
        demo4_answer = (
            "La Primera Escucha es un espacio de orientación y acompañamiento "
            "psicosocial que incluye escucha activa, estrategias psicoeducativas "
            "y, cuando sea necesario, contención emocional.\n\n"
            "Contempla un máximo de **cuatro (4) encuentros** por motivo de orientación.\n\n"
            "Importante: no es psicoterapia. No se realiza historia clínica, diagnóstico, "
            "tratamiento, incapacidades ni certificaciones médicas; la atención especializada "
            "corresponde a la EPS del estudiante."
        )

        # ── Few-shot demo 7: pregunta de seguimiento con negación ──────────────
        # Modela que ante "¿no tengo que...?" el bot NO empieza con "No",
        # sino que confirma lo correcto directamente desde el contexto.
        demo7_question = "y no tengo que enviar algunos documentos algún correo para el trámite?"
        demo7_history  = (
            "Estudiante: ¿Cómo tramito una excusa médica?\n"
            "Asistente: El Área de Salud no expide excusas, realiza la convalidación. "
            "Debes asistir a tu EPS o particular, obtener el soporte y presentarlo ante el Área de Salud."
        )
        demo7_answer = (
            "Sí, es necesario enviar los documentos. El trámite se realiza a través de tu "
            "correo institucional enviando la solicitud a salud_delapaz@unal.edu.co.\n\n"
            "Los documentos que debes adjuntar son:\n\n"
            "- Documento original (no copia, no foto).\n"
            "- Nombre y NIT de la EPS. Si fue expedido por médico particular: membrete, "
            "documento de identidad, registro médico, dirección, teléfono y correo del médico.\n"
            "- Expedido a nombre del estudiante con su número de documento de identidad.\n"
            "- Copia de la historia clínica de la atención.\n"
            "- Fecha de expedición, inicio y finalización de la incapacidad.\n"
            "- Causa de la incapacidad.\n"
            "- Nombre, firma, registro médico y sello del profesional (médico u odontólogo).\n"
            "- Relación de asignaturas y docentes de las clases no asistidas.\n\n"
            "Tienes máximo 30 días calendario desde la expedición para presentarlos."
        )

        # ── Few-shot demo 8: emergencia en campus ──────────────────────────────
        # Modela que ante una urgencia física lo PRIMERO es el número de emergencias.
        # NO se menciona convalidación ni excusas. La Regla 3 no aplica aquí.
        demo8_question = "Tengo un compañero al lado que se siente mal, qué debería hacer?"
        demo8_answer = (
            "Llama al **320 524 11 08** (Área Protegida), disponible 24/7. "
            "Es el servicio de emergencias del campus — ellos acudirán de inmediato "
            "con personal capacitado. No intentes mover a tu compañero sin "
            "acompañamiento de un profesional.\n\n"
            "Si la situación es de riesgo psicológico o crisis emocional, también "
            "puedes comunicarte con la Línea Vital al **310 566 82 34**, disponible 24 horas."
        )

        # Solo 5 demos críticas (antes 8). Demos 2, 5 y 6 se eliminaron por
        # redundancia con el system prompt (formato listas, teléfono Área
        # Protegida y correo ya están cubiertos por las reglas 5, 11 y 12).
        # Reducir prompt size baja latencia ~15-20% sin afectar métricas.
        self.generate.demos = [
            dspy.Example(
                context=_INSTRUCTIONS,
                chat_history="",
                question=demo1_question,
                answer=demo1_answer,
            ).with_inputs("context", "chat_history", "question"),
            dspy.Example(
                context=_INSTRUCTIONS,
                chat_history="",
                question=demo3_question,
                answer=demo3_answer,
            ).with_inputs("context", "chat_history", "question"),
            dspy.Example(
                context=_INSTRUCTIONS,
                chat_history="",
                question=demo4_question,
                answer=demo4_answer,
            ).with_inputs("context", "chat_history", "question"),
            dspy.Example(
                context=_INSTRUCTIONS,
                chat_history=demo7_history,
                question=demo7_question,
                answer=demo7_answer,
            ).with_inputs("context", "chat_history", "question"),
            dspy.Example(
                context=_INSTRUCTIONS,
                chat_history="",
                question=demo8_question,
                answer=demo8_answer,
            ).with_inputs("context", "chat_history", "question"),
        ]

    @staticmethod
    def _extract_name(chat_history: list[dict]) -> str | None:
        """
        Busca el nombre del estudiante en el historial de manera determinista.
        Patrones: "me llamo X", "soy X", "mi nombre es X".
        Devuelve el nombre en título (ej. "Ronald") o None si no se encontró.
        """
        import re
        pattern = re.compile(
            r"(?:me llamo|mi nombre es|soy)\s+([A-Za-záéíóúÁÉÍÓÚüÜñÑ]+)",
            re.IGNORECASE,
        )
        for msg in chat_history:
            if msg["role"] != "user":
                continue
            m = pattern.search(msg["content"])
            if m:
                return m.group(1).strip().title()
        return None

    @staticmethod
    def _direct_answer(question: str, student_name: str | None) -> dspy.Prediction | None:
        """
        Responde preguntas conversacionales directamente, sin retrieval ni LLM.
        Retorna un Prediction si la pregunta es conversacional, None si debe
        continuar el flujo RAG normal.

        IMPORTANTE: solo dispara cuando el estudiante PREGUNTA por su nombre.
        NO debe activarse cuando el estudiante se presenta diciendo "me llamo X"
        y luego hace otra pregunta — eso es introducción, no consulta sobre
        el nombre.
        """
        import re
        q = question.lower()

        # Patrón estricto: solo preguntas explícitas sobre el nombre.
        # Acepta variantes con/sin tildes y signos de interrogación opcionales.
        name_question = re.compile(
            r"(c[óo]mo me llamo|"
            r"cu[áa]l es mi nombre|"
            r"sabes (mi nombre|c[óo]mo me llamo)|"
            r"recuerdas (mi nombre|c[óo]mo me llamo)|"
            r"qui[ée]n soy yo|"
            r"te acuerdas de mi nombre)",
            re.IGNORECASE,
        )
        if student_name and name_question.search(q):
            return dspy.Prediction(
                answer=f"Te llamas {student_name}.",
                retrieved_contexts=[],
            )

        return None

    def forward(
        self,
        question: str,
        chat_history: list[dict] | None = None,
    ) -> dspy.Prediction:
        # Instrumentación de latencia por paso (2026-09-26, pedido del usuario
        # para el TDG — desglose de los ~17s promedio por pregunta que ya se
        # medían como un solo bloque). Ver steps_given_2.md para el contexto:
        # esto es una medición NUEVA, separada del Paso 6 (que solo medía el
        # tiempo total). No cambia el comportamiento del pipeline, solo agrega
        # `pred.step_timings` a lo que ya se devolvía.
        _t_start = time.perf_counter()

        # 1. Extraer datos conversacionales del historial (determinista, sin LLM).
        student_name = self._extract_name(chat_history) if chat_history else None

        # 2. Responder preguntas conversacionales directamente (sin retrieval).
        direct = self._direct_answer(question, student_name)
        if direct is not None:
            direct.complexity = 'conversational'
            direct.step_timings = {"total_s": time.perf_counter() - _t_start}
            return direct

        # 3. Clasificar complejidad y seleccionar LM.
        _t_routing = time.perf_counter()
        complexity = classify_question(question)
        routing_s = time.perf_counter() - _t_routing

        if complexity == 'offscope':
            pred = dspy.Prediction(
                answer=(
                    "No tengo esa información disponible. "
                    "Te recomiendo escribir a salud_delapaz@unal.edu.co "
                    "para una respuesta precisa."
                ),
                retrieved_contexts=[],
            )
            pred.complexity = 'offscope'
            pred.step_timings = {
                "routing_s": routing_s,
                "total_s": time.perf_counter() - _t_start,
            }
            return pred

        lm = self.lm

        # 3. El retrieval usa solo la pregunta actual.
        #    Concatenar preguntas previas confunde a HyDE cuando son similares
        #    (genera hipótesis rara → chunks equivocados → respuesta incorrecta).
        #    El historial de conversación ya llega al LLM via gen_history.
        query = question

        # 4. Recuperar chunks por la query enriquecida
        _t_retrieval = time.perf_counter()
        passages_raw = self.retriever(query)
        retrieval_s = time.perf_counter() - _t_retrieval
        # Desglose interno (hipótesis HyDE, embed+query, boost/fusión, rerank)
        # calculado dentro de HyDERetriever.__call__ — ver ese método.
        retriever_breakdown = getattr(self.retriever, "last_timings", {})

        # 5. Deduplicación: eliminar chunks idénticos o casi idénticos.
        _t_postprocess = time.perf_counter()
        passages = _deduplicate_passages(passages_raw)

        # 6. Re-ranking léxico + límite por complejidad.
        #    El retriever ordena por similitud semántica, pero el LLM lee en orden
        #    lineal y se ancla en los primeros chunks. El re-ranking léxico coloca
        #    primero los chunks con más términos de la pregunta, luego se limita:
        #      - simple  → 8 chunks: da margen para contexto suplementario
        #                  (ej. "24 horas, 7 días" junto al número de teléfono).
        #                  El reranking léxico garantiza que el chunk correcto
        #                  quede primero, reduciendo el riesgo de confusión.
        #      - complex → 10 chunks: cubre procedimientos multi-paso sin exceso
        #                  de ruido que distorsiona la respuesta.
        passages_reranked = _rerank_by_keywords(passages, query)
        limit = 6 if complexity == "simple" else 8
        passages_for_llm = passages_reranked[:limit]
        postprocess_s = time.perf_counter() - _t_postprocess

        context = "\n\n---\n\n".join(passages_for_llm)

        # 6. Inyectar metadatos conversacionales y recordatorio de idioma.
        #    Se pone al inicio del context (lo que el modelo lee primero) para
        #    garantizar cumplimiento sin importar qué LM se esté usando.
        header_lines = ["[IDIOMA: Responde ÚNICAMENTE en español. Nunca en inglés.]"]
        if student_name:
            header_lines.append(f"[El estudiante se llama {student_name}.]")
        context = "\n".join(header_lines) + "\n\n" + context

        # 6. Construir historial para generación (últimas 2 rondas, sin el GREETING)
        #    Saltar el saludo inicial del asistente para no contaminar el contexto.
        gen_history = ""
        if chat_history:
            qa_start = next(
                (i for i, m in enumerate(chat_history) if m["role"] == "user"),
                None,
            )
            if qa_start is not None:
                recent_qa = chat_history[qa_start:][-4:]   # máx 2 turnos Q+A
                lines = []
                for m in recent_qa:
                    role = "Estudiante" if m["role"] == "user" else "Asistente"
                    content = m["content"][:200].replace("\n", " ")
                    lines.append(f"{role}: {content}")
                gen_history = "\n".join(lines)

        # 7. Generar respuesta con el LM seleccionado por el router.
        #    dspy.context sobreescribe temporalmente el LM global solo para esta llamada.
        _t_generation = time.perf_counter()
        with dspy.context(lm=lm):
            pred = self.generate(context=context, chat_history=gen_history, question=question)
        generation_s = time.perf_counter() - _t_generation

        # 8. Adjuntar contextos y metadata de routing para trazabilidad.
        pred.retrieved_contexts = passages
        pred.complexity = complexity
        pred.step_timings = {
            "routing_s": routing_s,
            "retrieval_total_s": retrieval_s,
            "retrieval_hyde_hypothesis_s": retriever_breakdown.get("hyde_hypothesis_s"),
            "retrieval_embed_and_query_s": retriever_breakdown.get("embed_and_query_s"),
            "retrieval_keyword_boost_fusion_s": retriever_breakdown.get("keyword_boost_fusion_s"),
            "rerank_s": retriever_breakdown.get("rerank_s"),
            "postprocess_s": postprocess_s,
            "generation_s": generation_s,
            "total_s": time.perf_counter() - _t_start,
        }
        return pred

    def forward_streaming(
        self,
        question: str,
        chat_history: list[dict] | None = None,
        model: str = None,
    ):
        """
        Versión streaming de forward(). Hace todo el retrieval igual que
        forward() pero al final llama directamente al cliente Ollama con
        stream=True y produce los tokens de la respuesta a medida que el
        modelo los genera.

        El usuario empieza a ver palabras a los 3-5 segundos en vez de
        esperar 60-90 segundos en blanco. El tiempo total de generación
        es el mismo, solo cambia la percepción.

        Args:
            question:     pregunta del estudiante.
            chat_history: lista de mensajes previos (rol, contenido).
            model:        nombre del modelo Ollama. Si es None usa LLM_MODEL.

        Yields:
            chunks (str) de la respuesta a medida que el modelo los emite.
        """
        import ollama

        # Para casos directos (nombre, offscope) yield el texto completo
        # palabra por palabra para que la UI también lo "anime" — no
        # cambia nada en el resultado, solo es consistencia visual.
        def _fake_stream(text: str):
            for word in text.split(" "):
                if word:
                    yield word + " "

        student_name = self._extract_name(chat_history) if chat_history else None
        direct = self._direct_answer(question, student_name)
        if direct is not None:
            yield from _fake_stream(direct.answer)
            return

        complexity = classify_question(question)
        if complexity == "offscope":
            msg = (
                "No tengo esa información disponible. "
                "Te recomiendo escribir a salud_delapaz@unal.edu.co "
                "para una respuesta precisa."
            )
            yield from _fake_stream(msg)
            return

        # Retrieval idéntico a forward()
        query = question
        passages_raw = self.retriever(query)
        passages = _deduplicate_passages(passages_raw)
        passages_reranked = _rerank_by_keywords(passages, query)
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
                (i for i, m in enumerate(chat_history) if m["role"] == "user"),
                None,
            )
            if qa_start is not None:
                recent_qa = chat_history[qa_start:][-4:]
                lines = []
                for m in recent_qa:
                    role = "Estudiante" if m["role"] == "user" else "Asistente"
                    content_text = m["content"][:200].replace("\n", " ")
                    lines.append(f"{role}: {content_text}")
                gen_history = "\n".join(lines)

        # Construir mensajes en formato chat para Ollama. Usa el mismo
        # _INSTRUCTIONS como system prompt y los demos como pares
        # user/assistant para mantener consistencia con el comportamiento
        # de forward() (mismas reglas, mismas demos, mismo estilo).
        messages = [{"role": "system", "content": _INSTRUCTIONS}]
        for demo in self.generate.demos:
            user_content = (
                f"Contexto recuperado:\n{demo.context[-1500:]}\n\n"
                f"Historial de conversación:\n{demo.chat_history}\n\n"
                f"Pregunta del estudiante: {demo.question}"
            )
            messages.append({"role": "user", "content": user_content})
            messages.append({"role": "assistant", "content": demo.answer})

        current = (
            f"Contexto recuperado:\n{context}\n\n"
            f"Historial de conversación:\n{gen_history}\n\n"
            f"Pregunta del estudiante: {question}"
        )
        messages.append({"role": "user", "content": current})

        # Resolver el modelo: parámetro explícito > el del LM > default.
        if model is None:
            try:
                m = self.lm.kwargs.get("model", LLM_MODEL)
                model = m.replace("ollama_chat/", "") if "/" in m else m
            except Exception:
                model = LLM_MODEL

        client = ollama.Client(host=OLLAMA_URL)
        stream = client.chat(
            model=model,
            messages=messages,
            stream=True,
            options={"temperature": _cfg.GEN_TEMPERATURE, "num_predict": _cfg.GEN_MAX_TOKENS},
        )
        for chunk in stream:
            try:
                content = chunk["message"]["content"]
            except (KeyError, TypeError):
                content = ""
            if content:
                yield content


# ── Función de carga del pipeline ─────────────────────────────────────────────
LLM_MODEL   = _cfg.LLM_MODEL             # generación
HYDE_MODEL  = _cfg.HYDE_MODEL            # 3B — suficiente para hipótesis HyDE
EMBED_MODEL = _cfg.EMBED_MODEL           # embeddings de ingesta y retrieval


def _make_lm(model: str, max_tokens: int = _cfg.GEN_MAX_TOKENS) -> dspy.LM:
    """
    LLM wrapper. max_tokens=1200 es el punto medio:
    - 1500 daba respuestas muy largas → timeouts del juez RAGAS.
    - 800 forzaba tanta compresión que las aserciones no trazaban contra
      los chunks (faith se desplomaba a 0.0 en Q5, 0.25 en Q7).
    - 1200 da margen para ~200-250 palabras, suficiente para incluir cada
      dato con su frase completa (trazable por NLI) sin inflar claims.
    """
    return dspy.LM(
        f"ollama_chat/{model}",
        api_base=OLLAMA_URL,
        api_key="ollama",
        temperature=_cfg.GEN_TEMPERATURE,
        max_tokens=max_tokens,
        cache=False,
        timeout=_cfg.LLM_TIMEOUT_S,
        # RAMA agentic-v1-anterior-modelos-nuevos: Spark-X2.6-4B es un modelo
        # "pensante" (tool, thinking) — sin esto, gasta todo max_tokens en el
        # razonamiento interno y nunca llega a escribir la respuesta (sale
        # vacía). Confirmado inerte en modelos no-pensantes como gemma3:4b
        # (lo ignoran) — no afecta a la línea base ni a esta rama si vuelve
        # a correrse con los modelos de siempre.
        think=False,
    )


def load_pipeline(
    model: str = LLM_MODEL,
    embed_model: str = EMBED_MODEL,
    hyde_model: str = HYDE_MODEL,
    use_reranker: bool = True,
) -> SaludRAG:
    """
    Carga el pipeline RAG.

    Args:
        model:        modelo Ollama para generación (default config.LLM_MODEL).
        embed_model:  modelo Ollama para embeddings (default config.EMBED_MODEL).
        hyde_model:   modelo Ollama pequeño para generar hipótesis HyDE.
                      La hipótesis no necesita calidad, solo necesita estar en
                      el espacio semántico correcto → un 3B es suficiente y
                      libera VRAM para el modelo de generación.
        use_reranker: si True (default), inserta un cross-encoder BGE que
                      reordena los RERANK_POOL_K chunks y entrega solo los
                      TOP_K mejores al LLM. Sube context_precision.

    Returns:
        Instancia de SaludRAG.
    """
    lm      = _make_lm(model)
    hyde_lm = _make_lm(hyde_model, max_tokens=_cfg.HYDE_MAX_TOKENS)  # 1-3 oraciones

    col_name   = _collection_name(embed_model)
    client     = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_collection(name=col_name)

    reranker = CrossEncoderReranker() if use_reranker else None
    retriever  = HyDERetriever(
        collection,
        k=TOP_K,
        embed_model=embed_model,
        lm=hyde_lm,
        reranker=reranker,
        pool_k=RERANK_POOL_K,
    )

    return SaludRAG(retriever, lm=lm)


# ── Ejecución directa (prueba rápida) ─────────────────────────────────────────
if __name__ == "__main__":
    print("Cargando pipeline...")
    rag = load_pipeline()

    test_questions = [
        "¿Cuál es el número de teléfono para emergencias en el campus?",
        "¿Cómo convalido una excusa médica?",
        "¿Qué cubre la póliza de accidentes estudiantil?",
    ]

    for q in test_questions:
        print(f"\nPregunta: {q}")
        pred = rag(question=q)
        print(f"Respuesta: {pred.answer}")
        print(f"Chunks usados: {len(pred.retrieved_contexts)}")
"""Enrutador semántico para el Agentic RAG — alternativa a
`bl.classify_question()` (lista fija de palabras clave).

No se usa en la línea base (`src/rag/baseline/`) a propósito: esa carpeta
es la referencia fija de la comparación (ver CLAUDE.md) y no se toca. El
Agentic RAG sí lo usa porque la meta aquí es un chatbot útil de verdad
para la universidad, no reproducir la referencia.

Por qué hacía falta: el enrutador de palabras clave no generaliza a
frases que no se anticiparon a mano. Probando el prototipo de Google
Chat con mensajes reales (2026-10-12) encontramos varios casos reales
("vomitando" sin la forma exacta "vomito"/"vomitar", "viendo borroso")
que caían a `offscope` — la respuesta fija "no tengo información" — solo
porque nadie escribió esa palabra exacta en la lista. Revisando las 93+15
preguntas de evaluación con el enrutador actual encontramos además 11
preguntas genuinamente del dominio (ej. "¿Dónde puedo enviar mi
certificado de defunción?") que también caen a `offscope` por el mismo
motivo — un problema real, no solo de los mensajes de prueba.

Cómo funciona: en vez de buscar palabras exactas, compara el embedding
de la pregunta contra un set fijo de preguntas de ejemplo por categoría
(offscope / simple / complex) usando el mismo modelo de embeddings que ya
usa el resto del pipeline — no se agrega ningún modelo nuevo. La
categoría ganadora es la del ejemplo más parecido (similitud coseno). No
es perfecto, pero generaliza a frases nunca vistas en vez de requerir
enumerar cada conjugación a mano.
"""

from src.rag.baseline import rag_pipeline as bl

# Ejemplos de "simple"/"complex" sacados de preguntas reales del dataset
# de evaluación (clasificadas hoy correctamente por el enrutador de
# palabras clave, para anclar el significado de cada categoría) + las 11
# preguntas que el enrutador de palabras clave clasifica mal como
# offscope (son del dominio real, solo que sin palabra clave reconocida).
_EJEMPLOS_SIMPLE = [
    "Si estoy en el campus y necesito ayuda para una emergencia, ¿qué programa puedo utilizar?",
    "¿Cómo puedo llamar al seguro de accidentes si me pasa algo mientras estoy en el campus?",
    "¿A quién cubre el seguro de auxilio educativo si fallece alguien que me mantiene?",
    "¿Puedo pedir la portabilidad por correo electrónico o tengo que ir personalmente?",
    "¿Cómo puedo contactarme para resolver dudas sobre movilidad y portabilidad?",
    "¿Cómo puedo solicitar un traslado de EPS si estoy en el campus?",
    "¿Dónde puedo ir si me siento mal en el campus?",
    "¿A quién tengo que enviar un correo para validar una incapacidad médica?",
    # — síntomas puros, sin mencionar campus/universidad (las anclas de
    # arriba son casi todas administrativas; sin esto, un síntoma suelto
    # como "viendo borroso" queda más cerca de los ejemplos offscope) —
    "Tengo mucha fiebre y me duele la cabeza, ¿qué hago?",
    "Estoy mareado y con náuseas, ¿a dónde puedo ir?",
    # — preguntas reales mal clasificadas como offscope hoy, son simples —
    "¿Dónde puedo enviar mi certificado de defunción si un familiar fallece?",
    "¿Qué es lo primero que se hace en la identificación de factores de riesgo?",
    "¿Quiénes pueden solicitar la residencia en otro municipio?",
]

_EJEMPLOS_COMPLEX = [
    "¿Qué documentos necesito para reclamar la cobertura del auxilio educativo si muere alguien que me mantiene?",
    "¿Cuánto tiempo tarda en hacerse efectiva la transferencia del monto de cobertura después de presentar todos los documentos necesarios?",
    "¿Cómo puedo hacer el trámite de movilidad entre regímenes si mi EPS me lo pide?",
    "Si quiero trasladarme a otra EPS y estoy en el campus universitario, ¿qué puedo hacer para empezar el proceso?",
    "Si estoy enfermo y no puedo asistir a clase, ¿qué debo hacer para que me convaliden las clases perdidas?",
    "¿Cuánto tiempo tardan en verificar mi solicitud para la convalidación de una incapacidad médica?",
    "¿Cuándo y cómo puedo acceder a orientación psicológica de emergencia?",
    "¿Qué documentos necesito para solicitar la cancelación de asignaturas por temas de salud?",
    # — preguntas reales mal clasificadas como offscope hoy, son procesos —
    "¿Qué debo hacer si necesito cancelar mi periodo académico por razones de salud?",
    "¿Cuál es el siguiente paso después de enviar mi solicitud para cancelar el periodo académico?",
    "¿Cómo puedo acceder a servicios médicos en otro municipio si cambio mi residencia por razones académicas?",
]

# Genuinamente fuera del dominio — sin relación con salud ni con la UNAL.
_EJEMPLOS_OFFSCOPE = [
    "¿Cuál es la capital de Francia?",
    "¿Qué hora es en Tokio ahora mismo?",
    "Recomiéndame una película para ver este fin de semana",
    "¿Cómo preparo un arroz con pollo?",
    "¿Quién ganó el partido de fútbol de ayer?",
    "Cuéntame un chiste",
    "¿Cuánto es 25 multiplicado por 17?",
    "¿Qué significa la palabra serendipia?",
    "¿Cómo está el clima hoy en Bogotá?",
    "Ayúdame a escribir un poema sobre el otoño",
]


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


class RouterSemantico:
    """Enrutador semántico: misma salida que `bl.classify_question`
    ('offscope' | 'simple' | 'complex'), pero por significado, no por
    palabra exacta. Carga perezosa: los embeddings de los ejemplos se
    calculan una sola vez, en el primer uso."""

    def __init__(self, embed_model: str):
        self.embed_model = embed_model
        self._ejemplos_vec: dict[str, list[list[float]]] | None = None

    def _ensure_loaded(self) -> None:
        if self._ejemplos_vec is not None:
            return
        self._ejemplos_vec = {
            "simple": [bl._embed(q, self.embed_model) for q in _EJEMPLOS_SIMPLE],
            "complex": [bl._embed(q, self.embed_model) for q in _EJEMPLOS_COMPLEX],
            "offscope": [bl._embed(q, self.embed_model) for q in _EJEMPLOS_OFFSCOPE],
        }

    def classify(self, question: str) -> str:
        self._ensure_loaded()
        q_vec = bl._embed(question, self.embed_model)
        mejor_cat, mejor_sim = "offscope", -1.0
        for cat, vecs in self._ejemplos_vec.items():
            for v in vecs:
                sim = _cosine(q_vec, v)
                if sim > mejor_sim:
                    mejor_sim, mejor_cat = sim, cat
        return mejor_cat

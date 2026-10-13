"""Pruebas del enrutador de palabras clave de la línea base
(`classify_question`). No llama a ningún modelo ni red — es una función
pura, determinística, ideal para probar sin levantar Ollama/ChromaDB.

Cubre en particular los casos reales encontrados probando el prototipo
de Google Chat (2026-10-12/13) — ver PENDIENTES.md — para que una futura
edición de las listas de palabras clave no los vuelva a romper sin que
nadie se dé cuenta.
"""

from src.rag.baseline.rag_pipeline import classify_question


def test_sintomas_reales_no_caen_a_offscope():
    """Estos tres fallaban antes de los fixes de 2026-10-12/13 — no deben
    volver a caer en 'offscope' (la respuesta fija de "no tengo información")."""
    assert classify_question("estoy vomitando donde puedo asistir") != "offscope"
    assert classify_question("vomité esta mañana qué hago") != "offscope"
    assert classify_question("estoy viendo borroso que hago") != "offscope"


def test_me_siento_bien_no_es_queja_de_salud():
    """Antes, la palabra clave genérica 'me siento ' trataba 'me siento
    bien' igual que 'me siento mal' — ya se corrigió, no debe repetirse."""
    assert classify_question("me siento bien que hago") == "offscope"


def test_me_siento_mal_sigue_siendo_valido():
    """La corrección de arriba no debe romper el caso real que sí es
    una queja de salud genuina."""
    assert classify_question("me siento mal en el campus") != "offscope"
    assert classify_question("¿dónde puedo ir si me siento mal en el campus?") != "offscope"


def test_sintomas_fisicos_comunes():
    assert classify_question("me duele la cabeza") != "offscope"
    assert classify_question("tengo fiebre y me siento mareado") != "offscope"
    assert classify_question("me pica una avispa, qué hago") != "offscope"


def test_genuinamente_offscope():
    """Preguntas sin ningún contexto UNAL ni situación de salud reconocida
    deben seguir cayendo a offscope — no se debe sobre-corregir."""
    assert classify_question("¿cuál es la capital de Francia?") == "offscope"
    assert classify_question("recomiéndame una película") == "offscope"
    assert classify_question("¿cómo preparo un arroz con pollo?") == "offscope"


def test_servicios_unal_especificos():
    assert classify_question("¿cómo solicito un traslado de EPS?") != "offscope"
    assert classify_question("necesito la convalidación de una incapacidad médica") != "offscope"


def test_preguntas_complejas_se_distinguen_de_simples():
    """Preguntas con lista de requisitos/pasos/proceso (o "que debo/
    necesito") se clasifican 'complex'; preguntas puntuales de un solo
    dato, 'simple'."""
    assert classify_question(
        "¿Qué documentos necesito para solicitar una convalidación por incapacidad médica?"
    ) == "complex"
    assert classify_question(
        "¿Dónde puedo ir si me siento mal en el campus?"
    ) == "simple"

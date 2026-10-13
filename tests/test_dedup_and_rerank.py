"""Pruebas de los helpers de post-procesamiento de la línea base:
`_deduplicate_passages` y `_rerank_by_keywords`. Funciones puras, sin
red ni modelos — solo manipulación de texto.
"""

from src.rag.baseline.rag_pipeline import _deduplicate_passages, _rerank_by_keywords


def test_dedup_quita_duplicado_exacto():
    chunks = ["Hola mundo", "Hola mundo", "Otra cosa distinta"]
    result = _deduplicate_passages(chunks)
    assert result == ["Hola mundo", "Otra cosa distinta"]


def test_dedup_quita_subsuncion():
    """Un chunk completamente contenido en otro se descarta, se queda el largo."""
    corto = "Área protegida"
    largo = "Área protegida: se activa llamando al 320 524 11 08, disponible 24/7."
    result = _deduplicate_passages([largo, corto])
    assert result == [largo]

    result2 = _deduplicate_passages([corto, largo])
    assert result2 == [largo]


def test_dedup_prefijo_compartido_largo_se_queda_con_el_mas_largo():
    base = "x" * 80
    chunk_corto = base + " resto corto"
    chunk_largo = base + " resto mucho más largo con más información todavía"
    result = _deduplicate_passages([chunk_corto, chunk_largo])
    assert len(result) == 1
    assert result[0] == chunk_largo


def test_dedup_preserva_orden_de_los_no_duplicados():
    chunks = ["primero sin relación", "segundo totalmente distinto", "tercero también distinto"]
    assert _deduplicate_passages(chunks) == chunks


def test_dedup_lista_vacia():
    assert _deduplicate_passages([]) == []


def test_rerank_prioriza_chunk_con_mas_terminos_de_la_pregunta():
    pregunta = "¿Cómo solicito la convalidación de una incapacidad médica?"
    chunks = [
        "Texto sin relación con nada de esto en absoluto",
        "La convalidación de la incapacidad médica se solicita por correo institucional",
    ]
    result = _rerank_by_keywords(chunks, pregunta)
    assert result[0] == chunks[1]


def test_rerank_sin_terminos_relevantes_no_cambia_el_orden():
    """Si la pregunta no tiene palabras de ≥4 letras, se devuelve tal cual."""
    chunks = ["a", "b", "c"]
    assert _rerank_by_keywords(chunks, "sí no") == chunks

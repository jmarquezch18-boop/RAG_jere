"""Pruebas de `RouterSemantico` (src/rag/agentic/router.py). No llama a
Ollama de verdad — se simula `_embed` con `monkeypatch` para probar la
lógica de decisión (similitud coseno + categoría más cercana) de forma
aislada, rápida y sin depender de que el servidor esté corriendo.

No prueba la calidad semántica real de los embeddings (eso solo se
puede verificar con Ollama levantado, ver las pruebas manuales en
PENDIENTES.md) — prueba que el MECANISMO (comparar contra ejemplos por
categoría y quedarse con el más parecido) funciona como se espera.
"""

import pytest

from src.rag.agentic import router as router_mod
from src.rag.agentic.router import (
    RouterSemantico,
    _cosine,
    _EJEMPLOS_SIMPLE,
    _EJEMPLOS_COMPLEX,
    _EJEMPLOS_OFFSCOPE,
)


def test_cosine_vectores_identicos():
    assert _cosine([1, 0, 0], [1, 0, 0]) == pytest.approx(1.0)


def test_cosine_vectores_ortogonales():
    assert _cosine([1, 0], [0, 1]) == pytest.approx(0.0)


def test_cosine_vector_cero_no_lanza_excepcion():
    assert _cosine([0, 0], [1, 1]) == 0.0


def _fake_embed_factory(vector_para_la_pregunta):
    """_embed falso: cada ejemplo de ancla recibe un vector "base"
    distinto por categoría; el texto que no es ninguna ancla (la
    pregunta real que se está probando) recibe el vector que el test
    quiera controlar."""

    def fake_embed(text, model):
        if text in _EJEMPLOS_SIMPLE:
            return [1.0, 0.0, 0.0]
        if text in _EJEMPLOS_COMPLEX:
            return [0.0, 1.0, 0.0]
        if text in _EJEMPLOS_OFFSCOPE:
            return [0.0, 0.0, 1.0]
        return vector_para_la_pregunta

    return fake_embed


def test_router_elige_simple_cuando_esta_mas_cerca(monkeypatch):
    monkeypatch.setattr(router_mod.bl, "_embed", _fake_embed_factory([0.9, 0.1, 0.1]))
    r = RouterSemantico("modelo-falso")
    assert r.classify("pregunta de prueba") == "simple"


def test_router_elige_complex_cuando_esta_mas_cerca(monkeypatch):
    monkeypatch.setattr(router_mod.bl, "_embed", _fake_embed_factory([0.1, 0.9, 0.1]))
    r = RouterSemantico("modelo-falso")
    assert r.classify("pregunta de prueba") == "complex"


def test_router_elige_offscope_cuando_esta_mas_cerca(monkeypatch):
    monkeypatch.setattr(router_mod.bl, "_embed", _fake_embed_factory([0.1, 0.1, 0.9]))
    r = RouterSemantico("modelo-falso")
    assert r.classify("pregunta de prueba") == "offscope"


def test_router_carga_ejemplos_una_sola_vez(monkeypatch):
    """Los embeddings de los ~30 ejemplos de ancla se calculan una sola
    vez (carga perezosa), no en cada llamada a classify()."""
    llamadas = []

    def embed_que_cuenta(text, model):
        llamadas.append(text)
        return _fake_embed_factory([0.9, 0.1, 0.1])(text, model)

    monkeypatch.setattr(router_mod.bl, "_embed", embed_que_cuenta)
    r = RouterSemantico("modelo-falso")

    r.classify("primera pregunta")
    n_tras_primera = len(llamadas)
    r.classify("segunda pregunta")
    n_tras_segunda = len(llamadas)

    # Tras la carga inicial, cada classify() solo debe generar 1 embedding
    # nuevo (el de la pregunta) — no se recalculan los ejemplos de ancla.
    assert n_tras_segunda - n_tras_primera == 1

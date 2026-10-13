"""Pruebas de `_numeros_sin_fundamento` — la heurística que detecta
cuando el Agentic RAG cita un número de teléfono que no está en el
contexto recuperado (ver src/rag/agentic/orchestrator.py, hallazgo del
2026-10-12: el generador a veces "recordaba" un número de un ejemplo de
muestra en vez del contexto real). Función pura, sin red ni modelos.
"""

from src.rag.agentic.orchestrator import _numeros_sin_fundamento


def test_numero_presente_en_el_contexto_no_se_marca():
    respuesta = "Llama al 320 524 11 08 para pedir ayuda."
    contexto = "Área protegida: se activa llamando al 320 524 11 08, 24/7."
    assert _numeros_sin_fundamento(respuesta, contexto) == []


def test_numero_ausente_del_contexto_se_marca():
    respuesta = "Llama al 320 524 11 08 para pedir ayuda."
    contexto = "Excusa médica: el Área de Salud no tramita incapacidades, solo convalida."
    assert _numeros_sin_fundamento(respuesta, contexto) == ["320 524 11 08"]


def test_numero_con_separadores_distintos_cuenta_como_presente():
    """Compara solo dígitos — '3205241108' en el contexto sí cubre
    '320 524 11 08' en la respuesta, aunque el formato visual difiera."""
    respuesta = "El número es 320 524 11 08."
    contexto = "Puedes marcar al 3205241108 las 24 horas."
    assert _numeros_sin_fundamento(respuesta, contexto) == []


def test_respuesta_sin_numeros_no_marca_nada():
    respuesta = "Puedes acudir a la oficina 201 de lunes a jueves."
    contexto = "Cualquier contexto, no importa el contenido."
    assert _numeros_sin_fundamento(respuesta, contexto) == []


def test_numeros_cortos_como_oficina_no_se_confunden_con_telefonos():
    """Un '201' (número de oficina) no tiene forma de teléfono y no debe
    disparar un falso positivo."""
    respuesta = "Acude a la oficina 201 del bloque 20."
    contexto = "Algo que no menciona ni oficinas ni bloques."
    assert _numeros_sin_fundamento(respuesta, contexto) == []


def test_dos_numeros_uno_fundamentado_y_otro_no():
    respuesta = "Llama al 320 524 11 08 o a la Línea Vital 310 566 82 34."
    contexto = "Área protegida: 320 524 11 08, disponible 24/7."
    assert _numeros_sin_fundamento(respuesta, contexto) == ["310 566 82 34"]

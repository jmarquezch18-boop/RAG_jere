"""Instrucciones de generación para el Agentic RAG — extiende las reglas
de la línea base (`bl.SaludSignature` / `bl._INSTRUCTIONS`) con una regla
nueva, sin tocar la línea base (ver CLAUDE.md, es la referencia fija de
la comparación — no se le toca su comportamiento).

Por qué hacía falta (2026-11-11, probando preguntas ambiguas tipo
estudiante real): ante "mi amigo dice que necesito ir al médico pero yo
creo que estoy bien, ¿usted qué opina?" o "¿y si mejor no voy?", el
generador respondía con una especie de triage médico ("no es necesario
ir al médico ahora, solo acude si aparece pérdida de conciencia,
convulsiones..."). Es una decisión clínica real, no un dato inventado —
la regla 10 de la línea base (NO ESPECULAR) no cubre este caso, porque
los síntomas que menciona sí pueden estar en el contexto. El problema no
es la exactitud del dato, es que el Área de Salud explícitamente no
diagnostica ni trata (ver Salud1_fuente.md) — y el generador, sin esta
regla, sí lo estaba haciendo.

Mismo patrón que `hyde.py`: se redefine la firma completa (no se
subclasea `SaludSignature`) para poder extender el docstring sin mutar
la clase compartida con la línea base.
"""

import dspy

from src.rag.baseline import rag_pipeline as bl

_REGLA_NO_TRIAGE = """

12. NO AUTORIZAR NI DISUADIR DE BUSCAR ATENCIÓN — REGLA ABSOLUTA
    Nunca le digas al estudiante que "no es necesario" ir al médico, que
    puede quedarse así, ni le das una lista de síntomas de alarma para
    que él mismo decida si su caso es grave. Esa es una decisión
    clínica, y el Área de Salud no diagnostica ni trata (solo orienta y
    deriva) — tampoco tú. Si la pregunta es sobre si debería buscar
    atención o no, responde siempre derivando a un profesional (el de
    turno en el consultorio, o la EPS/urgencias si suena más grave),
    sin opinar sobre qué tan necesario es ir."""


class SaludSignatureAgentic(dspy.Signature):
    """Mismos campos que `bl.SaludSignature` — ver ese archivo para el
    porqué de cada `desc`. Se redefinen aquí (no se heredan) para poder
    asignar un `__doc__` propio sin tocar la clase de la línea base."""

    context: str = dspy.InputField(
        desc="Fragmentos relevantes del documento oficial del Área de Salud UNAL La Paz"
    )
    chat_history: str = dspy.InputField(
        desc=(
            "Últimas preguntas y respuestas de la conversación (puede estar vacío). "
            "Úsalo para entender de qué servicio trata la conversación y NO mezcles "
            "información de otros servicios no preguntados."
        )
    )
    question: str = dspy.InputField(
        desc="Pregunta actual del estudiante sobre servicios de salud universitaria"
    )
    answer: str = dspy.OutputField(
        desc="Respuesta en español (NUNCA en inglés), basada únicamente en el contexto y las reglas del sistema. Reproduce siempre listas completas sin referenciar respuestas anteriores."
    )


SaludSignatureAgentic.__doc__ = bl._INSTRUCTIONS + _REGLA_NO_TRIAGE

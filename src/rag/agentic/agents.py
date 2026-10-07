"""Firmas DSPy de los agentes del Agentic RAG (variante A1-rápida).

Ver docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md para el diseño
completo. Por ahora solo existe el Verificador — es el único agente que usa
A1-rápida (el Planificador y el chequeo de Fundamentación son de las
variantes A2/A3, todavía sin implementar).
"""

import dspy


class VerificadorSignature(dspy.Signature):
    """Eres un verificador de recuperación para un chatbot de salud
    universitaria. Te dan una pregunta de un estudiante y una lista
    numerada de fragmentos recuperados de un documento oficial. Tu trabajo
    es decidir si esos fragmentos, en conjunto, tienen información
    suficiente para responder la pregunta — no respondas la pregunta vos
    mismo, solo evaluá la evidencia.

    Sé estricto pero realista: "suficiente" no significa que el fragmento
    sea perfecto, significa que contiene el dato concreto que se preguntó
    (un teléfono, un plazo, un requisito, un procedimiento). Si la
    pregunta tiene varias partes y solo cubrís una, es "insuficiente".
    """

    question: str = dspy.InputField(desc="Pregunta del estudiante")
    chunks_numerados: str = dspy.InputField(
        desc="Fragmentos recuperados, cada uno precedido por su índice "
             "entre corchetes, ej. '[0] texto...\\n[1] texto...'"
    )
    veredicto: str = dspy.OutputField(
        desc="Exactamente 'suficiente' o 'insuficiente', nada más"
    )
    indices_utiles: str = dspy.OutputField(
        desc="Índices (separados por coma, ej. '0,2') de los fragmentos "
             "que de verdad aportan a la respuesta. Vacío si ninguno."
    )
    falta: str = dspy.OutputField(
        desc="Si el veredicto es 'insuficiente': una frase corta y "
             "concreta de qué información falta, para usarla como nueva "
             "consulta de búsqueda. Vacío si el veredicto es 'suficiente'."
    )

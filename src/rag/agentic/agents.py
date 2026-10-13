"""Firmas DSPy de los agentes del Agentic RAG (variante A1-rápida).

Ver docs/A_arquitecturas_rag/2.1_diseno_agentic_rag.md para el diseño
completo. El Verificador es el agente original de A1-rápida. El chequeo
de Fundamentación (variante A3 del diseño original) se agregó el
2026-10-12 — no la versión completa planeada (seguía sin programar), sino
una primera versión con el mismo patrón del Verificador: un modelo chico,
una sola pregunta puntual, y solo corre cuando la confianza ya era dudosa
(no en cada respuesta). El Planificador (A2) sigue sin implementar.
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


class FundamentacionSignature(dspy.Signature):
    """Eres un revisor de fundamentación para un chatbot de salud
    universitaria. Te dan una respuesta ya generada y el contexto real que
    se usó para generarla. Tu trabajo es revisar, dato por dato, si cada
    afirmación concreta de la respuesta (un número, un plazo, un
    requisito, un procedimiento, un lugar) aparece de verdad en ese
    contexto — no si suena razonable, no si coincide con lo que tú sabes
    del tema, solo si está ahí.

    Sé estricto: si la respuesta incluye un dato específico que no está
    en el contexto, aunque sea un dato correcto en la realidad, es
    'no_fundamentada' — el problema es que el sistema no debería saberlo
    por esa vía. Frases genéricas sin datos concretos (ej. "puedes
    escribir al Área de Salud") no cuentan como afirmaciones a verificar.
    """

    respuesta: str = dspy.InputField(desc="Respuesta ya generada por el chatbot")
    contexto: str = dspy.InputField(
        desc="Contexto real recuperado que se le dio al generador"
    )
    veredicto: str = dspy.OutputField(
        desc="Exactamente 'fundamentada' o 'no_fundamentada', nada más"
    )
    afirmacion_sin_respaldo: str = dspy.OutputField(
        desc="Si el veredicto es 'no_fundamentada': la afirmación concreta "
             "que no aparece en el contexto, en pocas palabras. Vacío si "
             "el veredicto es 'fundamentada'."
    )

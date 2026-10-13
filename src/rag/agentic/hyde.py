"""HyDE para el Agentic RAG — misma clase que la línea base
(`bl.HyDERetriever`), con una sola pieza cambiada: la instrucción que le
dice al modelo cómo debe sonar la hipótesis.

No se toca `bl.HyDERetriever` directamente porque es compartida con la
línea base (cambiar su prompt cambiaría qué recupera baseline también —
ver CLAUDE.md, es la referencia fija de la comparación). Esta subclase
solo sobreescribe el atributo de clase `_HypothesisSignature`; toda la
lógica de embeddings/normalización/caché se hereda tal cual.

Por qué hacía falta: probando "me duele la espalda" (un síntoma genérico,
sin más contexto) encontramos que la hipótesis de HyDE "alucinaba" un
diagnóstico médico (hernia de disco, remitir a ortopedia) en vez de
imitar cómo responde realmente el documento de la universidad (dirigir a
la oficina 201 / notificar a vigilancia). Como la hipótesis se usa para
buscar en los documentos, una hipótesis que habla de hernias y
ortopedistas no encuentra un documento que habla de horarios de oficina —
aunque el documento correcto SÍ estaba en el pool de candidatos, quedó
con un score casi cero.
"""

import dspy

from src.rag.baseline import rag_pipeline as bl


class _HypothesisSignatureAgentic(dspy.Signature):
    """Genera una respuesta breve y factual a la pregunta del estudiante
    sobre los servicios del Área de Salud UNAL Sede de La Paz. La
    respuesta debe usar el mismo vocabulario y estilo que un documento
    oficial universitario: horarios, oficinas, números de contacto,
    quién atiende — NUNCA un diagnóstico médico ni el nombre de una
    especialidad (el Área de Salud no diagnostica ni trata, solo orienta
    y deriva).

    Si la pregunta describe un síntoma físico genérico sin más contexto
    (ej. "me duele la espalda", "tengo fiebre"), la respuesta esperada
    es del estilo: "puedes acudir a la oficina 201 de lunes a jueves de
    8 a 12 m. para consultar al profesional de medicina general en
    turno; si no puedes desplazarte, notifica a vigilancia". No
    especules sobre causas médicas ni recomiendes especialistas.
    """

    question: str = dspy.InputField()
    hypothesis: str = dspy.OutputField(
        desc="Respuesta hipotética breve (1-3 oraciones) en español, "
             "estilo administrativo universitario, nunca un diagnóstico"
    )


class AgenticHyDERetriever(bl.HyDERetriever):
    """Igual que `bl.HyDERetriever`, solo con la hipótesis mejorada de
    arriba. Ver el módulo para el porqué."""

    _HypothesisSignature = _HypothesisSignatureAgentic

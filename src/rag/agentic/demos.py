"""Ejemplos de muestra (few-shot demos) para el generador del Agentic RAG —
mismas preguntas y respuestas que `src/rag/baseline/rag_pipeline.py`
(`SaludRAG`), pero con el **contexto real** de cada una en vez del texto
de instrucciones genérico.

Por qué hacía falta: en la línea base, los 5 ejemplos usan
`context=_INSTRUCTIONS` — el mismo texto de instrucciones fijo, repetido
igual en los 5 — en vez de un fragmento real del documento. Eso significa
que el modelo nunca tuvo, en sus propios ejemplos de entrenamiento en
contexto, una señal de "saca el dato DE este fragmento real" — aprendió
"si la pregunta se parece a X, responde Y", sin importar qué contexto le
den. Es la raíz más probable de por qué el generador a veces "copiaba" un
dato de un ejemplo (el número de Área Protegida) en una pregunta cuyo
contexto real no lo tenía (ver docs/A_arquitecturas_rag/
2.3_comparacion_resultados.md, hallazgo de fundamentación).

No se toca `src/rag/baseline/` — es la referencia fija de la Corrida 4,
ya oficial. El texto de las preguntas/respuestas se duplica aquí porque
vive como variables locales dentro de `SaludRAG.__init__`, no accesible
desde afuera; los fragmentos de contexto son texto real, copiado tal
cual del KB ya ingestado (`data/pdfs/reference/Salud1_fuente.md`).

Este archivo es independiente — no se prueba todavía si mejora los
resultados (eso se mide corriendo la comparación), solo deja la pieza
lista para que el Agentic RAG la use en vez de pedir prestados los demos
de la línea base.
"""

import dspy

# Mismo header que antepone orchestrator.py al contexto real en cada
# pregunta — para que el formato del ejemplo sea idéntico al de inferencia.
_HEADER = "[IDIOMA: Responde ÚNICAMENTE en español. Nunca en inglés.]"

_CONVALIDACION_CTX = "\n\n---\n\n".join([
    "Convalidación de excusas e incapacidades médicas\n\nACLARACIÓN IMPORTANTE:\n\nEl Área de Salud\n\nNO\n\ntramita ni expide excusas médicas ni incapacidades. El proceso que realiza el Área de Salud es la\n\nCONVALIDACIÓN\n\n. Para iniciar la convalidación es obligatorio que el estudiante haya asistido previamente a su EPS, urgencias o médico particular y tenga el soporte médico de esa atención. Sin ese soporte no es posible hacer la convalidación.\n\nDiferencia entre excusa e incapacidad:\n\nuna excusa corresponde a asistir a una cita médica; una incapacidad médica corresponde a días de reposo para finalizar la recuperación.\n\nMarco normativo: Acuerdo 022 de 2018, Artículo 17 (Constancias e incapacidades médicas). Para la Sede de La Paz, el programa Gestión en Salud convalida las excusas e incapacidades médicas a los estudiantes para adelantar trámites académico-administrativos en la Universidad.\n\nRequisitos de la excusa o incapacidad para ser convalidada:\n\n- a. Ser originales.\n\n- b. Tener claramente indicado el nombre y NIT de la EPS que la expide. Si la expide un médico particular, debe tener el membrete del médico, documento de identidad del mismo, registro médico, dirección, teléfono y correo electrónico.\n\n- c. Estar expedida a nombre del estudiante con su número de documento de identidad.",
    "Convalidación de excusas e incapacidades médicas\n\n- d. Anexar copia de la historia clínica levantada en la atención en salud que dio origen a la excusa/incapacidad.\n\n- e. Indicar fecha de expedición, fecha de inicio y fecha final.\n\n- f. Indicar la causa.\n\n- g. Llevar el nombre, firma, registro médico y sello del profesional (médico u odontólogo) que la expide.\n\n(Acuerdo 022 de 2018.)\n\nProcedimiento de convalidación:\n\n- El estudiante, de manera personal y a través de su correo institucional, presenta la solicitud de convalidación ante el Área de Salud de la Sede (una vez haya asistido a la atención en salud por su EPS, urgencias o particular), aportando los documentos del Acuerdo 022 de 2018 (indicados arriba) y relacionando las asignaturas y docentes de las clases a las que no asistió o no podrá asistir durante la incapacidad.\n\nEl Área de Salud, en un plazo no mayor a\n\ncinco (5) días hábiles\n\n, verificará los criterios del Acuerdo 022 de 2018, realizará la convalidación en el Sistema SINSU y remitirá al estudiante un formato de convalidación. Este podrá ser enviado a los docentes tras la autorización explícita del estudiante.\n\n- Una vez recibido el formato de convalidación, el estudiante podrá concertar con sus docentes los acuerdos sobre los compromisos académicos del periodo de incapacidad, o realizar las solicitudes estudiantiles que correspondan según la normativa vigente.",
    "Convalidación de excusas e incapacidades médicas\n\n- La verificación está sujeta a las orientaciones del Acuerdo 022 de 2018, Artículo 17, parágrafos 1 y 2.\n\nPlazo de presentación:\n\nlos estudiantes disponen de máximo\n\ntreinta (30) días calendario\n\na partir de la expedición para presentar las incapacidades ante el Área de Salud. Se exceptúa el proceso de solicitud de reintegro, para el cual las constancias sobre el estado de salud se presentarán al momento de solicitar el reingreso (Acuerdo 022 de 2018).\n\nSi la información no coincide (PARÁGRAFO 2):\n\ncuando la información suministrada por el estudiante no coincida con la verificada por el Área de Salud, se reportará el caso al Consejo de Facultad (o quien haga sus veces en las Sedes de Presencia Nacional), para que proceda según el Artículo 5 del Acuerdo 019 de 2010 del Consejo Superior Universitario, que reglamenta los Comités de Facultades para la Resolución de Conflictos y Aspectos Disciplinarios, o las normas que lo modifiquen o sustituyan.\n\nPara remitir la convalidación a tus docentes\n\n, autorízalo por este medio y remite: nombres y apellidos completos de tus docentes, nombres de las asignaturas y correos electrónicos institucionales de los docentes. Para ampliación de información sobre un trámite de incapacidad médica, comunícate con el Área de Salud:\n\nsalud_delapaz@unal.edu.co\n\n.",
])

_PRIMERA_ESCUCHA_CTX = "Primera Escucha\n\nLa Primera Escucha es un servicio del Área de Acompañamiento Integral, no del Área de Salud.\n\nActualmente se desarrolla de forma temporal en el salón donde funciona Bienestar Universitario; al llegar, pregunta por la profesional de Acompañamiento Integral a cargo. Es un espacio de orientación y acompañamiento psicosocial que incluye escucha activa, estrategias psicoeducativas y, cuando sea necesario, contención emocional.\n\nNo es psicoterapia\n\n: no se realiza historia clínica, diagnóstico, tratamiento, incapacidades ni certificaciones médicas; la atención especializada corresponde a la EPS del estudiante. Se contemplan máximo\n\ncuatro (4) encuentros\n\npor motivo de orientación. Desde la primera escucha se define si se realiza orientación, se programan uno o más encuentros (sin exceder 4), o se remite a otro servicio si es necesario.\n\nMedios para solicitar orientación psicológica:\n\n- A través del formulario de Google Forms: https://docs.google.com/forms/d/1TFQqXsQ9LO-ZjlVthcbJ6O8HrFAYgnU6gqtkVfpbx5I/edit - se responden las preguntas y se reserva el espacio de primera escucha.\n\nPor los correos institucionales del Área de Acompañamiento Integral (\n\nacompanamiento_delapaz@unal.edu.co\n\n) y del Área de Salud (\n\nsalud_delapaz@unal.edu.co\n\n).\n\n- Por solicitud directa del estudiante en crisis."

_AREA_PROTEGIDA_CTX = "Área Protegida\n\nQué es:\n\nEl Área (o zona) protegida son servicios que protegen a los estudiantes, servidores públicos docentes y administrativos, contratistas y visitantes que se encuentren en los campus universitarios, en caso de que ocurra una urgencia o emergencia dentro del área delimitada. Garantiza la atención médica de emergencia, la atención médica de urgencias, los traslados asistidos y la orientación médica virtual o telefónica. Incluye los requerimientos de medicamentos, equipos e insumos adecuados para lograr la estabilización de la persona en estas eventualidades. En la Sede de La Paz, el Servicio de Área Protegida se presta con el\n\nHospital El Socorro E.S.E. San Diego\n\n. Presta atención integral de urgencias y emergencias médicas a toda la comunidad universitaria de la Sede de La Paz (estudiantado, cuerpo docente y administrativo, contratistas, proveedores y visitantes) que se encuentre dentro del Campus de la Sede.\n\nCómo activarlo:\n\nEl servicio de Área Protegida se activa a través del número\n\n320 524 11 08\n\n, activo\n\n24 horas, 7 días de la semana\n\n.\n\nImportante:\n\nel Área Protegida solo funciona para quienes se encuentren\n\ndentro del campus\n\nde la Sede.\n\nQué hacer si estás en el campus y se presenta una urgencia o emergencia:"


def _ctx(texto: str) -> str:
    return f"{_HEADER}\n\n{texto}"


def construir_demos() -> list[dspy.Example]:
    """Mismas 5 preguntas/respuestas que `SaludRAG` (línea base), con el
    contexto real de cada una. Texto de pregunta/respuesta copiado tal
    cual de `src/rag/baseline/rag_pipeline.py` — solo cambia `context`."""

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

    demo7_question = "y no tengo que enviar algunos documentos algún correo para el trámite?"
    demo7_history = (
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

    demo8_question = "Tengo un compañero al lado que se siente mal, qué debería hacer?"
    demo8_answer = (
        "Llama al **320 524 11 08** (Área Protegida), disponible 24/7. "
        "Es el servicio de emergencias del campus — ellos acudirán de inmediato "
        "con personal capacitado. No intentes mover a tu compañero sin "
        "acompañamiento de un profesional.\n\n"
        "Si la situación es de riesgo psicológico o crisis emocional, también "
        "puedes comunicarte con la Línea Vital al **310 566 82 34**, disponible 24 horas."
    )

    return [
        dspy.Example(
            context=_ctx(_CONVALIDACION_CTX),
            chat_history="",
            question=demo1_question,
            answer=demo1_answer,
        ).with_inputs("context", "chat_history", "question"),
        dspy.Example(
            context=_ctx(_CONVALIDACION_CTX),
            chat_history="",
            question=demo3_question,
            answer=demo3_answer,
        ).with_inputs("context", "chat_history", "question"),
        dspy.Example(
            context=_ctx(_PRIMERA_ESCUCHA_CTX),
            chat_history="",
            question=demo4_question,
            answer=demo4_answer,
        ).with_inputs("context", "chat_history", "question"),
        dspy.Example(
            context=_ctx(_CONVALIDACION_CTX),
            chat_history=demo7_history,
            question=demo7_question,
            answer=demo7_answer,
        ).with_inputs("context", "chat_history", "question"),
        dspy.Example(
            context=_ctx(_AREA_PROTEGIDA_CTX),
            chat_history="",
            question=demo8_question,
            answer=demo8_answer,
        ).with_inputs("context", "chat_history", "question"),
    ]

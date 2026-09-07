"""
test_dataset_v4.py — Dataset de evaluación generado automáticamente.

Generado por: build_external_dataset.py
Fecha:        20260524_113023
Fuentes:      carpeta db_externos/ (3 PDFs)

  - prueba1: 45 preguntas (23 easy, 22 medium)
  - prueba2: 60 preguntas (32 easy, 28 medium)
  - prueba3: 60 preguntas (32 easy, 28 medium)

Total: 165 preguntas (87 easy, 78 medium)

Principios de diseño (heredados de test_dataset_v2.py):
  - VOCABULARIO INDIRECTO: preguntas con lenguaje de estudiante real,
    sin copiar encabezados literales del PDF.
  - ESCENARIOS REALISTAS: preguntas tipo "easy" para respuesta directa
    y "medium" para inferencia o combinación de información.
  - GROUND_TRUTH PARAFRASEADO: las respuestas están redactadas, no
    copiadas literalmente del PDF, para que context_recall pueda
    bajar genuinamente cuando el retriever falla.
  - ETIQUETADO: cada item incluye `type`, `hops`, `chunks_needed`
    para análisis post-eval (single-hop vs multi-hop).

Uso:
    from test_dataset_v4 import TEST_DATASET
    # En evaluate_ragas.py: reemplazar TEST_DATASET por este módulo
"""

TEST_DATASET = [

    # ── Q1: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Qué tipo de documento es una incapacidad médica según las definiciones?",
        "ground_truth": (
            "Una incapacidad médica es un documento legal que forma parte "
            "de la conducta terapéutica y indica el tiempo en que el "
            "paciente está limitado para desarrollar su actividad "
            "académica."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q2: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Para qué sirve justificar ausencias según el reglamento estudiantil?",
        "ground_truth": (
            "Se utiliza para justificar las ausencias derivadas de una "
            "incapacidad médica o odontológica cuando no se puede "
            "participar en actividades evaluativas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q3: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué sucede si un estudiante presenta una incapacidad médica "
            "falsa mientras está en el campus?"
        ),
        "ground_truth": (
            "Si un estudiante presenta una incapacidad médica que resulta "
            "ser falsa, podría enfrentar consecuencias según los términos "
            "de validación establecidos por la universidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q4: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Cuánto tiempo debe estar limitado un estudiante para que se "
            "le considere como incapacidad académica según el Servicio "
            "Médico de la Universidad Ean?"
        ),
        "ground_truth": (
            "El paciente debe estar limitado en su actividad académica "
            "durante un período específico, aunque el texto no especifica "
            "cuántos días exactamente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q5: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "Si estoy estudiando en la universidad y me enfermo, ¿puedo "
            "pedir que me convaliden mis clases?"
        ),
        "ground_truth": (
            "Sí, puedes solicitar la convalidación de tus incapacidades "
            "académicas si el Servicio Médico de tu universidad lo "
            "permite."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q6: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué tipo de información necesito para que me convaliden las "
            "clases por una enfermedad?"
        ),
        "ground_truth": (
            "Necesitarás información sobre cómo y cuándo el Servicio "
            "Médico de la Universidad Ean considera válidas las "
            "incapacidades académicas, pero no se especifica en detalle "
            "qué documentos o pruebas médicas son requeridos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q7: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Cómo puedo enviar una incapacidad médica a la universidad?",
        "ground_truth": (
            "Debes enviarla por correo electrónico institucional, el cual "
            "te informarán mediante los medios que consideren "
            "pertinentes."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q8: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": "Si envío una incapacidad y no cumple con los requisitos, ¿qué sucede?",
        "ground_truth": (
            "Se notificará al estudiante si la documentación presentada "
            "tiene alguna característica que impide su validación o "
            "cuando se ha validado correctamente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q9: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué elementos debe tener una incapacidad médica para ser "
            "válida en la universidad Ean?"
        ),
        "ground_truth": (
            "La incapacidad debe contar con un número consecutivo, marca "
            "de agua y firma del médico responsable emitidos por el "
            "software institucional."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q10: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "Si noto algo raro en el documento que me presentó un "
            "estudiante, ¿con quién debo hablar?"
        ),
        "ground_truth": (
            "Debes informar inmediatamente a la Coordinación de Bienestar "
            "Universitario y a la Facultad respectiva."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q11: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Puedo pedirle al Servicio Médico que me dé un documento "
            "para excusarme de clase?"
        ),
        "ground_truth": (
            "No, el Servicio Médico no puede expedir incapacidades "
            "médicas ni certificaciones para justificar la inasistencia a "
            "clases."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q12: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Estoy en el campus y necesito confirmar que un estudiante "
            "asistió al Servicio Médico. ¿Cómo lo hago?"
        ),
        "ground_truth": (
            "Puedes enviar un correo electrónico a "
            "atencionmedica@universidadean.edu.co para solicitar la "
            "confirmación de la asistencia del estudiante."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q13: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cómo puedo confirmar que fui atendido en el Servicio Médico "
            "de la Universidad Ean?"
        ),
        "ground_truth": (
            "Puedes solicitar una confirmación enviando un correo "
            "electrónico a atencionmedica@universidadean.edu.co."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q14: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en el campus y necesito saber si mi atención médica "
            "fue registrada, ¿qué debo hacer?"
        ),
        "ground_truth": (
            "Deberías enviar un correo electrónico a "
            "atencionmedica@universidadean.edu.co para confirmar que tu "
            "atención médica ha sido registrada."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q15: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué tipo de información clínica almacena la Universidad Ean "
            "sobre los estudiantes?"
        ),
        "ground_truth": (
            "La universidad solo almacena documentos estrictamente "
            "requeridos para validar las incapacidades médicas, no "
            "mantiene historias clínicas completas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q16: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué ley establece que los profesionales de la salud deben "
            "inscribirse en el RETHUS para poder ejercer su profesión?"
        ),
        "ground_truth": (
            "La Ley 1164 de 2007 obliga a los profesionales del área de "
            "la salud a registrarse en el Registro Único Nacional del "
            "Talento Humano en Salud (RETHUS) para poder ejercer."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q17: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en el campus y necesito un certificado médico, ¿a "
            "quién debería dirigirme?"
        ),
        "ground_truth": (
            "Deberías dirigirte a la EPS de tu universidad o centro de "
            "salud para obtener el certificado médico que necesitas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q18: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cuál es la normativa vigente en materia de protección de "
            "datos personales relacionada con los servicios de salud?"
        ),
        "ground_truth": (
            "La Ley 1581 de 2012 y el Decreto 1074 de 2015 son las "
            "normativas que regulan la protección de datos personales en "
            "el ámbito de la salud."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q19: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué información debe tener un certificado de incapacidad "
            "según las reglas?"
        ),
        "ground_truth": (
            "El certificado debe incluir el nombre completo e "
            "identificación del paciente, diagnóstico y código CIE-10, "
            "días de incapacidad con fechas de inicio y finalización, y "
            "datos del médico u odontólogo tratante como su nombre, "
            "firma, registro profesional y sello."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q20: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en el campus y me enfermo, ¿qué certificado "
            "necesito para que la universidad lo acepte?"
        ),
        "ground_truth": (
            "Necesitarás un certificado de incapacidad emitido por tu "
            "médico o dentista tratante que incluya tu nombre completo e "
            "identificación, diagnóstico con código CIE-10, días de "
            "incapacidad y datos del profesional como su nombre, firma, "
            "registro profesional y sello."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q21: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué pasa si un estudiante presenta una incapacidad sin el "
            "certificado legalmente requerido?"
        ),
        "ground_truth": (
            "La universidad no considerará válida la incapacidad "
            "presentada por el estudiante si no cumple con los requisitos "
            "mínimos legales establecidos en el Artículo 2.2.3.3.2 del "
            "Decreto 780 de 2016."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q22: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué documentos se necesitan para convalidar una incapacidad "
            "médica en la Universidad Ean?"
        ),
        "ground_truth": (
            "Para convalidar una incapacidad médica, el estudiante "
            "necesita presentar certificados médicos o odontológicos, "
            "historias clínicas y documentos de convalidación que "
            "incluyen formulaciones médicas o recomendaciones."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q23: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué pasa si un estudiante del campus presenta una "
            "incapacidad médica expedida por un país extranjero?"
        ),
        "ground_truth": (
            "Una incapacidad médica expedida por cualquier entidad, ya "
            "sea nacional o internacional, debe cumplir con los "
            "requisitos mínimos establecidos por el Servicio Médico de la "
            "Universidad Ean para ser validada."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q24: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué autorización debe dar un estudiante al presentar "
            "documentos para convalidación?"
        ),
        "ground_truth": (
            "El estudiante debe otorgar una autorización expresa, libre e "
            "informada para que el Servicio Médico de la Universidad Ean "
            "trate los documentos proporcionados durante el proceso de "
            "convalidación."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q25: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Qué información debe tener una institución que expide una incapacidad?",
        "ground_truth": (
            "La institución debe incluir su nombre completo, membrete "
            "visible y el código REPS."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q26: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en el campus y necesito entregar un documento de "
            "incapacidad, ¿qué datos del profesional médico son "
            "importantes para verificar?"
        ),
        "ground_truth": (
            "Debes asegurarte de que el documento tenga la firma y sello "
            "del profesional, su número de registro médico profesional y "
            "que esté inscrito en el RETHUS."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q27: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": "¿Qué pasa si un profesional no está registrado en el RETHUS?",
        "ground_truth": (
            "Un profesional sin registro en el RETHUS no tiene la "
            "autorización para emitir documentos de incapacidad válidos "
            "según la Ley 1164 de 2007."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q28: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": "¿Qué información se necesita para solicitar una incapacidad?",
        "ground_truth": (
            "Se necesitan datos claros y legibles, sin tachones ni "
            "correcciones, además del nombre completo y número de "
            "identificación del estudiante. También es necesario incluir "
            "el diagnóstico principal asociado a la patología con su "
            "código CIE-10."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q29: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Qué pasa si una incapacidad viene de un médico particular?",
        "ground_truth": (
            "Si la incapacidad se otorga por un médico particular, debe "
            "incluirse una historia clínica complementaria para "
            "respaldarla."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q30: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Cuando estoy en el campus y necesito solicitar una "
            "incapacidad, ¿qué debo tener a mano?"
        ),
        "ground_truth": (
            "Debes tener tu nombre completo, número de identificación, "
            "datos claros sin tachones ni correcciones, la fecha de "
            "inicio y finalización de la incapacidad, duración total en "
            "días (números y letras), diagnóstico principal con el código "
            "CIE-10 correspondiente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q31: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué pasa si un estudiante envía una certificación de "
            "incapacidad después del plazo de 60 días?"
        ),
        "ground_truth": (
            "Si el estudiante remite la incapacidad médica después de los "
            "60 días, no será válida y no se podrá usar para justificar "
            "ausencias académicas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q32: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué debe incluir una traducción de un certificado médico "
            "emitido en otro país?"
        ),
        "ground_truth": (
            "Una traducción de un certificado médico extranjero debe "
            "describir el diagnóstico y mencionar el código "
            "correspondiente para ser aceptado."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q33: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué sucede si un estudiante no informa sobre una "
            "incapacidad médica dentro del plazo establecido?"
        ),
        "ground_truth": (
            "Si la incapacidad médica no se reporta en el correo "
            "designado dentro de los 60 días, será considerada no válida "
            "y no podrá justificar ausencias académicas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q34: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Puedo usar el certificado de enfermedad para faltar a clases?",
        "ground_truth": (
            "No, el certificado no se puede utilizar para justificar "
            "inasistencias o ausencias a las actividades académicas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q35: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": "Si estoy en el campus y me enfermo, ¿qué puedo hacer?",
        "ground_truth": (
            "Debes buscar alternativas diferentes al certificado de "
            "enfermedad para justificar tu ausencia en las clases ya que "
            "este no sirve para eso."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q36: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Cómo debería manejar una situación donde necesito faltar a "
            "clase por estar enfermo?"
        ),
        "ground_truth": (
            "Es importante buscar otras formas de comunicación con tus "
            "profesores o la oficina de servicios universitarios para "
            "explicar tu ausencia debido a la enfermedad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q37: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cuánto tiempo tengo para recibir una respuesta después de "
            "entregar mi certificado médico?"
        ),
        "ground_truth": (
            "Tienes un máximo de tres días hábiles para que el Servicio "
            "Médico de la universidad te responda."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q38: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si necesito más información para validar mi incapacidad, "
            "¿cómo me contactarán y cuánto tiempo tengo para responder?"
        ),
        "ground_truth": (
            "El Servicio Médico te enviará un correo electrónico "
            "solicitando la información adicional. Tienes tres días "
            "hábiles a partir del día siguiente de recibir el email para "
            "proporcionarla."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q39: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué sucede si se sospecha que estoy usando mi certificado "
            "médico de manera incorrecta?"
        ),
        "ground_truth": (
            "Podrían pedirme más pruebas y, si no las presento a tiempo, "
            "podrían reportarme ante la facultad para trámites "
            "disciplinarios."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q40: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "Si un estudiante presenta un certificado médico falso en la "
            "universidad, qué consecuencias podría enfrentar?"
        ),
        "ground_truth": (
            "Podría enfrentar una falta disciplinaria grave y ser "
            "notificado a las autoridades competentes si es necesario."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q41: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué debe hacer un estudiante si descubre que otro está "
            "usando certificados médicos falsos?"
        ),
        "ground_truth": (
            "El estudiante debe comunicarse por escrito con el Decano de "
            "la facultad correspondiente, describiendo los hechos y "
            "adjuntando pruebas disponibles."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q42: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "Si una solicitud del Servicio Médico requiere verificación "
            "adicional, ¿quién se encarga de este proceso?"
        ),
        "ground_truth": (
            "La Coordinación de Bienestar es la que se encarga de "
            "analizar y gestionar estas solicitudes adicionales."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q43: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cuándo se implementó el sistema para validar las "
            "incapacidades médicas y odontológicas?"
        ),
        "ground_truth": "El sistema fue implementado en diciembre de 2025.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q44: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en la universidad y necesito que me validen una "
            "incapacidad médica, ¿qué documento debería revisar para "
            "entender el proceso?"
        ),
        "ground_truth": (
            "Deberías consultar los lineamientos del Reglamento "
            "Estudiantil vigente de tu universidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q45: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué tipo de incapacidades se pueden validar con este nuevo "
            "sistema implementado en diciembre 2025?"
        ),
        "ground_truth": (
            "El sistema permite la validación de incapacidades médicas y "
            "odontológicas para los estudiantes."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q46: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cuál es el objetivo principal del protocolo según la introducción?",
        "ground_truth": (
            "El objetivo principal del protocolo es proporcionar una ruta "
            "de atención clara y estructurada para los servicios "
            "universitarios de salud en español."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q47: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué información necesitaría recopilar si estoy en el campus "
            "y un estudiante me pide ayuda con su solicitud de servicio "
            "médico?"
        ),
        "ground_truth": (
            "Necesitarías recopilar información sobre la ruta de "
            "atención, los procedimientos administrativos y los aspectos "
            "generales del protocolo para ayudar al estudiante a "
            "completar su solicitud correctamente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q48: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Dónde puedo encontrar detalles específicos sobre cómo se "
            "manejan las solicitudes médicas en el campus?"
        ),
        "ground_truth": (
            "Puedes encontrar detalles específicos sobre cómo se manejan "
            "las solicitudes médicas en la sección de procedimiento "
            "administrativo del protocolo."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q49: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué acuerdo del Consejo Superior de la Universidad Ean "
            "establece el marco para el servicio de Atención Psicosocial?"
        ),
        "ground_truth": "El Acuerdo No. 020 de 2020 del Consejo Superior de la Universidad Ean.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q50: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda psicológica, ¿qué "
            "tipo de servicios ofrece el servicio de Atención "
            "Psicosocial?"
        ),
        "ground_truth": (
            "El servicio de Atención Psicosocial ofrece atención "
            "psicosocial, así como fortalecimiento de habilidades humanas "
            "integradas a la formación curricular."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q51: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿A quiénes va dirigido el servicio de Atención Psicosocial "
            "según lo establecido en el acuerdo?"
        ),
        "ground_truth": (
            "El servicio está dirigido a estudiantes, docentes, "
            "colaboradores y egresados de la Universidad Ean, así como a "
            "sus familiares."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q52: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de personas pueden recibir ayuda del servicio de "
            "Atención Psicosocial?"
        ),
        "ground_truth": (
            "El servicio de Atención Psicosocial en la universidad se "
            "ofrece a estudiantes, docentes, colaboradores y egresados, "
            "así como también a sus familiares."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q53: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Cuál es el objetivo principal del protocolo para el "
            "servicio de Atención Psicosocial?"
        ),
        "ground_truth": (
            "El objetivo principal es fortalecer permanentemente los "
            "programas que contribuyen a la formación integral de los "
            "miembros de la comunidad universitaria en sus dimensiones "
            "humana, física y psicoafectiva."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q54: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "Si estoy estresado como estudiante, ¿qué tipo de ayuda puedo recibir?",
        "ground_truth": (
            "Puedes recibir atención personalizada, seguimiento y "
            "acompañamiento psicológico para ayudarte a manejar el estrés "
            "y mejorar tu bienestar emocional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q55: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de servicio proporciona el protocolo para la "
            "comunidad universitaria?"
        ),
        "ground_truth": (
            "El protocolo proporciona atención personalizada, seguimiento "
            "y acompañamiento psicológico a los miembros de la comunidad "
            "universitaria."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q56: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda psicosocial, ¿qué "
            "debería hacer según este protocolo?"
        ),
        "ground_truth": (
            "Deberías buscar un colaborador del área de Atención "
            "Psicosocial que te guiará siguiendo las pautas establecidas "
            "en el protocolo para tu bienestar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q57: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Quién debe aplicar y observar este protocolo?",
        "ground_truth": (
            "Este protocolo debe ser aplicado y observado por los "
            "colaboradores del área de Atención Psicosocial de la "
            "Universidad Ean."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q58: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de ayuda ofrece el servicio de acompañamiento "
            "psicosocial en la Universidad Ean?"
        ),
        "ground_truth": (
            "Este servicio incluye valoración inicial, estrategias de "
            "intervención y seguimientos individuales para estudiantes, "
            "docentes, graduados, colaboradores y familiares."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q59: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy estudiando en la Universidad Ean y necesito apoyo "
            "psicológico, ¿a quién puedo acudir?"
        ),
        "ground_truth": (
            "Puedes buscar ayuda en el área de Atención Psicosocial donde "
            "te valorarán inicialmente y te ayudarán con estrategias "
            "personalizadas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q60: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede después de que un estudiante recibe la primera "
            "consulta en el servicio de acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "Después de la primera consulta, se establecen propuestas y "
            "seguimientos individuales para ayudar al estudiante según "
            "sus necesidades específicas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q61: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cuántas sesiones máximo se pueden hacer por estudiante en un semestre?",
        "ground_truth": "El máximo son cuatro sesiones durante cada semestre.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q62: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "Si necesito más de seis sesiones, ¿qué tengo que hacer?",
        "ground_truth": (
            "Los casos excepcionales que requieren más de seis sesiones "
            "deben ser evaluados por la Coordinación de Bienestar y el "
            "profesional de psicología a cargo."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q63: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Puedo tener cinco sesiones si mi caso es especial?",
        "ground_truth": (
            "Sí, se pueden considerar hasta dos sesiones adicionales "
            "dependiendo del criterio del profesional en psicología, pero "
            "esto debe ser evaluado individualmente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q64: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué determinan sobre la conveniencia de nuevas sesiones?",
        "ground_truth": (
            "El profesional de psicología y la Coordinación de Bienestar "
            "deciden si es necesario programar más sesiones."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q65: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si necesito ayuda con un problema grave de salud mental, "
            "¿qué debería hacer?"
        ),
        "ground_truth": (
            "Deberías buscar atención especializada en salud mental ya "
            "que el acompañamiento psicosocial no reemplaza esta clase de "
            "ayuda."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q66: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de intervención se realiza durante las sesiones de "
            "acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "Durante estas sesiones, el profesional escucha y orienta "
            "sobre cambios de comportamiento para reducir malestar sin "
            "realizar terapia o trámites para casos psicopatológicos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q67: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué tipo de ayuda ofrece el servicio de Atención Psicosocial?",
        "ground_truth": (
            "El servicio de Atención Psicosocial no realiza terapia "
            "formal ni sustituye tratamientos médicos, sino que "
            "proporciona orientación y apoyo para cambios de "
            "comportamiento que reduzcan el malestar emocional."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q68: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Cómo contribuye el servicio de Atención Psicosocial a la "
            "permanencia estudiantil?"
        ),
        "ground_truth": (
            "El servicio fomenta el desarrollo de competencias humanas y "
            "mejora la salud mental y emocional, lo que ayuda a los "
            "estudiantes a mantenerse en sus estudios."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q69: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué limitaciones tiene el servicio de Atención Psicosocial "
            "según las disposiciones del Artículo 18?"
        ),
        "ground_truth": (
            "El servicio no proporciona terapia formal ni reemplaza "
            "tratamientos psicológicos, psiquiátricos o farmacológicos."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q70: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué debo hacer si ya estoy recibiendo tratamiento "
            "psicológico y quiero abrir una historia clínica en la "
            "universidad?"
        ),
        "ground_truth": (
            "Debes informar al momento de abrir tu historia clínica que "
            "estás recibiendo un tratamiento psicológico para que puedan "
            "manejar adecuadamente tu caso."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q71: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de seguimiento se realiza en la universidad si uno "
            "está pasando por una situación difícil?"
        ),
        "ground_truth": (
            "Se realiza un seguimiento a través de llamadas telefónicas, "
            "correos institucionales o videollamadas para validar tu "
            "estado emocional y brindarte apoyo."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q72: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Estoy en el campus y me preocupo por mi amigo que parece "
            "estar pasando un mal momento. ¿Qué tipo de ayuda ofrece la "
            "universidad?"
        ),
        "ground_truth": (
            "La universidad ofrece seguimiento psicosocial para validar "
            "el estado emocional actual de tu amigo y brindarle apoyo, ya "
            "sea a través de llamadas telefónicas o videollamadas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q73: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué es lo primero que se hace en este seguimiento?",
        "ground_truth": (
            "Se realiza un contacto inicial empático y de escucha para "
            "entender las necesidades del estudiante."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q74: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y veo que un amigo necesita ayuda con "
            "sus problemas personales, ¿qué puedo hacer según esta guía?"
        ),
        "ground_truth": (
            "Podrías acompañar a tu amigo en la búsqueda de alternativas "
            "para resolver sus problemas o sugerirle que busque apoyo "
            "profesional si es necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q75: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de servicios ofrece el Bienestar Universitario "
            "según lo mencionado?"
        ),
        "ground_truth": (
            "El Bienestar Universitario ofrece programas, talleres y "
            "eventos enfocados en desarrollar habilidades blandas como "
            "liderazgo, comunicación efectiva y resolución de conflictos."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q76: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿A quién pueden remitir los estudiantes si necesitan ayuda adicional?",
        "ground_truth": (
            "Los estudiantes pueden ser remitidos a entidades externas "
            "como SISVECOS y SIVIM cuando sea necesario."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q77: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si soy parte de la comunidad LGBTQ en el campus, ¿qué tipo "
            "de apoyo puedo recibir?"
        ),
        "ground_truth": (
            "Como miembro de la comunidad LGBTQ, puedes acceder al "
            "servicio de acompañamiento psicosocial y a casos especiales "
            "dentro del programa."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q78: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede si un estudiante necesita ayuda pero no está en "
            "crisis ni requiere acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "En ese caso, el estudiante será remitido por otras áreas al "
            "servicio de seguimiento y apoyo adicional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q79: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de estudiantes pueden recibir ayuda en el servicio "
            "de salud mental?"
        ),
        "ground_truth": (
            "Los estudiantes indígenas, víctimas de violencia y "
            "desplazamiento forzado, así como aquellos con capacidades "
            "diferenciales e inclusión pueden recibir ayuda."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q80: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito hablar sobre un problema "
            "emocional que me está afectando, ¿qué tipo de apoyo puedo "
            "buscar?"
        ),
        "ground_truth": (
            "Puedes buscar acompañamiento psicosocial donde un "
            "profesional en psicología te ayudará a manejar tus problemas "
            "emocionales y a mejorar tu bienestar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q81: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué es lo que busca lograr el profesional de salud mental "
            "al brindar acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "El profesional busca ayudarte a alcanzar un equilibrio "
            "emocional, a superar situaciones difíciles y a mejorar tu "
            "bienestar general."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q82: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué es lo primero que tengo que hacer antes de empezar con "
            "el servicio de salud mental?"
        ),
        "ground_truth": (
            "Antes de comenzar cualquier proceso, debes firmar el "
            "consentimiento informado."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q83: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y veo a un estudiante muy preocupado "
            "por su bienestar emocional, ¿qué tipo de ayuda puedo "
            "ofrecerle?"
        ),
        "ground_truth": (
            "Puedes ayudarlo a establecer objetivos claros para mejorar "
            "su salud mental, valorar sus necesidades actuales y activar "
            "rutas para casos que requieren intervención clínica."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q84: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede si un estudiante necesita apoyo psicológico "
            "adicional después de la consulta inicial?"
        ),
        "ground_truth": (
            "Se abrirá una historia psicológica desde el primer encuentro "
            "y se realizará un seguimiento constante para casos "
            "prioritarios hasta completar todo el proceso."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q85: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Quiénes son considerados como familiares en el proceso de "
            "acompañamiento psicológico?"
        ),
        "ground_truth": (
            "Los familiares incluyen a los padres, cuidadores, hijos y la "
            "pareja del estudiante o colaborador."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q86: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si un estudiante tiene problemas relacionales con su madre, "
            "¿puede ser incluida en el proceso de acompañamiento "
            "psicológico?"
        ),
        "ground_truth": (
            "Sí, si el problema del estudiante está vinculado a las "
            "dinámicas relacionales con sus familiares cercanos, como la "
            "madre, puede ser incluido en el proceso de acompañamiento."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q87: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de apoyo se proporciona durante este proceso de "
            "acompañamiento?"
        ),
        "ground_truth": (
            "El apoyo es de tipo primario y está orientado a disminuir el "
            "malestar reportado inicialmente por el estudiante o "
            "colaborador en la consulta."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q88: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Quiénes pueden recibir atención en el programa de primer grado?",
        "ground_truth": (
            "Los padres, cuidadores e hijos. También se incluye al "
            "cónyuge y familiares relacionados en casos especiales como "
            "muerte, accidente o dificultades en manejo del duelo."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q89: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y siento que no puedo controlar mis "
            "emociones debido a un evento estresante, ¿a quién debo "
            "buscar?"
        ),
        "ground_truth": (
            "Deberías buscar al profesional en psicología para recibir "
            "atención en crisis. Ellos te ayudarán a contener tus "
            "emociones, evaluar tu situación y determinar el siguiente "
            "paso, que podría ser una remisión a urgencias psicológicas o "
            "a un centro hospitalario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q90: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Cuántas sesiones de acompañamiento recibiré en el programa "
            "de primer grado?"
        ),
        "ground_truth": (
            "El número de sesiones dependerá del criterio del profesional "
            "en psicología que evaluará tu caso y determinará cuánto "
            "tiempo necesitas para superar la situación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q91: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿A quién remiten los casos de consumo de sustancias "
            "psicoactivas en el servicio universitario de salud?"
        ),
        "ground_truth": (
            "Los casos de consumo de sustancias psicoactivas son "
            "atendidos y pueden ser remitidos a EPS, urgencias "
            "psicológicas o centro hospitalario con área protegida según "
            "la situación."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q92: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuál es el objetivo principal de los talleres de "
            "herramientas psicosociales en la universidad?"
        ),
        "ground_truth": (
            "El objetivo principal de estos talleres es prevenir y "
            "promover estrategias psicosociales para manejar situaciones "
            "difíciles del día a día."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q93: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de apoyo recibiría un estudiante que está pasando "
            "por dificultades afectivas relacionadas con el suicidio?"
        ),
        "ground_truth": (
            "Un estudiante en esta situación sería remitido al servicio "
            "adecuado para su caso, como urgencias psicológicas o centro "
            "hospitalario con área protegida, dependiendo de la gravedad "
            "y necesidades específicas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q94: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de profesionales forman parte del equipo de "
            "Atención Psicosocial?"
        ),
        "ground_truth": "El equipo está compuesto por profesionales de la psicología.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q95: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda con problemas "
            "emocionales, ¿a quién puedo acudir según lo que dice aquí?"
        ),
        "ground_truth": (
            "Puedes buscar ayuda del equipo de Atención Psicosocial, "
            "formado por psicólogos profesionales."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q96: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuál es la ley que regula el ejercicio profesional de los "
            "psicólogos en Colombia?"
        ),
        "ground_truth": (
            "La Ley 1090 de 2006 y las demás normas vigentes regulan el "
            "ejercicio profesional de los psicólogos."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q97: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cómo puedo hacer para conseguir una cita con un psicólogo "
            "en la universidad?"
        ),
        "ground_truth": (
            "Puedes obtener citas tanto virtual como presencialmente, "
            "dependiendo de tus preferencias. Ambas opciones están "
            "reguladas por la Coordinación de Bienestar."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q98: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy estresado y necesito ayuda psicológica mientras "
            "estoy en el campus, ¿qué puedo hacer?"
        ),
        "ground_truth": (
            "Puedes buscar una cita presencial con un profesional de "
            "Atención Psicosocial. La Coordinación de Bienestar maneja la "
            "asignación de citas según tus necesidades."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q99: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Hay alguna diferencia entre las citas virtuales y "
            "presenciales en términos de cómo se gestionan?"
        ),
        "ground_truth": (
            "No hay diferencias significativas en el proceso de "
            "asignación de citas ni en las condiciones de atención para "
            "citas virtuales o presenciales. Ambas son reguladas por la "
            "Coordinación de Bienestar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q100: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de datos tengo que dar para recibir atención "
            "psicosocial en la universidad?"
        ),
        "ground_truth": (
            "Debes proporcionar datos personales sensibles y privados, "
            "necesarios para una atención integral."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q101: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda psicológica, ¿quién "
            "me va a decir qué información debo dar?"
        ),
        "ground_truth": (
            "La Coordinación de Bienestar te informará sobre los datos "
            "personales sensibles y privados que debes proporcionar para "
            "recibir la atención adecuada."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q102: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Cómo se manejan mis datos una vez que los doy a los "
            "profesionales de Atención Psicosocial?"
        ),
        "ground_truth": (
            "Los datos son tratados conforme a la Política de Tratamiento "
            "de Datos Personales de la Universidad Ean, establecida por "
            "Acuerdo No. 035 del 16 de diciembre de 2021 y actualizada "
            "mediante Acuerdo No. 023 de 2022."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q103: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tengo que hacer antes de recibir atención en el "
            "servicio universitario de salud?"
        ),
        "ground_truth": (
            "Debes dar tu consentimiento para el tratamiento de tus datos "
            "personales, lo cual implica verbalizar las condiciones del "
            "servicio y llenar un formulario digital."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q104: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito atención virtual, ¿qué "
            "pasos debo seguir?"
        ),
        "ground_truth": (
            "Primero debes autorizar el tratamiento de tus datos "
            "personales, luego proporcionar los datos requeridos para "
            "completar el consentimiento informado digitalmente. "
            "Finalmente, recibirás un correo electrónico con tu "
            "consentimiento para que lo firmes."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q105: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cómo se protege mi información personal en este servicio?",
        "ground_truth": (
            "Tu información personal está protegida por la Ley de Habeas "
            "Data y otras disposiciones legales. No se compartirá sin tu "
            "autorización previa."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q106: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cuál es el objetivo principal del protocolo de manejo "
            "psicológico según la introducción?"
        ),
        "ground_truth": (
            "El objetivo principal es estructurar un nuevo Protocolo de "
            "Manejo Psicológico a los Casos de Crisis basado en el "
            "Acuerdo No. 015 de 2023 y el Protocolo de Atención del "
            "Servicio de Atención Psicosocial."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q107: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿En qué página empieza la sección de Ruta de atención?",
        "ground_truth": "La sección de Ruta de atención comienza en la página 5.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q108: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda psicológica, ¿qué "
            "acuerdo menciona que debe seguirse para recibir asistencia?"
        ),
        "ground_truth": (
            "Deberías seguir el Acuerdo No. 015 de 2023 que establece las "
            "bases del nuevo Reglamento de Bienestar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q109: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Para qué sirve este protocolo en la universidad?",
        "ground_truth": (
            "Este protocolo ayuda a manejar situaciones psicológicas de "
            "crisis que pueden ser peligrosas para la salud mental y "
            "física de las personas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q110: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo a alguien que parece estar "
            "pasando por una situación difícil, ¿qué debería hacer según "
            "este protocolo?"
        ),
        "ground_truth": (
            "Deberías informar al equipo de Atención Psicosocial de la "
            "Universidad Ean sobre la situación ya que ellos están "
            "capacitados para manejar casos de crisis."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q111: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Quién está dirigido el protocolo de manejo psicológico?",
        "ground_truth": (
            "El protocolo está dirigido a los miembros del equipo de "
            "Atención Psicosocial y a todos los demás miembros de la "
            "comunidad universitaria de Ean."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q112: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué tipo de ayuda ofrece el equipo de Atención Psicosocial "
            "para los estudiantes?"
        ),
        "ground_truth": (
            "El equipo de Atención Psicosocial en la Universidad Ean "
            "proporciona acompañamiento y seguimiento especial a casos "
            "críticos, que incluyen situaciones con impacto clínico "
            "significativo o diagnósticos psicopatológicos."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q113: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y me siento abrumado por un problema "
            "personal grave, ¿qué debería hacer?"
        ),
        "ground_truth": (
            "Deberías buscar ayuda del equipo de Atención Psicosocial de "
            "la Universidad Ean, ya que ellos pueden proporcionar "
            "acompañamiento especializado para casos críticos como los "
            "tuyos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q114: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuándo se considera un caso como 'crítico' en el servicio "
            "de salud mental universitario?"
        ),
        "ground_truth": (
            "Un caso es considerado crítico cuando presenta impacto "
            "clínico significativo o cuando hay sospecha o diagnóstico "
            "psicopatológico previo por parte de un profesional "
            "calificado."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q115: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué tipo de casos requieren especialización adicional en salud mental?",
        "ground_truth": (
            "Los casos que requieren atención especializada incluyen "
            "violencia o discriminación, intervención en crisis de salud "
            "mental, intentos de suicidio y abuso de sustancias "
            "psicoactivas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q116: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "¿Qué sucede si detecto un caso crítico mientras estoy en el campus?",
        "ground_truth": (
            "Si encuentras un caso crítico como violencia o "
            "discriminación, intervención en crisis mental, intentos de "
            "suicidio u abuso de sustancias psicoactivas, debes derivar "
            "al estudiante al servicio de Atención Psicosocial para una "
            "atención integral."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q117: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo se manejan los casos críticos emocionales o "
            "psicológicos en la Universidad Ean?"
        ),
        "ground_truth": (
            "Los casos críticos son evaluados y atendidos por el servicio "
            "de Atención Psicosocial que brinda una atención integral, "
            "combinando acompañamiento psicológico con posibles "
            "derivaciones a especialistas en salud mental."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q118: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Para quién está hecho este protocolo de manejo psicológico?",
        "ground_truth": (
            "Este protocolo es para estudiantes, docentes, colaboradores "
            "y personal tercerizado de la Universidad Ean que necesiten "
            "apoyo psicológico inmediato."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q119: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y un estudiante me dice que necesita "
            "ayuda psicológica urgente, ¿qué debería hacer según este "
            "protocolo?"
        ),
        "ground_truth": (
            "Deberías brindarle la atención primaria necesaria para "
            "regular su comportamiento y luego remitirlo al proceso de "
            "atención psicológico externo si es necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q120: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué tipo de ayuda ofrece el Protocolo de Manejo Psicológico "
            "en situaciones de crisis?"
        ),
        "ground_truth": (
            "Ofrece la regulación conductual inmediata y, si es "
            "necesario, remite a un proceso de atención psicológica "
            "externa."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q121: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es una sustancia psicoactiva según el texto?",
        "ground_truth": (
            "Es cualquier sustancia que cuando se introduce en el cuerpo, "
            "ya sea por inhalación, ingestión u otra vía, altera cómo "
            "funciona el sistema nervioso central y puede causar "
            "dependencia física o mental."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q122: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Cómo afectan las drogas al cerebro de una persona?",
        "ground_truth": (
            "Las sustancias psicoactivas pueden cambiar la conciencia, el "
            "estado de ánimo y los procesos de pensamiento de quien las "
            "consume."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q123: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo a un amigo que parece estar "
            "usando drogas, ¿qué puedo entender sobre cómo esto afecta su "
            "cerebro?"
        ),
        "ground_truth": (
            "Podrías pensar que la sustancia que está consumiendo puede "
            "estar alterando su conciencia, estado de ánimo o "
            "pensamiento, y podría estar en riesgo de desarrollar "
            "dependencia física o mental."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q124: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué dice la Organización Mundial de la Salud sobre la salud mental?",
        "ground_truth": (
            "La OMS define la salud mental como un estado en el que una "
            "persona puede desarrollar su potencial, afrontar las "
            "tensiones de la vida, trabajar productivamente y contribuir "
            "a su comunidad."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q125: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cuáles son los efectos del consumo no controlado de "
            "sustancias psicoactivas?"
        ),
        "ground_truth": (
            "El consumo no controlado puede causar problemas en el día a "
            "día, deterioro físico, pérdida de productividad y afectación "
            "social."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q126: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en la universidad y veo que un amigo está teniendo "
            "dificultades por el uso excesivo de drogas, ¿qué aspectos de "
            "su vida podrían verse afectados según lo mencionado?"
        ),
        "ground_truth": (
            "Podrías observar que tu amigo tiene problemas para cumplir "
            "sus responsabilidades académicas, experimenta cambios en su "
            "comportamiento social y puede tener una disminución en su "
            "estado físico debido al consumo no controlado."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q127: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué es lo principal que busca la atención psicológica en la "
            "universidad?"
        ),
        "ground_truth": (
            "La atención psicológica en la universidad busca mejorar el "
            "bienestar mental y emocional de los estudiantes."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q128: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy estudiando en un campus y me siento muy triste e "
            "inquieto, no puedo concentrarme ni interactuar con mis "
            "compañeros, ¿qué tipo de situación podría estar "
            "experimentando?"
        ),
        "ground_truth": (
            "Podrías estar enfrentando una urgencia en salud mental que "
            "altera tus funciones psíquicas y desempeño habitual."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q129: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Cómo se define una urgencia en salud mental según el texto?",
        "ground_truth": (
            "Una urgencia en salud mental es una situación transitoria "
            "que interrumpe las funciones psíquicas, altera el desempeño "
            "habitual y requiere atención inmediata debido al alto nivel "
            "de padecimiento."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q130: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué define el suicidio según la OMS?",
        "ground_truth": "El suicidio es definido como el acto deliberado de quitarse la vida.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q131: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo a un estudiante que parece estar "
            "en una situación difícil, ¿qué tipo de vulnerabilidad podría "
            "tener según su etapa de desarrollo?"
        ),
        "ground_truth": (
            "Los adolescentes tienen vulnerabilidades particulares debido "
            "a su etapa de desarrollo, lo que puede hacerlos más "
            "propensos a problemas de salud mental."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q132: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué consecuencias pueden tener la violencia física según la OMS?",
        "ground_truth": (
            "La violencia física puede causar traumatismos, daños "
            "psicológicos, problemas de desarrollo o incluso la muerte."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q133: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué consecuencias puede tener una violencia sexual según la OMS?",
        "ground_truth": (
            "Puede resultar en traumatismo, daños psicológicos, problemas "
            "de desarrollo o incluso la muerte."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q134: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo que alguien necesita ayuda "
            "relacionada con un caso de violencia sexual, ¿qué protocolo "
            "debería seguir?"
        ),
        "ground_truth": (
            "Deberías acercarte a los servicios de salud del campus para "
            "recibir orientación basada en la Resolución 0459 de 2012 "
            "sobre el Protocolo de Atención Integral en Salud para "
            "Víctimas de Violencia Sexual."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q135: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "¿Cuáles son las características principales de la violencia de género?",
        "ground_truth": (
            "La violencia de género se basa en relaciones asimétricas de "
            "poder que valoran lo masculino sobre lo femenino, afectando "
            "gravemente a las víctimas desde el punto de vista físico, "
            "mental y emocional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q136: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es considerado violencia sexual según la Resolución 0459 del 2012?",
        "ground_truth": (
            "La violencia sexual incluye todo acto sexual no deseado, "
            "intentos de consumar un acto sexual, comentarios o "
            "insinuaciones sexuales no deseadas y el uso comercial o "
            "cualquier otro tipo de explotación de la sexualidad de una "
            "persona."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q137: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y alguien me toca sin mi "
            "consentimiento, ¿qué tipo de violencia podría ser?"
        ),
        "ground_truth": (
            "Podría considerarse un acto de violencia sexual ya que "
            "incluye cualquier contacto físico no deseado con "
            "intencionalidad sexual."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q138: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Cómo se define la violación en el contexto proporcionado?",
        "ground_truth": (
            "La violación es una forma de violencia sexual donde el "
            "agresor utiliza fuerza o amenaza para realizar un acto "
            "sexual no deseado con la víctima."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q139: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es la violencia sexual según lo descrito?",
        "ground_truth": (
            "La violencia sexual es usar fuerza o amenazar con ella para "
            "realizar actos sexuales sin el consentimiento de la víctima."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q140: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "Si alguien me golpea en el campus, ¿qué tipo de violencia es esto?",
        "ground_truth": (
            "Eso sería un ejemplo de violencia física ya que implica el "
            "uso de fuerza para causar daño o malestar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q141: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "¿Cómo se puede ejercer la violencia psicológica en una relación?",
        "ground_truth": (
            "La violencia psicológica puede manifestarse a través de "
            "humillaciones, rechazos, aislamientos y otras formas que "
            "afecten negativamente el desarrollo personal o la salud "
            "mental."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q142: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué significa abuso sexual según lo que se explica?",
        "ground_truth": (
            "El abuso sexual es cuando alguien con más poder o ventaja "
            "aprovecha esa posición para cometer un delito sexual contra "
            "otra persona."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q143: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo a alguien que parece estar "
            "siendo manipulado por otro para tener relaciones sexuales, "
            "¿qué tipo de violencia podría ser esto?"
        ),
        "ground_truth": (
            "Podría tratarse de explotación sexual, donde la víctima es "
            "vista como una mercancía y utilizada por otra persona para "
            "su propio beneficio."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q144: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo se diferencia el abuso sexual de la explotación sexual "
            "según lo explicado?"
        ),
        "ground_truth": (
            "El abuso sexual implica que alguien con más poder o ventaja "
            "comete un delito sexual, mientras que la explotación sexual "
            "es cuando la víctima es vista como una mercancía y utilizada "
            "por otra persona para su propio beneficio."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q145: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es lo que el código penal colombiano define como hostigamiento?",
        "ground_truth": (
            "El hostigamiento según la Ley 599 de 2000 en Colombia "
            "implica promover o instigar actos acosadores con el objetivo "
            "de causar daño físico o emocional a una persona o grupo por "
            "razones de raza, etnia, religión, nacionalidad, ideología "
            "política, sexo, orientación sexual o discapacidad."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q146: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo que un estudiante está siendo "
            "hostigado por su orientación sexual, ¿qué tipo de daño "
            "podría estar experimentando según la definición legal?"
        ),
        "ground_truth": (
            "Según la Ley 599 de 2000 en Colombia, el estudiante puede "
            "estar experimentando daño físico o emocional debido al acoso "
            "basado en su orientación sexual."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q147: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué elementos son necesarios para que se considere "
            "hostigamiento según la ley colombiana mencionada?"
        ),
        "ground_truth": (
            "Para considerar un acto como hostigamiento, es necesario que "
            "haya promoción o instigación de comportamientos acosadores "
            "con el propósito de causar daño físico o emocional a una "
            "persona por razones específicas como raza, etnia, religión, "
            "nacionalidad, ideología política, sexo, orientación sexual u "
            "otra causa de discriminación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q148: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué tipos de violencia incluye el bullying según la ley?",
        "ground_truth": (
            "El bullying incluye agresiones, intimidación, humillaciones, "
            "ridiculizaciones, difamaciones, coacciones y aislamiento "
            "deliberado. También abarca amenazas o incitación a la "
            "violencia y cualquier forma de maltrato psicológico, verbal "
            "o físico, así como el uso de medios electrónicos para estas "
            "acciones."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q149: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo se define la relación entre los agresores y las "
            "víctimas en casos de bullying?"
        ),
        "ground_truth": (
            "La ley establece que el bullying ocurre cuando un estudiante "
            "o varios estudiantes realizan conductas negativas contra "
            "otro estudiante con quien tienen una relación de poder "
            "asimétrica."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q150: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué medidas tomarías si ves a un compañero siendo "
            "intimidado en el campus?"
        ),
        "ground_truth": (
            "Si veo que alguien está siendo intimidado, según la ley, "
            "debería informar este incidente para prevenir y mitigar la "
            "violencia escolar. Esto ayudaría a proteger al estudiante "
            "víctima del bullying."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q151: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es una crisis según lo que se describe?",
        "ground_truth": (
            "Una crisis es cuando alguien tiene una reacción emocional o "
            "conductual fuerte debido a un evento importante en su vida, "
            "como si algo estuviera interrumpiendo su equilibrio normal."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q152: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo que un compañero está muy triste "
            "porque no puede alcanzar sus objetivos académicos, ¿qué "
            "podría estar pasando con él?"
        ),
        "ground_truth": (
            "Podría estar experimentando una crisis debido a la "
            "disrupción de su equilibrio emocional y psicológico por "
            "enfrentar obstáculos en sus metas o expectativas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q153: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo funciona el proceso para ayudar a alguien que está "
            "pasando por dificultades?"
        ),
        "ground_truth": (
            "El proceso comienza identificando la situación, luego se "
            "define qué tipo de ayuda es necesaria, se acompaña al "
            "individuo durante este tiempo, se sigue su progreso y "
            "finalmente se cierra el caso una vez resuelto."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q154: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué hace el profesional de psicología en la valoración inicial?",
        "ground_truth": (
            "El profesional evalúa al consultante o persona referenciada "
            "para determinar su estado mental y de conciencia."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q155: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si una persona necesita ayuda pero no está en el espacio "
            "designado, ¿qué hace el profesional de psicología?"
        ),
        "ground_truth": (
            "El profesional acude al lugar donde se encuentra la persona "
            "para iniciar la atención, asegurando su integridad y "
            "confidencialidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q156: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Dónde comienza la atención si una persona presenta una "
            "situación urgente dentro de la institución?"
        ),
        "ground_truth": (
            "La atención comienza en el espacio designado para prestar el "
            "servicio, o el profesional acude al lugar donde se encuentra "
            "la persona si es necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q157: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué es lo más importante al hacer el primer contacto con "
            "alguien en crisis emocional?"
        ),
        "ground_truth": (
            "Lo más importante es establecer empatía y comprensión para "
            "que la persona sienta que es escuchada, aceptada y "
            "comprendida."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q158: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué sucede cuando una persona se siente escuchada durante "
            "un primer contacto psicológico?"
        ),
        "ground_truth": (
            "Cuando una persona en crisis emocional se siente escuchada, "
            "esto puede ayudar a disminuir la intensidad de su ansiedad."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q159: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Estoy en el campus y veo a alguien que parece estar pasando "
            "por un momento difícil. ¿Qué podría hacer según las "
            "recomendaciones para realizar un primer contacto "
            "psicológico?"
        ),
        "ground_truth": (
            "Podrías acercarte a esa persona, escucharla activamente y "
            "mostrar empatía sin juzgar su situación para ayudarla a "
            "sentirse comprendida y menos sola."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q160: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué se hace después de asegurar que una persona está "
            "físicamente segura?"
        ),
        "ground_truth": (
            "Se realiza un examen mental para explorar la conciencia, el "
            "lenguaje, la memoria, los pensamientos, el juicio, las "
            "emociones, la percepción y la conducta."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q161: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si veo a alguien en el campus que parece confundido sobre "
            "dónde está o qué día es, ¿qué podría estar sufriendo?"
        ),
        "ground_truth": (
            "Este tipo de confusión puede ser un indicador de problemas "
            "mentales como una crisis psicótica o condiciones que afectan "
            "la percepción y la ubicación en tiempo y espacio."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q162: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué aspectos del bienestar mental se evalúan para "
            "determinar si alguien está en peligro?"
        ),
        "ground_truth": (
            "Se examinan signos de riesgo de suicidio, depresión, "
            "maltrato, violencia sexual y consumo de sustancias "
            "psicoactivas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q163: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué tengo que hacer si noto signos de depresión en un amigo?",
        "ground_truth": (
            "Debes realizar una evaluación para determinar si tu amigo "
            "está en riesgo de suicidio o tiene cuadro afectivo depresivo "
            "y luego registrar el caso en la historia clínica del "
            "sistema."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q164: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué información necesito incluir al reportar un examen mental?",
        "ground_truth": (
            "Incluyes los datos básicos del paciente, el motivo de "
            "consulta, las situaciones desencadenantes, antecedentes "
            "personales y familiares, además del informe del examen "
            "mental realizado."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q165: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Estoy en el campus y un estudiante me dice que está tenso "
            "por problemas familiares. ¿Qué hago?"
        ),
        "ground_truth": (
            "Debes evaluar al estudiante para ver si presenta riesgos "
            "como maltrato o consumo de sustancias psicoactivas, además "
            "de registrar toda la información relevante en su historia "
            "clínica."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },
]


# ── Helpers para análisis post-eval ──────────────────────────────────────────
def summarize_dataset():
    """Imprime un resumen del balance del dataset."""
    from collections import Counter
    types  = Counter(item["type"]       for item in TEST_DATASET)
    hops   = Counter(item["hops"]       for item in TEST_DATASET)
    srcs   = Counter(item["source"]     for item in TEST_DATASET)
    diffs  = Counter(item["difficulty"] for item in TEST_DATASET)
    print(f"Total preguntas : {len(TEST_DATASET)}")
    print(f"Por tipo        : {dict(types)}")
    print(f"Por nº de hops  : {dict(hops)}")
    print(f"Por dificultad  : {dict(diffs)}")
    print(f"Por fuente PDF  : {dict(srcs)}")
    multi_hop = sum(1 for i in TEST_DATASET if i["hops"] >= 2)
    print(f"Multi-hop (>=2) : {multi_hop}/{len(TEST_DATASET)} "
          f"({100*multi_hop/len(TEST_DATASET):.0f}%)")


if __name__ == "__main__":
    summarize_dataset()

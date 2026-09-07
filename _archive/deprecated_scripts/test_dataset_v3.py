"""
test_dataset_v6.py — Dataset de evaluación generado automáticamente.

Generado por: build_external_dataset.py
Fecha:        20260523_092057
Fuentes:      carpeta db_externos/ (3 PDFs)

  - prueba1: 21 preguntas (10 easy, 11 medium)
  - prueba2: 60 preguntas (32 easy, 28 medium)
  - prueba3: 51 preguntas (26 easy, 25 medium)

Total: 132 preguntas (68 easy, 64 medium)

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
    from test_dataset_v6 import TEST_DATASET
    # En evaluate_ragas.py: reemplazar TEST_DATASET por este módulo
"""

TEST_DATASET = [

    # ── Q1: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cómo puedo enviar mi incapacidad médica para que me la "
            "validen en la Universidad Ean?"
        ),
        "ground_truth": (
            "Debes enviar tu incapacidad médica a través del correo "
            "electrónico institucional designado para este propósito."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q2: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Estoy en el campus y necesito justificar una ausencia por un "
            "problema de salud. ¿Qué debo hacer?"
        ),
        "ground_truth": (
            "Deberías presentar tu certificado médico que demuestre la "
            "incapacidad para asistir a clases, ya sea por problemas "
            "médicos o odontológicos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q3: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Cuál es el proceso para que mi incapacidad médica sea "
            "validada en la Universidad Ean?"
        ),
        "ground_truth": (
            "Primero debes enviar tu certificado médico a través del "
            "correo electrónico institucional. Luego, se verificará si "
            "cumple con los requisitos de validez y, si todo está "
            "correcto, recibirás una validación a través del software "
            "institucional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q4: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué características debe tener un documento médico para que "
            "sea válido según las reglas de la Universidad Ean?"
        ),
        "ground_truth": (
            "Un documento médico debe incluir un número consecutivo, una "
            "marca de agua y la firma del médico responsable."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q5: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si un estudiante presenta un documento con inconsistencias, "
            "¿qué acciones se deben tomar?"
        ),
        "ground_truth": (
            "El Servicio Médico notificará inmediatamente a la "
            "Coordinación de Bienestar Universitario y a la Facultad "
            "respectiva para que se realice el trámite correspondiente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q6: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué tipo de documentos no puede expedir el Servicio Médico "
            "de la Universidad Ean?"
        ),
        "ground_truth": (
            "El Servicio Médico no está autorizado para emitir "
            "incapacidades médicas, constancias o certificaciones que "
            "justifiquen la ausencia de un estudiante a sus actividades "
            "académicas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q7: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué información debe incluir un certificado de incapacidad "
            "según las normas legales?"
        ),
        "ground_truth": (
            "Un certificado de incapacidad debe tener el nombre completo "
            "e identificación del paciente, diagnóstico con código "
            "CIE-10, días de incapacidad con fechas específicas y la "
            "firma, registro profesional y sello del médico o odontólogo."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q8: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en el campus y necesito presentar una incapacidad "
            "para convalidación interna, ¿qué documentos adicionales "
            "podría tener que entregar?"
        ),
        "ground_truth": (
            "Además del certificado de incapacidad, podrías tener que "
            "entregar la historia clínica si la allegas voluntariamente y "
            "otros documentos como formulaciones médicas o "
            "recomendaciones."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q9: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cuál es el marco legal que rige la protección de datos "
            "personales en salud?"
        ),
        "ground_truth": (
            "El marco legal incluye la Ley 1581 de 2012 y el Decreto 1074 "
            "de 2015, así como otras normativas vigentes relacionadas con "
            "la protección de datos personales."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q10: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué información debe incluir un certificado médico para ser "
            "válido en la Universidad Ean?"
        ),
        "ground_truth": (
            "Un certificado médico debe tener el nombre completo y "
            "membrete de la institución, el código REPS, el nombre del "
            "profesional que lo expide con su número de registro médico, "
            "firma y sello, además de los datos completos del estudiante "
            "sin correcciones."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q11: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy en el campus y necesito entregar un certificado "
            "médico para una incapacidad, ¿qué detalles específicos debe "
            "tener este documento?"
        ),
        "ground_truth": (
            "El certificado debe incluir la fecha de inicio y "
            "finalización de la incapacidad, su duración total en números "
            "y letras, el diagnóstico principal con código CIE-10, y si "
            "es particular, debe acompañarse de una historia clínica."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q12: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué pasa si un estudiante necesita validar una incapacidad "
            "médica que fue expedida fuera del país?"
        ),
        "ground_truth": (
            "Para certificados médicos expedidos en el exterior, se deben "
            "seguir los mismos requisitos mencionados anteriormente y "
            "adicionalmente debe incluirse la historia clínica "
            "complementaria."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q13: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Qué debe incluir un certificado de incapacidad emitido en otro país?",
        "ground_truth": (
            "Un certificado de incapacidad emitido en otro país debe ser "
            "traducido al español y describir el diagnóstico con su "
            "código correspondiente del CIE-10."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q14: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si estoy fuera del campus y tengo una enfermedad, ¿cómo "
            "puedo enviar mi certificado de incapacidad?"
        ),
        "ground_truth": (
            "Debes informar y remitir tu certificado de incapacidad al "
            "correo designado para este fin dentro de los 60 días "
            "calendario posteriores a la fecha en que terminó tu "
            "incapacidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q15: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué sucede si no envío mi certificado de incapacidad dentro "
            "del plazo establecido?"
        ),
        "ground_truth": (
            "Si no lo envías dentro de los 60 días, el Servicio Médico no "
            "podrá validar tu certificado y no se considerará válido para "
            "justificar ausencias académicas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q16: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Cuánto tiempo tengo para enviar una incapacidad médica al "
            "Servicio Médico después de que me enfermo?"
        ),
        "ground_truth": (
            "Debes enviar tu incapacidad dentro del plazo establecido por "
            "el Servicio Médico, ya que si no lo haces a tiempo, la "
            "incapacidad será considerada como no válida."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q17: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si necesito más información para validar mi incapacidad "
            "médica, ¿qué debo hacer?"
        ),
        "ground_truth": (
            "El Servicio Médico te contactará por correo electrónico si "
            "necesita más información y tendrás tres días hábiles desde "
            "la recepción del correo para proporcionarla."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q18: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "¿Qué sucede si no aporto los documentos adicionales que me "
            "solicitan en relación con mi incapacidad médica?"
        ),
        "ground_truth": (
            "Si no entregas los documentos solicitados, se entenderá que "
            "has desistido de la solicitud y podrías enfrentar medidas "
            "disciplinarias por parte de tu facultad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q19: [EASY] Directa — fuente: prueba1 ──
    {
        "question": "¿Cuánto tiempo tardan en revisar una solicitud si viene del extranjero?",
        "ground_truth": "El tiempo de revisión no supera los 5 días hábiles.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q20: [MEDIUM] Inferencia/escenario — fuente: prueba1 ──
    {
        "question": (
            "Si necesito un certificado médico y me dicen que requiere "
            "verificación con fuentes externas, ¿qué podría pasar con mi "
            "solicitud?"
        ),
        "ground_truth": (
            "La solicitud será escalada a la Coordinación de Bienestar "
            "para su análisis y gestión adicional, lo que puede extender "
            "el tiempo de respuesta dependiendo del caso."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba1", "difficulty": "medium",
    },

    # ── Q21: [EASY] Directa — fuente: prueba1 ──
    {
        "question": (
            "¿Qué consecuencias hay si presento un certificado médico "
            "falso en la universidad?"
        ),
        "ground_truth": (
            "La presentación o uso indebido de certificados médicos "
            "falsos puede resultar en una falta disciplinaria grave, "
            "aplicación del régimen interno y notificación a las "
            "autoridades competentes."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba1", "difficulty": "easy",
    },

    # ── Q22: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cuál es el propósito principal del protocolo de Atención Psicosocial?",
        "ground_truth": (
            "El protocolo tiene como objetivo fortalecer permanentemente "
            "los programas que contribuyen a la formación integral de los "
            "miembros de la comunidad universitaria en sus dimensiones "
            "humanas, físicas y psicoafectivas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q23: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué aspectos incluye el servicio de Atención Psicosocial "
            "según lo mencionado?"
        ),
        "ground_truth": (
            "El servicio abarca fortalecimiento de habilidades humanas "
            "integradas a la formación curricular, atención en salud "
            "integral, atención psicosocial y contribución a los "
            "principios inherentes al ser eanista."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q24: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Qué sucede si necesito ayuda psicológica mientras estoy en el campus?",
        "ground_truth": (
            "Puedes recibir atención personalizada, seguimiento y "
            "acompañamiento psicológico según lo establecido en el "
            "protocolo de Atención Psicosocial."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q25: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuántas sesiones máximo puedo recibir como estudiante "
            "durante un semestre?"
        ),
        "ground_truth": (
            "Puedes recibir hasta cuatro sesiones por persona durante "
            "cada semestre en el servicio de Atención Psicosocial."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q26: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "Si necesito más de seis sesiones, ¿qué pasa?",
        "ground_truth": (
            "Los casos que requieren más de seis sesiones serán evaluados "
            "conjuntamente entre la Coordinación de Bienestar y el "
            "profesional de psicología a cargo para determinar si es "
            "conveniente generar otras sesiones."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q27: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de ayuda me dará un psicólogo en las sesiones del "
            "servicio de Atención Psicosocial?"
        ),
        "ground_truth": (
            "Los profesionales te escucharán y orientarán sobre cambios "
            "de comportamiento que reduzcan tu malestar, pero no "
            "realizarán terapia ni tratarán casos psicopatológicos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q28: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué información debe proporcionar una persona cuando abre "
            "su historia clínica en el servicio de Atención Psicosocial?"
        ),
        "ground_truth": (
            "Una persona debe informar si ha recibido o está recibiendo "
            "tratamiento psicológico, psiquiátrico o cualquier otro tipo "
            "de tratamiento al momento de abrir su historia clínica."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q29: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Cuál es el objetivo principal del seguimiento psicosocial "
            "en la Universidad EAN?"
        ),
        "ground_truth": (
            "El objetivo principal es orientar a la comunidad eanista "
            "frente a situaciones que implican validación del estado de "
            "ánimo y motivar un espacio de seguimiento y bienestar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q30: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de ayuda se ofrece durante el seguimiento "
            "psicosocial si una persona necesita remisión a servicios "
            "externos?"
        ),
        "ground_truth": (
            "Se realiza la remisión a entidades como SISVECOS para "
            "situaciones relacionadas con conducta suicida y SIVIM para "
            "casos de violencia intrafamiliar, maltrato infantil o "
            "violencia sexual."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q31: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿A quién pueden remitir los estudiantes desde el servicio de "
            "acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "Los estudiantes pueden ser remitidos a entidades externas "
            "como SISVECOS y SIVIM, dependiendo del tipo de caso que "
            "estén manejando."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q32: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede si un estudiante necesita ayuda adicional "
            "después de recibir el acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "Si un estudiante requiere una intervención clínica más "
            "específica, se establecerán rutas para remitirlo a servicios "
            "especializados."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q33: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué es lo primero que debe hacer un estudiante antes de "
            "comenzar el servicio de acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "Antes de iniciar cualquier proceso en el servicio de "
            "acompañamiento psicosocial, se requiere firmar el "
            "consentimiento informado."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q34: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de apoyo se puede dar a los familiares del "
            "estudiante o colaborador en la consulta inicial?"
        ),
        "ground_truth": (
            "Se puede brindar acompañamiento psicológico si el problema "
            "del estudiante o colaborador está relacionado con sus "
            "dinámicas familiares, según lo determine el profesional en "
            "psicología."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q35: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Quiénes son considerados como familiares para recibir "
            "atención psicológica?"
        ),
        "ground_truth": (
            "Se incluyen padres, cuidadores, hijos y cónyuge. También se "
            "puede atender a otros miembros del núcleo familiar en casos "
            "especiales."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q36: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede si un estudiante llega al servicio de salud "
            "universitaria muy alterado emocionalmente?"
        ),
        "ground_truth": (
            "El profesional en psicología realizará la contención "
            "emocional y evaluará el caso para determinar el siguiente "
            "paso, que podría ser remisión a una EPS, urgencias "
            "psicológicas o incluso un centro hospitalario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q37: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de problemas pueden atender en el servicio de "
            "salud mental de la universidad?"
        ),
        "ground_truth": (
            "El servicio puede ayudar con cosas como el consumo de "
            "drogas, trastornos mentales, violencia y dificultades "
            "emocionales relacionadas con el suicidio."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q38: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Qué es lo que buscan lograr con los talleres en la universidad?",
        "ground_truth": (
            "Los talleres tienen como objetivo principal prevenir "
            "problemas psicosociales y promover estrategias para manejar "
            "situaciones difíciles en el día a día."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q39: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cómo se puede recibir atención en el servicio de salud "
            "mental, virtualmente o presencialmente?"
        ),
        "ground_truth": (
            "Se pueden hacer citas tanto por internet como en persona. "
            "Ambas opciones tienen las mismas reglas para asignar citas y "
            "condiciones de atención."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q40: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cómo puedo hacer una cita para la atención psicosocial?",
        "ground_truth": (
            "Puedes agendar citas tanto virtuales como presenciales, y el "
            "proceso de asignación de citas será regulado por la "
            "Coordinación de Bienestar."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q41: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué datos necesitan los profesionales en Atención "
            "Psicosocial para brindar una atención integral?"
        ),
        "ground_truth": (
            "Necesitarán tus datos personales sensibles y privados, que "
            "debes proporcionar voluntariamente para poder recibir la "
            "ayuda necesaria."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q42: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede si estoy en el campus y necesito hacer una cita "
            "de atención psicosocial pero no tengo mi correo electrónico "
            "institucional a mano?"
        ),
        "ground_truth": (
            "Deberás entregar tus datos personales al profesional durante "
            "tu primera consulta para que puedan diligenciar un "
            "consentimiento informado digital, que luego deberías firmar "
            "en tu correo electrónico institucional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q43: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuándo puedo programar una cita con un profesional de "
            "Atención Psicosocial?"
        ),
        "ground_truth": (
            "Puedes agendar citas lunes a viernes de 7:00 am a 9:00 pm y "
            "sábados de 7:00 am a 1:00 pm."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q44: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Qué pasa si quiero hacer una cita virtual pero uso mi correo personal?",
        "ground_truth": (
            "Si usas tu correo personal para la cita virtual, el "
            "profesional te contactará para que ingreses con tu correo "
            "institucional y así validar que eres parte de la comunidad "
            "universitaria."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q45: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Cuál es la diferencia entre una atención presencial y una virtual?",
        "ground_truth": (
            "La atención presencial se realiza en las instalaciones de la "
            "Universidad Ean, mientras que la virtual requiere tener tu "
            "cámara encendida durante toda la consulta para mantener "
            "confidencialidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q46: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cómo puedo confirmar mi identidad como estudiante para usar "
            "los servicios de salud en línea?"
        ),
        "ground_truth": (
            "Debes ingresar usando tu correo institucional para que se "
            "pueda verificar que eres parte de la comunidad universitaria "
            "EAN."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q47: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si quiero cambiar a otro psicólogo, ¿qué tengo que hacer y "
            "qué restricciones hay?"
        ),
        "ground_truth": (
            "Puedes solicitar el cambio de profesional, pero debes "
            "continuar con este último y completar las sesiones "
            "pendientes desde tu última cita. Además, no podrás tener más "
            "de un psicólogo al mismo tiempo."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q48: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué pasa si me enfermo y no puedo asistir a mi cita programada?",
        "ground_truth": (
            "Debes cancelar la cita con mínimo 8 horas de anticipación "
            "ingresando al correo electrónico que usaste para agendarla, "
            "buscando la notificación del Bienestar Universitario y allí "
            "reprogramar o cancelar tu cita."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q49: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cómo puedo cancelar una cita si ya no puedo asistir?",
        "ground_truth": (
            "Para cancelar una cita debes ingresar a tu correo "
            "electrónico registrado cuando agendaste la cita y buscar la "
            "notificación enviada por Bienestar. Allí encontrarás las "
            "opciones para reprogramar o cancelar."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q50: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Qué sucede si no asisto a tres sesiones consecutivas?",
        "ground_truth": (
            "Si faltas a dos sesiones, recibirás una llamada del "
            "profesional que te atiende. Después de tres inasistencias "
            "sin justificación, se entenderá que ya no quieres los "
            "servicios y tendrás que esperar 30 días para solicitar otra "
            "cita."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q51: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Dónde puedo encontrar la disponibilidad de citas con psicólogos?",
        "ground_truth": (
            "Puedes ver la disponibilidad de citas en el calendario de "
            "reservas disponible a través del correo institucional. Esto "
            "se puede hacer ingresando a la página web de Bienestar o "
            "usando la aplicación Bienestar Ean."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q52: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué información se proporciona al consultante durante el encuadre?",
        "ground_truth": (
            "Durante el encuadre, se le informa sobre el Protocolo de "
            "Acompañamiento Psicosocial y se diligencia el consentimiento "
            "informado. También se identifican necesidades de atención y "
            "motivos de consulta, además de establecer los objetivos de "
            "intervención."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q53: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cómo se realiza el seguimiento en casos especiales o urgentes?",
        "ground_truth": (
            "Los casos considerados como especiales o de urgencia tienen "
            "un seguimiento dentro de las 48 horas después de enviar la "
            "remisión a entidades externas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q54: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué métodos se pueden usar para realizar el seguimiento en "
            "los procesos de acompañamiento psicológico?"
        ),
        "ground_truth": (
            "El seguimiento puede hacerse mediante llamadas telefónicas, "
            "correos electrónicos o encuentros personales o virtuales."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q55: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuánto tiempo máximo tengo que esperar para recibir una "
            "respuesta después de enviar una remisión en casos urgentes?"
        ),
        "ground_truth": (
            "Tienes que esperar un máximo de 48 horas para recibir una "
            "respuesta después de haber enviado la remisión."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q56: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda psicosocial, ¿cuánto "
            "tiempo durará mi primera sesión con el profesional?"
        ),
        "ground_truth": (
            "Tu primera sesión con un profesional de atención psicosocial "
            "durará hasta 50 minutos. Incluye 10 minutos para la "
            "bienvenida, diligenciamiento del consentimiento informado y "
            "manejo de datos personales; otros 10 minutos para establecer "
            "confianza y explicar el proceso; y los últimos 30 minutos "
            "para evaluar tu situación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q57: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuánto tiempo se dedica a la documentación después de cada "
            "sesión de acompañamiento psicosocial?"
        ),
        "ground_truth": (
            "Después de cada sesión, se dedican 10 minutos adicionales "
            "para hacer seguimiento y completar los formularios "
            "correspondientes."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q58: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué pasa si no firmo el consentimiento informado antes de "
            "mi primera consulta?"
        ),
        "ground_truth": (
            "No podrás comenzar la atención hasta que firmes el documento "
            "de consentimiento informado."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q59: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda psicológica, ¿cuántas "
            "sesiones puedo tener por semestre si mi problema cambia?"
        ),
        "ground_truth": (
            "Puedes tener cuatro (4) sesiones por semestre siempre que tu "
            "motivo de consulta sea diferente cada vez."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q60: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué sucede después de completar las sesiones de "
            "acompañamiento para los familiares en primer grado de "
            "consanguinidad?"
        ),
        "ground_truth": (
            "Una vez finalizadas las sesiones, se hará una remisión a la "
            "entidad prestadora de salud para continuar con atención "
            "psicológica si lo deseas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q61: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cuántas veces puedo usar el servicio de atención "
            "psicológica si soy familiar de un estudiante?"
        ),
        "ground_truth": (
            "Solo puedes utilizar este servicio una vez, con hasta cuatro "
            "sesiones máximas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q62: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "Si no contesto la llamada del profesional en los 10 minutos "
            "antes de mi cita, qué sucede?"
        ),
        "ground_truth": (
            "Tu cita se considerará cancelada si no respondes a la "
            "llamada del profesional dentro de los primeros 10 minutos."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q63: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué pasa si falto a dos citas seguidas sin cancelarlas ni "
            "justificarlas?"
        ),
        "ground_truth": (
            "El psicólogo te contactará por correo electrónico o a través "
            "de la plataforma de comunicación oficial de la universidad "
            "para informarte sobre tu inasistencia y recordarte la "
            "importancia de cancelar o asistir a las citas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q64: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué pasa si no asisto a dos sesiones seguidas sin cancelar?",
        "ground_truth": (
            "Si no asistes a dos sesiones consecutivas sin cancelar o "
            "justificar, recibirás un correo de Atención Psicosocial "
            "informándote que no podrás acceder al servicio durante 30 "
            "días después de la última cita agendada."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q65: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Qué sucede si falto a más de dos sesiones seguidas?",
        "ground_truth": (
            "Si faltas a más de dos sesiones consecutivas, recibirás una "
            "llamada telefónica para entender por qué no pudiste asistir. "
            "Luego, se te enviará un correo electrónico indicando que "
            "debes contactar al profesional tratante antes del "
            "agendamiento de la próxima cita."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q66: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué ocurre si sigo agendando citas sin asistencia después "
            "de recibir una llamada?"
        ),
        "ground_truth": (
            "Si continúas agendando citas sin asistir, tu caso será "
            "presentado a la Coordinación de Bienestar y a la Dirección "
            "de Experiencia Estudiantil para un análisis más detallado."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q67: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Cómo se envía el formulario para aceptar el tratamiento de "
            "datos personales?"
        ),
        "ground_truth": (
            "Los profesionales en psicología deben enviar a sus "
            "consultantes un link donde pueden aceptar el tratamiento de "
            "sus datos personales, ingresar con su cuenta institucional y "
            "diligenciar información como número de documento, correo "
            "electrónico y teléfono."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q68: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Qué ocurre si alguien no asiste a una cita pero ya la agendó?",
        "ground_truth": (
            "Si un consultante omite la cita sin asistencia pero ha "
            "realizado el agendamiento, se expondrá el caso a la "
            "Coordinación de Bienestar y a la Dirección de Experiencia "
            "Estudiantil para su análisis."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q69: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Quién envía las encuestas de satisfacción después de las citas?",
        "ground_truth": (
            "El profesional encargado del correo de Atención Psicosocial "
            "enviará la encuesta de satisfacción a los consultantes que "
            "asistieron a sus citas el sábado correspondiente a la semana "
            "del encuentro."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q70: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué pasa si un estudiante me cuenta algo muy grave sobre su "
            "vida durante una sesión?"
        ),
        "ground_truth": (
            "Si un estudiante te revela información que puede poner en "
            "peligro su vida, debes romper el secreto profesional según "
            "la ley. Pero normalmente todo lo que se dice es "
            "confidencial."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q71: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Quién tiene acceso a los reportes de Atención Psicosocial?",
        "ground_truth": (
            "Los reportes solo pueden ser vistos por profesionales de "
            "psicología, la Dirección de Experiencia Estudiantil y la "
            "Coordinación de Bienestar. Nadie más."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q72: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Qué información se debe incluir en cada historia clínica?",
        "ground_truth": (
            "En cada sesión, debes anotar el motivo por el que el "
            "estudiante te busca, los objetivos de la sesión, las "
            "estrategias usadas y cualquier avance o información "
            "importante. También debes adjuntar documentos relevantes si "
            "es necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q73: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué información se debe consignar en la historia clínica "
            "durante cada consulta?"
        ),
        "ground_truth": (
            "Se deben anotar el motivo por el que el estudiante busca "
            "atención, lo realizado durante la sesión y cómo esto está "
            "relacionado con los objetivos de la consulta. También es "
            "necesario adjuntar documentos relevantes del caso."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q74: [EASY] Directa — fuente: prueba2 ──
    {
        "question": (
            "¿Qué debe hacerse si un profesional termina su vínculo "
            "laboral en el Servicio de Atención Psicosocial?"
        ),
        "ground_truth": (
            "La Coordinación de Bienestar solicitará que se retire al "
            "profesional del sistema y que se le quite el acceso."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q75: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Cuál es el proceso para solicitar un certificado de "
            "asistencia si eres estudiante en la Universidad EAN?"
        ),
        "ground_truth": (
            "Debes enviar una solicitud por correo electrónico al "
            "profesional con copia a "
            "atencionpsicosocial@universidadean.edu.co y "
            "bienestaruniversitario@universidadean.edu.co, incluyendo tu "
            "nombre completo, número de identificación y programa "
            "académico."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q76: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cómo se puede solicitar un documento en la Universidad Ean?",
        "ground_truth": (
            "Para solicitar un documento, debes llenar una solicitud con "
            "tu nombre completo y número de identificación. Si eres "
            "estudiante, también necesitas incluir el programa que estás "
            "cursando."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q77: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué tipo de seguimiento recibe la persona después de "
            "recibir atención psicosocial en la Universidad Ean?"
        ),
        "ground_truth": (
            "El área de Atención Psicosocial mantiene un canal de "
            "comunicación con la persona al menos dos veces al mes para "
            "seguir su proceso y brindar el apoyo necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q78: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "¿Qué ocurre si necesito denunciar algo relacionado con mi "
            "bienestar emocional en la Universidad Ean?"
        ),
        "ground_truth": (
            "Se te orientará sobre los diferentes canales institucionales "
            "para establecer denuncias y recibir el acompañamiento "
            "necesario. El profesional del área brindará contención "
            "emocional e indagará sobre tu situación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q79: [EASY] Directa — fuente: prueba2 ──
    {
        "question": "¿Cuándo fue revisado el sistema de salud en la universidad?",
        "ground_truth": (
            "El sistema de salud en la universidad fue revisado por los "
            "profesionales de Atención Psicosocial, la coordinación de "
            "bienestar y la dirección de experiencia estudiantil en "
            "agosto de 2023."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba2", "difficulty": "easy",
    },

    # ── Q80: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": (
            "Si necesito ayuda psicológica en el campus, ¿a quién debería "
            "acudir según las referencias?"
        ),
        "ground_truth": (
            "Deberías buscar a los profesionales de Atención Psicosocial "
            "o la coordinación de bienestar que revisaron el sistema de "
            "salud en agosto de 2023."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q81: [MEDIUM] Inferencia/escenario — fuente: prueba2 ──
    {
        "question": "¿Dónde puedo encontrar información sobre la Ley 1448 de 2011?",
        "ground_truth": (
            "La Ley 1448 de 2011 se menciona como una referencia en el "
            "contexto, pero no proporciona un lugar específico para "
            "buscar más detalles. Sin embargo, es posible que esté "
            "disponible en sitios web oficiales del gobierno o "
            "bibliotecas universitarias."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba2", "difficulty": "medium",
    },

    # ── Q82: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué tipo de casos se consideran críticos según el protocolo?",
        "ground_truth": (
            "Los casos críticos son aquellos que requieren un "
            "acompañamiento y seguimiento especial debido a sus "
            "características y naturaleza, como situaciones con impacto "
            "clínico significativo o sospecha de diagnóstico "
            "psicopatológico."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q83: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué sucede si en una sesión inicial se detecta la necesidad "
            "de un diagnóstico psicopatológico?"
        ),
        "ground_truth": (
            "Si durante las primeras sesiones se evidencia la necesidad o "
            "sospecha de un diagnóstico psicopatológico, podría "
            "requerirse atención especializada en salud mental adicional "
            "al apoyo que ofrece la Universidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q84: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Para quién está diseñado este protocolo de manejo psicológico?",
        "ground_truth": (
            "Este protocolo está dirigido a los miembros del equipo de "
            "Atención Psicosocial de la Universidad Ean y a todos los "
            "demás integrantes de la comunidad universitaria."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q85: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué tipo de casos maneja Atención Psicosocial en la Universidad Ean?",
        "ground_truth": (
            "Atención Psicosocial en la Universidad Ean se encarga de "
            "casos críticos relacionados con salud mental, intentos de "
            "suicidio y abuso de sustancias psicoactivas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q86: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si un estudiante está experimentando problemas emocionales "
            "graves durante una clase, ¿qué debería hacer según el "
            "protocolo?"
        ),
        "ground_truth": (
            "Según el protocolo, si un estudiante tiene problemas "
            "emocionales severos en la universidad, debe recibir atención "
            "psicológica primaria para regular su comportamiento y luego "
            "ser remitido a atención externa si es necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q87: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué efectos pueden tener las sustancias psicoactivas según "
            "el protocolo?"
        ),
        "ground_truth": (
            "Las sustancias psicoactivas pueden alterar la conciencia, el "
            "estado de ánimo y los procesos de pensamiento, además de "
            "crear dependencia física o mental."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q88: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué es lo que la Organización Mundial de la Salud dice "
            "sobre el estado de salud mental?"
        ),
        "ground_truth": (
            "La OMS define la salud mental como un estado en el cual una "
            "persona puede desarrollar su potencial, afrontar las "
            "tensiones de la vida, trabajar productivamente y contribuir "
            "a su comunidad."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q89: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y veo que un amigo mío está muy "
            "estresado y no puede concentrarse para estudiar, ¿qué tipo "
            "de ayuda podría ofrecerle según lo que he leído?"
        ),
        "ground_truth": (
            "Podrías sugerirle buscar apoyo psicológico en la universidad "
            "ya que este servicio busca brindar atención para mejorar el "
            "bienestar mental y emocional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q90: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuál es la definición de violencia según la Organización "
            "Mundial de la Salud?"
        ),
        "ground_truth": (
            "La OMS define la violencia como el uso deliberado de la "
            "fuerza física, ya sea en grado de amenaza o efectivo, que "
            "puede causar traumatismos, daños psicológicos, problemas de "
            "desarrollo o incluso la muerte."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q91: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es la violencia de género según lo definido en el texto?",
        "ground_truth": (
            "La violencia de género se refiere a acciones o conductas "
            "basadas en relaciones de poder asimétricas que sobrevaloran "
            "lo masculino y subestiman lo femenino, afectando gravemente "
            "la salud física, mental y emocional."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q92: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuáles son los tipos específicos de violencia sexual "
            "mencionados en el texto?"
        ),
        "ground_truth": (
            "Los tipos específicos incluyen comentarios o insinuaciones "
            "sexuales no deseados, acciones para comercializar la "
            "sexualidad y cualquier acto sexual no deseado como besos, "
            "caricias, sexo oral o anal, penetración vaginal que es "
            "impuesto a una persona."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q93: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y un compañero me hace comentarios "
            "sexuales inapropiados, ¿qué tipo de violencia sería esto "
            "según la Resolución 0459 del 2012?"
        ),
        "ground_truth": (
            "Eso sería considerado como violencia sexual ya que incluye "
            "comentarios o insinuaciones sexuales no deseados."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q94: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es el abuso sexual según lo que se describe?",
        "ground_truth": (
            "El abuso sexual ocurre cuando alguien con una posición "
            "ventajosa, como superioridad manifiesta o relaciones de "
            "autoridad, aprovecha la situación para cometer un delito "
            "sexual contra otra persona."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q95: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "¿Cómo se define el hostigamiento en Colombia?",
        "ground_truth": (
            "En Colombia, según el código penal y la Ley 599 de 2000, el "
            "hostigamiento es promover o instigar actos que causan daño "
            "físico o moral a una persona basado en razones como raza, "
            "etnia, religión, nacionalidad, ideología política, sexo u "
            "orientación sexual."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q96: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "¿Cuál es la diferencia entre abuso y explotación sexual?",
        "ground_truth": (
            "El abuso sexual implica un aprovechamiento de una situación "
            "ventajosa para cometer un delito sexual sin necesariamente "
            "tener que haber tocamientos, mientras que la explotación "
            "sexual se refiere a la cosificación de la víctima, "
            "convirtiéndola en una mercancía y utilizando su cuerpo para "
            "beneficio propio."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q97: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué es lo que consideras como hostigamiento según lo que leí?",
        "ground_truth": (
            "El hostigamiento es cuando alguien te hace daño, ya sea "
            "físico o emocional, por razones como tu raza, religión, "
            "género u orientación sexual."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q98: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué sucede si un estudiante me ayuda a entender la ley 1620 "
            "de 2013 sobre bullying en el campus?"
        ),
        "ground_truth": (
            "La ley menciona que el acoso escolar es cuando otros "
            "estudiantes te hacen sentir mal intencionalmente y "
            "repetidamente, usando métodos como insultos o exclusión "
            "social."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q99: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo identificarías una situación de crisis en un amigo "
            "mientras estás en el campus?"
        ),
        "ground_truth": (
            "Una situación de crisis puede ser cuando tu amigo muestra "
            "cambios drásticos en su comportamiento, emociones o salud "
            "mental debido a un evento estresante."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q100: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "Cuándo se inicia el proceso de atención psicológica según lo "
            "describe el texto?"
        ),
        "ground_truth": (
            "El proceso de atención psicológica comienza con la "
            "identificación del caso, seguido por una valoración inicial "
            "donde el profesional de psicología evalúa al consultante o "
            "persona referenciada."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q101: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si alguien tiene un problema emocional en su oficina "
            "universitaria pero no está cerca del espacio designado para "
            "la atención psicológica, ¿qué hace el profesional?"
        ),
        "ground_truth": (
            "El profesional de psicología acude al lugar donde se "
            "encuentra la persona para iniciar la atención, asegurando "
            "que tanto ella como quienes le rodean estén seguros y "
            "confidenciales."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q102: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuál es el objetivo principal del primer contacto "
            "psicológico durante una crisis emocional?"
        ),
        "ground_truth": (
            "El objetivo principal es hacer sentir a la persona "
            "escuchada, aceptada, comprendida y apoyada, lo que ayuda a "
            "disminuir su ansiedad."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q103: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué cosas se evalúan en el examen mental básico para los "
            "pacientes de salud mental?"
        ),
        "ground_truth": (
            "Se evalúa la conciencia, articulación del lenguaje, memoria, "
            "pensamiento, juicio, afectividad, percepción, conducta y "
            "ubicación en tiempo y espacio."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q104: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué es lo primero que se debe hacer después de realizar el "
            "examen mental a un paciente?"
        ),
        "ground_truth": (
            "Se debe registrar la historia clínica del paciente "
            "incluyendo datos básicos, motivo de consulta, situaciones "
            "desencadenantes y antecedentes personales y familiares."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q105: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si se identifica que un estudiante está consumiendo "
            "sustancias psicoactivas (SPA), ¿qué es lo que debería "
            "hacerse?"
        ),
        "ground_truth": (
            "Se debe indagar acerca del consumo o situación "
            "desencadenante, ya que algunos signos pueden sospechar el "
            "uso de SPA."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q106: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuál es un signo claro de que alguien podría estar "
            "consumiendo sustancias perjudiciales?"
        ),
        "ground_truth": (
            "Un indicador puede ser el aislamiento del círculo social "
            "habitual y un bajo rendimiento académico."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q107: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si una persona muestra ideación suicida, ¿qué es lo más "
            "importante que se debe hacer según este texto?"
        ),
        "ground_truth": (
            "Es crucial iniciar un proceso de acompañamiento psicológico "
            "para fortalecer la estructura personal del consultante y "
            "proporcionar apoyo emocional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q108: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué sentimientos comunes experimentan las personas con "
            "ideación suicida según la Organización Mundial de la Salud?"
        ),
        "ground_truth": (
            "Las personas a menudo sienten desamparo, desesperanza y "
            "desespero. También pueden tener ambivalencia entre el deseo "
            "de vivir y morir."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q109: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué sucede cuando alguien está en una crisis suicida?",
        "ground_truth": (
            "Durante una crisis suicida, las personas a menudo "
            "experimentan impulsos fuertes pero transitorios que pueden "
            "durar solo unos minutos o horas. Estos impulsos generalmente "
            "se desencadenan por eventos negativos cotidianos."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q110: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo puede un trabajador de la salud ayudar a alguien en "
            "una crisis suicida?"
        ),
        "ground_truth": (
            "Un trabajador de la salud puede calmar las crisis y tratar "
            "de ganar tiempo para reducir el deseo del individuo de "
            "cometer suicidio. Esto implica proporcionar apoyo, "
            "aumentando su deseo de vivir y ayudándole a ver otras formas "
            "de resolver sus problemas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q111: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué debe hacerse después de una valoración para casos de "
            "violencia o discriminación?"
        ),
        "ground_truth": (
            "Después de la valoración, es necesario identificar la red de "
            "apoyo del individuo y comenzar un proceso de acompañamiento "
            "psicológico. También se debe determinar si es necesaria una "
            "remisión externa y realizar el debido reporte a SISVECOS "
            "desde el correo oficial de atención médica."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q112: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué debe hacerse si una persona sospecha que alguien está "
            "sufriendo violencia sexual?"
        ),
        "ground_truth": (
            "Es necesario indagar a fondo para determinar con certeza si "
            "es un caso de violencia, discriminación o no. Se debe "
            "informar al afectado sobre el propósito de la conversación y "
            "brindarle contención emocional."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q113: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué tipo de alteraciones en la salud mental atiende "
            "Atención Psicosocial?"
        ),
        "ground_truth": (
            "Atención Psicosocial se encarga del acompañamiento a "
            "personas con problemas como depresión, trastorno afectivo "
            "bipolar y otras condiciones que requieren seguimiento "
            "psicológico. También apoyan a quienes están en un proceso de "
            "diagnóstico inicial."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q114: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cuál es la diferencia entre el acompañamiento de Atención "
            "Psicosocial y la atención especializada en salud mental?"
        ),
        "ground_truth": (
            "El área de Atención Psicosocial ofrece un seguimiento y "
            "escucha activa, pero no realiza terapia psicoterapéutica ni "
            "maneja casos psicopatológicos. La intervención especializada "
            "es necesaria para tratar problemas más complejos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q115: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué tipo de atención reciben las personas en el área de "
            "asesorías y acompañamiento psicológico?"
        ),
        "ground_truth": (
            "Las personas reciben un acompañamiento, donde se les escucha "
            "y se realiza seguimiento sobre cómo se sienten, pero no se "
            "realiza terapia."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q116: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué sucede si una persona que recibe atención psicológica "
            "está en riesgo inminente?"
        ),
        "ground_truth": (
            "Si alguien está en riesgo inminente y hay alteraciones "
            "mentales, se informa al 123 y se activa el área protegida de "
            "la Universidad para trasladar a la unidad de urgencias."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q117: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué información debe proporcionarse si una persona menor de "
            "edad requiere atención psicológica?"
        ),
        "ground_truth": (
            "Si se atiende a un menor, se debe reportar inmediatamente al "
            "padre o tutor legal del niño."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q118: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué hace un profesional del área de Atención Psicosocial "
            "cuando recibe a una persona?"
        ),
        "ground_truth": (
            "El profesional escucha, orienta y apoya a la persona para "
            "ayudarla con sus problemas emocionales o mentales."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q119: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si alguien necesita ayuda psicológica pero no es un caso de "
            "riesgo inminente, ¿qué pasos sigue el equipo de Atención "
            "Psicosocial?"
        ),
        "ground_truth": (
            "El equipo verifica la afiliación a salud y orienta sobre "
            "cómo solicitar una cita con especialista. Si se requiere "
            "atención particular, dan información sobre entidades "
            "públicas o privadas que pueden ayudar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q120: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué ocurre si un estudiante necesita ayuda psicológica pero "
            "su situación afecta su rendimiento académico?"
        ),
        "ground_truth": (
            "Se informará al área correspondiente de la universidad sobre "
            "el caso y las condiciones del estudiante para que se pueda "
            "brindar apoyo adicional."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q121: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué debo hacer si veo que un estudiante está pasando por "
            "una situación difícil?"
        ),
        "ground_truth": (
            "Debes acercarte a ellos de manera no intrusiva, "
            "presentándote amablemente y ofreciéndoles apoyo emocional. "
            "Puedes preguntarles si necesitan algo básico como agua o té "
            "caliente."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q122: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué líneas de ayuda están disponibles para los estudiantes "
            "que enfrentan situaciones de emergencia?"
        ),
        "ground_truth": (
            "Para casos urgentes, se recomienda llamar a las siguientes "
            "líneas: Emergencias 123, Línea Purpura al 155 o "
            "018000112137, Línea Calma al 01800423614 y Línea Psicoactiva "
            "al 018000112439."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q123: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Qué no se debe hacer cuando alguien está pasando por un "
            "momento de crisis emocional?"
        ),
        "ground_truth": (
            "No debes minimizar sus sentimientos, dar consejos basados en "
            "tu experiencia personal o intentar solucionar problemas por "
            "ellos. Evita frases que comiencen con 'tienes que' y no "
            "hagas bromas para tratar de aliviar la situación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q124: [EASY] Directa — fuente: prueba3 ──
    {
        "question": "¿Qué debería hacer si necesito denunciar algo en la universidad?",
        "ground_truth": (
            "Deberías buscar el botón de normatividad y protocolos de "
            "Bienestar Universitario en la página web de la Universidad "
            "Ean para encontrar los canales institucionales disponibles."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q125: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": "¿Cómo se manejan las historias clínicas en la Universidad Ean?",
        "ground_truth": (
            "El profesional debe reportar una historia clínica por cada "
            "sesión, incluyendo detalles sobre el motivo de la consulta, "
            "objetivos y abordaje de la situación, así como remisiones a "
            "entidades externas si es necesario."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q126: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuál es la frecuencia del seguimiento que recibo después de "
            "una consulta en Atención Psicosocial?"
        ),
        "ground_truth": (
            "El área de Atención Psicosocial mantiene un canal de "
            "comunicación contigo al menos dos veces por mes durante tu "
            "proceso."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q127: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Qué tengo que hacer después de atender una crisis para "
            "cumplir con mis responsabilidades?"
        ),
        "ground_truth": (
            "Debes completar la historia clínica luego de atender a "
            "alguien en crisis, ya que esto demuestra el trabajo "
            "realizado y tu compromiso como profesional."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q128: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si necesito ayuda de un familiar o amigo para que me retire "
            "del campus por una crisis, ¿qué debo hacer?"
        ),
        "ground_truth": (
            "Debes llenar la salida voluntaria de la Universidad y "
            "registrarla en el sistema para documentar esta situación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q129: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "¿Cómo se sigue a las personas después de recibir atención "
            "psicosocial en la universidad?"
        ),
        "ground_truth": (
            "El Servicio de Atención Psicosocial mantiene contacto con "
            "las personas al menos dos veces al mes para seguir su "
            "proceso interno o externo."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q130: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuántas veces al menos por mes se comunica el Servicio de "
            "Atención Psicosocial con la persona que busca ayuda?"
        ),
        "ground_truth": (
            "El área de Atención Psicosocial mantiene un canal de "
            "comunicación mínimo dos veces al mes."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
    },

    # ── Q131: [MEDIUM] Inferencia/escenario — fuente: prueba3 ──
    {
        "question": (
            "Si estoy en el campus y necesito hablar con alguien sobre "
            "problemas internos o externos, ¿a quién puedo contactar?"
        ),
        "ground_truth": (
            "Puedes contactar a la persona del Servicio de Atención "
            "Psicosocial de la Universidad Ean que se encargará de tu "
            "caso."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "prueba3", "difficulty": "medium",
    },

    # ── Q132: [EASY] Directa — fuente: prueba3 ──
    {
        "question": (
            "¿Cuándo termina el proceso de atención en el Servicio de "
            "Atención Psicosocial?"
        ),
        "ground_truth": (
            "El proceso finaliza cuando tanto tú como el profesional "
            "consideren que el motivo principal por el cual buscaste "
            "ayuda se ha resuelto."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "prueba3", "difficulty": "easy",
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

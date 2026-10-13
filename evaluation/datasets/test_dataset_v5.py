"""
test_dataset_v5.py — Dataset de evaluación generado automáticamente.

Generado por: build_external_dataset.py
Fecha:        20260520_190535
Fuentes:      carpeta db_externos/ (1 PDFs)

  - Salud1: 78 preguntas (43 easy, 35 medium)

Total: 78 preguntas (43 easy, 35 medium)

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
    from test_dataset_v5 import TEST_DATASET
    # En evaluate_ragas.py: reemplazar TEST_DATASET por este módulo
"""

TEST_DATASET = [

    # ── Q1: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué es lo primero que se hace en la identificación de "
            "factores de riesgo?"
        ),
        "ground_truth": "Se inicia con evaluar la Historia Clínica.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q2: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en el campus y necesito ayuda para una emergencia, "
            "¿qué programa puedo utilizar?"
        ),
        "ground_truth": (
            "Puedes usar el programa de apoyo a la atención primaria y de "
            "emergencias que se encarga de recibir personas con necesidad "
            "de atención prioritaria."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q3: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Cómo termina el procedimiento para disminuir factores de riesgo?",
        "ground_truth": (
            "El procedimiento finaliza al alimentar el informe de gestión "
            "del área de Salud."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q4: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuál es el número al que debo llamar si necesito ayuda "
            "médica urgente dentro del campus?"
        ),
        "ground_truth": (
            "Debes llamar al 320 524 11 08 para activar el servicio de "
            "Área Protegida."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q5: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en el campus y veo a alguien que necesita ayuda "
            "médica inmediata, ¿qué debería hacer?"
        ),
        "ground_truth": (
            "Debes notificar inmediatamente al servicio de vigilancia del "
            "campus para que activen la Brigada de Emergencias y el Área "
            "de Salud."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q6: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué pasa si necesito ayuda médica fuera del horario laboral "
            "en el campus?"
        ),
        "ground_truth": (
            "Debes notificar al personal de vigilancia y esperar a que "
            "llegue la ambulancia o un representante de la Brigada de "
            "Emergencias, incluso durante fines de semana o noche."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q7: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo llamar al seguro de accidentes si me pasa algo "
            "mientras estoy en el campus?"
        ),
        "ground_truth": (
            "Puedes llamar desde tu celular al 533 y seleccionar la "
            "opción 5 o marcar el número gratuito nacional 018000111170."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q8: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿A quién cubre el seguro de auxilio educativo si fallece "
            "alguien que me mantiene?"
        ),
        "ground_truth": (
            "Este seguro cubre a estudiantes de pregrado y posgrado, así "
            "como visitantes internacionales en movilidad académica "
            "estudiantil."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q9: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué documentos necesito para reclamar la cobertura del "
            "auxilio educativo si muere alguien que me mantiene?"
        ),
        "ground_truth": (
            "Necesitarás enviar un oficio de solicitud firmado por ti, "
            "copias de tu documento de identidad y certificado expedido "
            "por la universidad, el registro civil de defunción y "
            "nacimiento, un certificado bancario a tu nombre, el "
            "documento de identidad del fallecido, una declaración "
            "extrajudicial y el formato diligenciado de Positiva Compañía "
            "de Seguros."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q10: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuánto tiempo tarda en hacerse efectiva la transferencia "
            "del monto de cobertura después de presentar todos los "
            "documentos necesarios?"
        ),
        "ground_truth": (
            "El proceso dura entre 2 a 3 meses para que se haga efectiva "
            "la transferencia."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q11: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué información debe incluir el docente responsable en el "
            "listado remitido al área de salud para las salidas de campo?"
        ),
        "ground_truth": (
            "El docente debe enviar un archivo Excel con los nombres y "
            "apellidos completos, tipo y número de documento de "
            "identidad, y correo electrónico institucional de cada "
            "estudiante."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q12: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Quién presenta las reclamaciones por accidentes ocurridos "
            "en el extranjero?"
        ),
        "ground_truth": (
            "Las reclamaciones deben ser presentadas por la Universidad "
            "ante la aseguradora, no se aceptan solicitudes directas de "
            "los estudiantes que sufrieron un accidente."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q13: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué pasa si tengo un accidente fuera del campus y necesito "
            "ayuda médica?"
        ),
        "ground_truth": (
            "Debes informar a la Universidad sobre el accidente, ya que "
            "ellos son los encargados de presentar las reclamaciones ante "
            "la aseguradora."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q14: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo acceder a servicios médicos en otro municipio si "
            "cambio mi residencia por razones académicas?"
        ),
        "ground_truth": (
            "Debes informar a tu EPS sobre el cambio de residencia y "
            "solicitar portabilidad para garantizar acceso a los "
            "servicios básicos de salud en tu nuevo lugar."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q15: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Puedo pedir la portabilidad por correo electrónico o tengo "
            "que ir personalmente?"
        ),
        "ground_truth": (
            "Sí, puedes solicitar la portabilidad mediante email o página "
            "web de tu EPS sin necesidad de presentarte personalmente "
            "para el trámite."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q16: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Quiénes pueden solicitar la residencia en otro municipio?",
        "ground_truth": (
            "Todos y todas las afiliadas del sistema de salud, ya sea "
            "subsidiado o contributivo."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q17: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si me mudo temporalmente a un nuevo municipio para estudiar "
            "durante 6 meses, ¿qué tipo de residencia solicito?"
        ),
        "ground_truth": (
            "Solicitarías la emigración temporal porque estás mudándote "
            "por más de 1 mes y menos de 12."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q18: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué información mínima debe incluirse en una solicitud de "
            "portabilidad para un nuevo municipio?"
        ),
        "ground_truth": (
            "Se necesita el nombre, número de identificación, nuevo "
            "municipio de residencia, la temporalidad (número de meses), "
            "la IPS actual, un número telefónico y correo electrónico."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q19: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo hacer el trámite de movilidad entre regímenes si "
            "mi EPS me lo pide?"
        ),
        "ground_truth": (
            "No puedes ser obligado a realizar este trámite "
            "presencialmente. De acuerdo con la normativa vigente, es "
            "completamente virtual."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q20: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en el Régimen Contributivo y pierdo mi empleo, "
            "¿puedo quedarme en la misma EPS?"
        ),
        "ground_truth": (
            "Sí, si estás en los niveles I o II del SISBÉN puedes "
            "permanecer en tu EPS actual con tu núcleo familiar después "
            "de perder tu empleo. Debes reportar esta novedad al día "
            "siguiente de terminar tu vinculación laboral."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q21: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo contactarme para resolver dudas sobre movilidad "
            "y portabilidad?"
        ),
        "ground_truth": (
            "Para cualquier inquietud relacionada con estos temas, puedes "
            "escribir al correo salud\\delapaz@unal.edu.co. Es importante "
            "que utilices este medio de comunicación oficial para obtener "
            "la ayuda necesaria."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q22: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Cómo puedo solicitar un traslado de EPS si estoy en el campus?",
        "ground_truth": (
            "Puedes hacerlo fácilmente desde tu computadora en la "
            "plataforma Mi Seguridad Social en la página web "
            "miseguridadsocial.gov.co. Solo necesitas registrarte o "
            "iniciar sesión y seguir los pasos indicados."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q23: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": "¿Qué pasa si estoy internado y quiero hacer un traslado de EPS?",
        "ground_truth": (
            "No puedes solicitar el traslado mientras estés internado en "
            "una institución de salud ni si algún miembro de tu núcleo "
            "familiar está internado."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q24: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuánto tiempo mínimo tengo que estar afiliado a la EPS "
            "actual para poder hacer el traslado?"
        ),
        "ground_truth": (
            "Debes tener al menos un año completo (360 días) de "
            "cotización en tu EPS actual antes de solicitar el cambio."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q25: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuántos días mínimo tengo que estar afiliado a una EPS para "
            "poder cambiarla?"
        ),
        "ground_truth": (
            "Debes tener al menos 360 días, es decir, un año completo de "
            "afiliación en la misma EPS."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q26: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si quiero trasladarme a otra EPS y estoy en el campus "
            "universitario, ¿qué puedo hacer para empezar el proceso?"
        ),
        "ground_truth": (
            "Puedes iniciar el trámite virtualmente desde tu computadora "
            "del campus ingresando a "
            "https://www.miseguridadsocial.gov.co/, seleccionando "
            "'Traslado de EPS', eligiendo la nueva EPS e IPS y "
            "confirmando tus datos."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q27: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": "¿Qué hago si mi EPS no responde o no soluciona mi reclamo?",
        "ground_truth": (
            "Deberías escalar el caso a la Superintendencia Nacional de "
            "Salud. Puedes hacerlo llenando un formulario en su sitio "
            "web, llamándoles al número gratuito 018000917000, o "
            "visitando una de sus oficinas físicas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q28: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Cómo puedo hacer una queja si mi EPS no me responde?",
        "ground_truth": (
            "Puedes llenar un formulario en la página web "
            "www.supersalud.gov.co, llamar al número gratuito 018000 913 "
            "700 o usar el chat en línea disponible las 24 horas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q29: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué información necesitan para hacer mi consulta de ingreso "
            "como nuevo estudiante?"
        ),
        "ground_truth": (
            "Para la consulta de ingreso, se recopila información sobre "
            "tu salud, se practican exámenes médicos y un profesional del "
            "Área de Salud evalúa tus factores de riesgo para establecer "
            "tu perfil integral."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q30: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": "¿Cómo puedo agendar una cita médica en el sistema SINSU?",
        "ground_truth": (
            "Debes iniciar sesión con tu usuario y contraseña del correo "
            "institucional, que es el mismo que usas para otras "
            "aplicaciones de la universidad. Luego puedes solicitar citas "
            "médicas y acceder a servicios como nutrición, psicología y "
            "odontología."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q31: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Cómo puedo hacer una cita médica en la universidad?",
        "ground_truth": (
            "Para solicitar citas médicas, debes ingresar a la plataforma "
            "SINSU con tu usuario y contraseña del correo institucional "
            "de la universidad."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q32: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si me muevo a otra sede de la UNAL, ¿qué información "
            "necesito enviar al área de salud?"
        ),
        "ground_truth": (
            "Al realizar movilidad saliente, debes informar al área de "
            "salud de La Paz el periodo académico en que te mudarás y "
            "proporcionar tus nombres completos, número de documento de "
            "identidad y sede de destino."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q33: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Qué pasa si tengo problemas para ingresar a SINSU?",
        "ground_truth": (
            "Si encuentras errores al intentar acceder a SINSU, debes "
            "reportarlo en el formulario disponible en "
            "https://forms.gle/wErqYfh95WtaKFQo7."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q34: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿A quién debo enviar un correo si regreso a la Sede de La "
            "Paz después de una movilidad en otra sede?"
        ),
        "ground_truth": "Debes enviar el correo al Área de Salud en saluddelapaz@unal.edu.co.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q35: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en emergencia y no puedo asistir a mi EPS, ¿puedo "
            "usar la constancia del hospital para la convalidación?"
        ),
        "ground_truth": (
            "Sí, puedes usar la constancia médica de cualquier atención "
            "que hayas recibido, ya sea por tu EPS, urgencias o un médico "
            "particular."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q36: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuánto tiempo tengo para presentar una incapacidad médica "
            "después de que me la dan?"
        ),
        "ground_truth": (
            "Tienes hasta treinta días calendario desde el día en que te "
            "dieron la incapacidad para presentarla ante el Área de "
            "Salud."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q37: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuánto tiempo tengo para entregar una incapacidad médica "
            "después de que me la dan?"
        ),
        "ground_truth": (
            "Tienes 30 días calendario a partir de cuando te dan la "
            "incapacidad para presentarla ante el Área de Salud."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q38: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en el campus y siento que necesito una excusa "
            "médica, ¿qué debería hacer primero?"
        ),
        "ground_truth": (
            "Deberías ir a tu EPS o a las urgencias del campus para "
            "obtener un concepto médico y los documentos necesarios para "
            "tramitar la excusa médica."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q39: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué pasa si mi incapacidad es emitida por un médico "
            "particular, no por mi EPS?"
        ),
        "ground_truth": (
            "Si tu incapacidad viene de un médico particular, debes "
            "asegurarte de que incluya el membrete del médico, su "
            "documento de identidad, registro médico, dirección, teléfono "
            "y correo electrónico, además de la historia clínica "
            "correspondiente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q40: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué hace el Área de Salud cuando la información del "
            "estudiante no coincide con la verificada?"
        ),
        "ground_truth": (
            "Se reporta el caso al Consejo de Facultad o quien haga sus "
            "veces en las Sedes de Presencia Nacional para que procedan "
            "según lo establecido."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q41: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si necesito que mi incapacidad médica se envíe a mis "
            "docentes, ¿qué datos debo proporcionar?"
        ),
        "ground_truth": (
            "Necesitas dar los nombres y apellidos completos, el nombre "
            "de las asignaturas y los correos electrónicos "
            "institucionales de tus docentes."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q42: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Quién realiza la convalidación en SINSU de las excusas o "
            "incapacidades médicas?"
        ),
        "ground_truth": (
            "El Área de Salud realiza la convalidación en el Sistema "
            "SINSU de las excusas o incapacidades emitidas por "
            "profesionales de la salud de EPS o particulares."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q43: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿A quién tengo que enviar un correo para validar una incapacidad médica?",
        "ground_truth": "Debes enviar el correo a salud\\delapaz@unal.edu.co.",
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q44: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "Si quiero ampliar información sobre un trámite de "
            "incapacidad médica, ¿con quién debería contactarme?"
        ),
        "ground_truth": (
            "Para obtener más información sobre un trámite de incapacidad "
            "médica, debes comunicarte con el área de salud a través del "
            "correo salud\\delapaz@unal.edu.co."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q45: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Estoy en el campus y necesito saber si puedo hacer la "
            "convalidación sin tener el soporte médico. ¿Qué respuesta "
            "obtendría?"
        ),
        "ground_truth": (
            "No es posible realizar la convalidación sin contar con el "
            "soporte médico emitido por tu EPS, urgencias o un médico "
            "particular."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q46: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué documentos necesito para solicitar una convalidación "
            "por incapacidad médica?"
        ),
        "ground_truth": (
            "Debes presentar la incapacidad original expedida por tu EPS "
            "o un médico particular, incluyendo el membrete del médico, "
            "su documento de identidad, registro médico, dirección, "
            "teléfono y correo electrónico. Además, anexa copia de la "
            "historia clínica levantada en la atención en salud."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q47: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy enfermo y no puedo asistir a clase, ¿qué debo hacer "
            "para que me convaliden las clases perdidas?"
        ),
        "ground_truth": (
            "Primero debes recibir atención médica y obtener los "
            "documentos necesarios como la incapacidad o concepto médico. "
            "Luego, envía un correo electrónico desde tu cuenta "
            "institucional al Área de Salud de tu Sede con estos "
            "documentos y relaciona las asignaturas y docentes afectados "
            "por tu ausencia."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q48: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuánto tiempo tardan en verificar mi solicitud para la "
            "convalidación de una incapacidad médica?"
        ),
        "ground_truth": (
            "El Área de Salud tiene un plazo máximo de cinco días hábiles "
            "para verificar los documentos y realizar la convalidación en "
            "el Sistema de Información de Salud -SINSU-."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q49: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Dónde puedo enviar mi certificado de defunción si un familiar fallece?",
        "ground_truth": (
            "Debes enviar el certificado de defunción al correo "
            "electrónico salud\\delapaz@unal.edu.co."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q50: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si la información que proporciono no coincide con lo "
            "verificado por el Área de Salud, ¿qué sucede?"
        ),
        "ground_truth": (
            "Se reportará tu caso al Consejo para que actúe según las "
            "reglas establecidas en el Artículo 5 del Acuerdo 019 de "
            "2010."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q51: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué información necesito incluir si quiero que la excusa "
            "médica se envíe a mis docentes?"
        ),
        "ground_truth": (
            "Necesitas proporcionar los nombres y apellidos completos, el "
            "número de documento de identidad del estudiante, los nombres "
            "de las asignaturas, los nombres y apellidos completos de tus "
            "docentes, así como sus correos electrónicos institucionales."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q52: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo obtener una excusa por acompañar a un familiar "
            "que está enfermo?"
        ),
        "ground_truth": (
            "Debes pedirle al médico que atiende a tu familiar que te dé "
            "soporte como acompañante o que registre esto en la historia "
            "clínica."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q53: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿A quién debo contactar si necesito más información sobre un "
            "trámite de incapacidad médica?"
        ),
        "ground_truth": (
            "Debes comunicarte con el área de salud a través del correo "
            "electrónico salud\\delapaz@unal.edu.co."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q54: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo agendar una cita para asesorías en salud sobre "
            "temas relacionados con la medicina general?"
        ),
        "ground_truth": (
            "Puedes hacer clic en el enlace "
            "https://calendar.app.google/CLkdvTt7dRxULHN1A para programar "
            "tu cita."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q55: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Dónde puedo encontrar información sobre la agenda para "
            "asesorías en salud?"
        ),
        "ground_truth": (
            "Puedes encontrar la agenda para las asesorías en salud en "
            "este enlace: https://calendar.app.google/CLkdvTt7dRxULHN1A"
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q56: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": "¿Cuándo y cómo puedo acceder a orientación psicológica de emergencia?",
        "ground_truth": (
            "Puedes acceder a la orientación psicológica de emergencia "
            "las 24 horas del día, todos los días, llamando al número de "
            "la Línea Vital: 310 566 82 34. También ofrecen videollamadas "
            "para valoraciones más efectivas de lunes a viernes en "
            "horarios de oficina."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q57: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": "¿Cómo puedo solicitar una orientación psicológica desde el campus?",
        "ground_truth": (
            "Desde el campus, puedes solicitar una orientación "
            "psicológica llenando este formulario: "
            "https://docs.google.com/forms/d/1TFQqXsQ9LO- "
            "ZjlVthcbJ6O8HrFAYgnU6gqtkVfpbx5I/edit o enviando un correo "
            "institucional al Área de Acompañamiento Integral."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q58: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Dónde puedo ir si me siento mal en el campus?",
        "ground_truth": (
            "Puedes ir a la oficina 201-202 del bloque 20 de lunes a "
            "jueves de 8 a 12 m. para consultar con un profesional de "
            "medicina general."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q59: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": "¿Qué hago si tengo una emergencia médica fuera del campus?",
        "ground_truth": (
            "Debes llamar al número 533 y seleccionar la opción 5 para "
            "continuar con el trámite de póliza estudiantil."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q60: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo solicitar orientación psicológica si estoy en "
            "crisis emocional?"
        ),
        "ground_truth": (
            "Puedes enviar un correo a "
            "acompanamiento\\delapaz@unal.edu.co o acercarte "
            "personalmente a las oficinas de Bienestar Universitario en "
            "el bloque 20, salón 201-202."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q61: [EASY] Directa — fuente: Salud1 ──
    # CORREGIDO 2026-10-13: el ground_truth original citaba la respuesta de
    # "Crisis de salud mental" (psicólogas de acompañamiento integral), que
    # no tiene relación con una picadura física. El KB sí tiene un chunk
    # propio y directo para esta pregunta ("Qué hacer si te pica una avispa
    # o abeja") — se corrige para que el ground_truth sea ese, no el de
    # salud mental. Confirmado contra el chunk real ingerido en ChromaDB.
    {
        "question": (
            "Si me pican una avispa o abeja mientras estoy en el campus, "
            "¿qué debo hacer?"
        ),
        "ground_truth": (
            "Aléjate del lugar, limpia la zona afectada y aplica frío para "
            "reducir la inflamación. Si presentas síntomas como dificultad "
            "para respirar o hinchazón excesiva, busca ayuda inmediata y "
            "dirígete al bloque 20 para recibir atención."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q62: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo obtener una excusa médica si no pude asistir a "
            "clase por ir al médico?"
        ),
        "ground_truth": (
            "Para convalidar una excusa médica, debes seguir el "
            "procedimiento descrito en la guía de trámites para excusas o "
            "incapacidades médicas."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q63: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si un amigo mío sufre una crisis de salud mental y está en "
            "el campus, ¿qué puedo hacer?"
        ),
        "ground_truth": (
            "Puedes acompañar a tu amigo al bloque 201 para que reciba "
            "apoyo de las psicólogas o profesionales del área de salud "
            "disponibles. También puedes activar la brigada de emergencia "
            "con la ayuda de personal de vigilancia."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q64: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Qué debo hacer si un amigo se siente mal en el campus?",
        "ground_truth": (
            "Si tu amigo está consciente y puede caminar, dile que vaya "
            "al bloque 20. Si no puede moverse, llama a la brigada de "
            "emergencia."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q65: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Qué hago si me pica una abeja mientras estoy en el campus?",
        "ground_truth": (
            "Debes alejarte del lugar donde te picó la abeja, limpiar la "
            "zona afectada y aplicar frío para reducir la inflamación. Si "
            "tienes dificultad para respirar o mucha hinchazón, busca "
            "ayuda inmediata en el bloque 20."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q66: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Cómo puedo cancelar una asignatura por razones de salud si "
            "ya pasó la mitad del periodo académico?"
        ),
        "ground_truth": (
            "Primero debes escribir una carta con tu solicitud y "
            "justificación, incluyendo tus datos personales y el código "
            "de la asignatura. Luego diligencia un formulario en línea "
            "proporcionado por la universidad y anexa la convalidación "
            "médica que te dieron. Esperarás las decisiones del Comité "
            "Académico Asesor y del Consejo de Escuelas."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q67: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué documentos necesito para solicitar la cancelación de "
            "asignaturas por temas de salud?"
        ),
        "ground_truth": (
            "Debes presentar una carta solicitando la cancelación del "
            "período académico, tus justificaciones y los documentos que "
            "respaldan tu situación de salud."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q68: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en el campus y me siento mal, ¿a quién puedo "
            "contactar para asesorarme sobre cómo hacerme cargo de mi "
            "salud y mis estudios?"
        ),
        "ground_truth": (
            "Puedes buscar a tu docente tutor en la sección 'Mis tutores' "
            "del portal académico. Allí encontrarás su nombre y correo "
            "electrónico para pedirle orientación."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q69: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Cuánto tiempo debo esperar después de enviar mi solicitud "
            "para saber si me aprobaron la cancelación de asignaturas por "
            "temas de salud?"
        ),
        "ground_truth": (
            "Debes esperar las reuniones del Comité Académico Asesor y "
            "luego el Consejo de Escuelas. La respuesta no es inmediata "
            "ya que los tiempos en los cuales estos comités pueden "
            "sesionar varían mes a mes."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q70: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué debo hacer si necesito cancelar mi periodo académico "
            "por razones de salud?"
        ),
        "ground_truth": (
            "Debes escribir una carta explicando tus razones y el período "
            "que deseas cancelar, adjuntar la documentación necesaria y "
            "completar un formulario en línea. También debes contactarte "
            "con el área de Salud si tu justificación es médica."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q71: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Cuál es el siguiente paso después de enviar mi solicitud "
            "para cancelar el periodo académico?"
        ),
        "ground_truth": (
            "Tu solicitud será estudiada por el Comité Académico Asesor y "
            "luego pasará al Consejo de Escuelas antes de ser aprobada."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q72: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué sucede si mi solicitud para cancelar un periodo "
            "académico es aceptada?"
        ),
        "ground_truth": (
            "Si tu solicitud es aprobada, se reintegrarán tus créditos "
            "correspondientes y podrás realizar solicitudes estudiantiles "
            "para el siguiente período académico. Mantendrás la calidad "
            "de estudiante durante ese tiempo."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q73: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Cuál es la definición de Discapacidad psicosocial según el contexto?",
        "ground_truth": (
            "La discapacidad psicosocial se refiere a un trastorno "
            "emocional y/o del comportamiento que dificulta los procesos "
            "psicológicos como emoción, motivación, conciencia, conducta, "
            "percepción y sensación, afectando la interacción social y "
            "cultural de la persona."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q74: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "¿Qué sucede si un estudiante necesita cancelar el período "
            "académico por razones de salud?"
        ),
        "ground_truth": (
            "Para cancelar el período académico debido a problemas de "
            "salud, los estudiantes deben seguir las normativas "
            "establecidas en acuerdos y resoluciones específicas del CSU "
            "y la Rectoría."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
    },

    # ── Q75: [EASY] Directa — fuente: Salud1 ──
    {
        "question": (
            "¿Qué son los Ajustes Razonables según la Convención "
            "Internacional de las Personas con Discapacidad?"
        ),
        "ground_truth": (
            "Los ajustes razonables son modificaciones y adaptaciones "
            "necesarias que no causan una carga desproporcionada, para "
            "garantizar a personas con discapacidad el disfrute pleno de "
            "sus derechos humanos en igualdad de condiciones."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q76: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Qué significa Capacidad según lo que se menciona?",
        "ground_truth": (
            "Capacidad es sobre los recursos y posibilidades que amplían "
            "la libertad humana para vivir una vida valiosa y mejorar las "
            "opciones reales de elegir oportunidades para llevar una vida "
            "más libre y digna."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q77: [EASY] Directa — fuente: Salud1 ──
    {
        "question": "¿Qué son diseños inclusivos?",
        "ground_truth": (
            "Son productos y servicios creados pensando en que puedan ser "
            "utilizados por la mayor cantidad de personas, considerando "
            "que los usuarios pueden tener diferentes edades, condiciones "
            "y habilidades."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
        "source": "Salud1", "difficulty": "easy",
    },

    # ── Q78: [MEDIUM] Inferencia/escenario — fuente: Salud1 ──
    {
        "question": (
            "Si estoy en el campus universitario y necesito entender cómo "
            "la equidad se aplica para superar desequilibrios sociales "
            "debido a discapacidad, ¿qué aspecto de la equidad debería "
            "considerar?"
        ),
        "ground_truth": (
            "Deberías considerar que la equidad es una política "
            "institucional que reconoce las diferencias y promueve "
            "igualdad de oportunidades para superar desventajas por "
            "razones de discapacidad."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
        "source": "Salud1", "difficulty": "medium",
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

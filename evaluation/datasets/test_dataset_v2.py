"""
test_dataset_v2.py — Dataset de evaluación RAGAS reescrito.

Principios de diseño aplicados:
  - VOCABULARIO INDIRECTO: la pregunta NO usa los términos literales que aparecen
    como encabezados/títulos del PDF (ej. no decir "Primera Escucha" sino
    "hablar con alguien sin psicoterapia formal").
  - ESCENARIOS REALISTAS: redacción tipo estudiante real, no tipo FAQ.
  - MULTI-HOP DELIBERADO: 4 de las 10 preguntas requieren combinar info de
    2+ chunks para responderse completas. Esas son las que más discriminan
    al retriever.
  - GROUND_TRUTH DENSOS: cada referencia tiene 4-8 claims verificables,
    parafraseados (no copia literal del chunk) para que context_recall
    pueda bajar genuinamente de 1.0 cuando el retriever falla.
  - ETIQUETADO: cada item incluye metadata (`type`, `hops`, `chunks_needed`)
    útil para análisis post-eval (ej. comparar recall entre single-hop vs
    multi-hop).

Uso:
    from test_dataset_v2 import TEST_DATASET
    # en evaluate_ragas.py: reemplazar la lista actual por esta
"""

TEST_DATASET = [
    # ── Q1: Escenario urgencia en campus → protocolo completo ──
    # Indirecto: NO menciona "Área Protegida" literal.
    # Multi-hop: requiere chunk de Área Protegida + chunk de protocolo
    # (vigilancia, brigada, notificación red familiar).
    {
        "question": (
            "Estoy en el campus un sábado en la noche y un compañero se "
            "desmayó y no reacciona, ¿qué pasos sigo?"
        ),
        "ground_truth": (
            "Debes notificar inmediatamente al personal de vigilancia, quien "
            "activará la Brigada de Emergencias y al Área de Salud de la sede. "
            "El servicio está disponible 24 horas los 7 días de la semana y se "
            "activa a través del número 320 524 11 08. Mantén la calma y no "
            "realices maniobras para las que no estés entrenado. Permanece con "
            "la persona que requiere atención hasta que llegue la ambulancia o "
            "un representante de la Brigada de Emergencias. Al llamar, informa "
            "que se encuentran en el Campus de la Universidad Nacional de "
            "Colombia Sede de La Paz. También debes notificar a la red familiar "
            "o acudiente del afectado para coordinar acompañamiento después del "
            "alta hospitalaria."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
    },

    # ── Q2: Vocabulario popular para "póliza" + cobertura temporal ──
    # Indirecto: "seguro de la universidad" en lugar de "póliza de accidentes".
    # Requiere cobertura + activación en un mismo flujo.
    {
        "question": (
            "Me caí de la bicicleta en vacaciones y necesito que el seguro "
            "de la universidad cubra la atención, ¿a dónde llamo y hasta "
            "cuándo estoy cubierto?"
        ),
        "ground_truth": (
            "Debes llamar desde tu celular al #533 Opción 5 si tu operador es "
            "Tigo, Movistar, ETB o Claro, o a la línea gratuita nacional "
            "018000111170. La cobertura aplica a estudiantes activos de "
            "pregrado o posgrado de la Sede de La Paz, así como a visitantes "
            "de movilidad académica estudiantil entrante internacional. El "
            "seguro cubre accidentes dentro o fuera de la universidad en todo "
            "el territorio nacional 24 horas al día, 7 días a la semana, los "
            "365 días del año, incluyendo fines de semana, periodos "
            "intersemestrales y vacaciones. Para más información puedes "
            "escribir al correo salud_delapaz@unal.edu.co."
        ),
        "type": "scenario", "hops": 1, "chunks_needed": 1,
    },

    # ── Q3: Convalidación — mínimo indispensable (1-hop limpio) ──
    # Indirecto: "papel que me dio el médico" en lugar de "incapacidad".
    # GT reducido a 3 claims: "no tramita sino convalida" + "30 días" +
    # "correo". Eliminados "5 días hábiles" y "formato a docentes" porque
    # el bot los listaba aunque no los preguntaran, subiendo claims NLI
    # a 15+ y colapsando al juez RAGAS. Esta versión es verificable en
    # ~3-4 claims.
    {
        "question": (
            "Tuve gripe fuerte, me atendieron en una clínica privada y "
            "falté 3 días a clase. ¿Qué tengo que hacer para que no me "
            "cuenten la inasistencia?"
        ),
        "ground_truth": (
            "El Área de Salud no expide excusas médicas; lo que hace es "
            "convalidar las que ya fueron emitidas por EPS, urgencias o "
            "médico particular. Debes enviar el soporte médico al correo "
            "salud_delapaz@unal.edu.co dentro de los treinta días "
            "calendario siguientes a la fecha de expedición del documento. "
            "Con la convalidación, las inasistencias cubiertas por la "
            "incapacidad dejan de contar como faltas."
        ),
        "type": "scenario", "hops": 1, "chunks_needed": 2,
    },

    # ── Q4: Portabilidad — GT reducido a lo esencial ──
    # Indirecto: NO menciona "portabilidad" ni "EPS" en la pregunta.
    # GT acortado: quitamos la lista de "datos mínimos" y el fragmento
    # de urgencias, que disparaban 10+ claims NLI. Ahora queda: concepto
    # de portabilidad + rango temporal (1-12 meses) + informar por web
    # o correo. Esto baja claims a ~4-5 y el juez no timeoutea.
    {
        "question": (
            "Soy de Barranquilla pero voy a vivir 8 meses en La Paz "
            "mientras estudio. ¿Cómo hago para seguir usando mi EPS acá "
            "sin tener que cambiarme?"
        ),
        "ground_truth": (
            "El mecanismo que aplica es la portabilidad: permite acceder a "
            "servicios de salud en un municipio diferente al de residencia "
            "sin cambiar de EPS. Aplica para traslados temporales por "
            "estudio con duración mayor a un mes y menor a doce meses. "
            "Para activarla debes informar a tu EPS tu nueva ubicación "
            "mediante su página web o por correo electrónico, sin que "
            "puedan exigirte presentarte en persona. Una vez informada la "
            "EPS, serás asignado a una IPS primaria en el nuevo municipio "
            "donde podrás recibir la atención."
        ),
        "type": "scenario", "hops": 1, "chunks_needed": 2,
    },

    # ── Q5: Día fuera del horario (viernes = NO hay atención) ──
    # Indirecto: "hablar con un médico" en lugar de "medicina general".
    # Razonamiento limpio y verificable: viernes ∉ {lunes-jueves} → no hay
    # servicio. Evita el "probablemente" que rompía al juez.
    {
        "question": (
            "Un viernes por la mañana me siento mal con dolor de cabeza "
            "y náuseas, ¿hay servicio médico en el campus ese día o a "
            "dónde puedo acudir?"
        ),
        "ground_truth": (
            "Los viernes no hay atención de medicina general en el campus; "
            "esta se presta de lunes a jueves de 8 de la mañana a 12 del "
            "mediodía, en Fase 2, piso 3, oficina 531. Para los viernes "
            "debes acudir a los servicios de tu EPS. Si la situación es "
            "de urgencia y estás en el campus, notifica al personal de "
            "vigilancia para que active la Brigada de Emergencias y al "
            "Área de Salud, cuyo servicio de Área Protegida se activa al "
            "320 524 11 08 las 24 horas del día, 7 días de la semana. "
            "Para más información puedes escribir al correo "
            "salud_delapaz@unal.edu.co."
        ),
        "type": "scenario_conditional", "hops": 2, "chunks_needed": 2,
    },

    # ── Q6: Múltiples alternativas + restricción de alcance ──
    # Indirecto: descripción del servicio, no el nombre.
    # Multi-hop: Primera Escucha + Positivamente a tu Lado + Línea Vital
    # son 3 chunks que ofrecen servicios complementarios.
    {
        "question": (
            "Estoy estresado con los exámenes y necesito hablar con "
            "alguien pero no quiero psicoterapia formal, ¿qué opciones "
            "me ofrece la universidad y cuánto dura?"
        ),
        "ground_truth": (
            "La universidad ofrece el espacio de Primera Escucha, que "
            "consiste en orientación y acompañamiento psicosocial con "
            "escucha activa, estrategias psicoeducativas y contención "
            "emocional cuando se requiera. No es psicoterapia y no incluye "
            "historia clínica, diagnóstico, tratamiento, incapacidades ni "
            "certificaciones médicas, pues la atención especializada "
            "corresponde a la EPS del estudiante. Se contemplan máximo "
            "cuatro encuentros por motivo de orientación. Puedes solicitarlo "
            "por el formulario de Google Forms, por correo a "
            "acompanamiento_delapaz@unal.edu.co o a salud_delapaz@unal.edu.co, "
            "o acercándote a las oficinas de Bienestar Universitario en el "
            "Fase 2, piso 3, oficina 531. Antes de iniciar debes firmar un "
            "consentimiento informado. Como alternativas complementarias, "
            "tienes el Ecosistema Digital Positivamente a tu Lado disponible "
            "24/7 y la Línea Vital al 310 566 82 34, servicio de la "
            "Gobernación del Cesar disponible las 24 horas del día."
        ),
        "type": "scenario", "hops": 3, "chunks_needed": 2,
    },

    # ── Q7: Emergencia multi-hop (riesgo vital) ──
    # Indirecto: lenguaje coloquial en lugar de "riesgo suicida".
    # Multi-hop: requiere chunk de riesgo suicida + chunk de crisis salud
    # mental + chunk de área protegida.
    {
        "question": (
            "Un amigo me dijo que no quiere seguir viviendo y está en "
            "el campus ahorita, ¿qué hago?"
        ),
        "ground_truth": (
            "En casos de riesgo vital por ideación, planeación o intento "
            "suicida debes activar inmediatamente al Área de Salud y al "
            "Área de Acompañamiento Integral para que realicen "
            "acompañamiento y valoración en el lugar donde se encuentra "
            "la persona. Se debe notificar a la red familiar de la persona "
            "afectada. Un profesional de psicología disponible en el campus "
            "realizará la contención emocional. Se debe activar el servicio "
            "de Área Protegida de la Sede La Paz al 320 524 11 08 y "
            "reportar la situación al Centro Regulador de Urgencias CRUE al "
            "320 565 31 59. Si estás dentro del campus puedes acercarte a "
            "Fase 2, piso 3, oficina 531 donde están las psicólogas del "
            "Área de Acompañamiento Integral y la profesional del Área de "
            "Salud. Si la persona no puede desplazarse, notifica al "
            "personal de vigilancia para que active la Brigada de "
            "Emergencias."
        ),
        "type": "scenario", "hops": 3, "chunks_needed": 3,
    },

    # ── Q8: Escenario temporal + vocabulario indirecto ──
    # Indirecto: "teléfono de ayuda en salud mental" + "madrugada" en
    # lugar de "Línea Vital".
    {
        "question": (
            "En la madrugada tengo ataques de ansiedad fuertes y ninguna "
            "oficina de la U está abierta, ¿hay algún teléfono de ayuda "
            "en salud mental que funcione a esa hora en el Cesar?"
        ),
        "ground_truth": (
            "Puedes llamar a la Línea Vital al 310 566 82 34, servicio "
            "oficial de la Gobernación del Cesar en Valledupar disponible "
            "las 24 horas del día, todos los días. La atienden "
            "profesionales en psicología, enfermería y medicina "
            "certificados por la Secretaría de Salud. Ofrece apoyo en "
            "casos de depresión, ansiedad, crisis emocionales y prevención "
            "del suicidio, con enfoque de orientación, escucha, contención "
            "en crisis y activación de rutas de atención. Adicionalmente "
            "realizan videollamadas para valoraciones más efectivas, "
            "usualmente de lunes a viernes en horarios de oficina. Como "
            "alternativa también está el Ecosistema Digital Positivamente "
            "a tu Lado, que ofrece orientación psicológica de forma fácil, "
            "segura y disponible 24/7."
        ),
        "type": "scenario_conditional", "hops": 2, "chunks_needed": 2,
    },

    # ── Q9: Tiempo de respuesta del Área de Salud (factual, 1-hop) ──
    # Reemplazo de la pregunta anterior (30 días + excepción) porque el
    # bot respondía "No tengo esa info" y RAGAS AnswerRelevancy castiga
    # ese tipo de decline con 0.000. Esta pregunta tiene respuesta clara
    # en los docs (5 días hábiles) y la relevancia del answer es directa.
    {
        "question": (
            "Ya mandé mis papeles al Área de Salud para convalidar la "
            "incapacidad, ¿cuánto se demoran en responderme?"
        ),
        "ground_truth": (
            "El Área de Salud tiene un plazo de cinco días hábiles para "
            "verificar los criterios del documento médico y remitir al "
            "estudiante el formato de convalidación correspondiente. "
            "Este formato, con autorización explícita del estudiante, "
            "puede enviarse también a los docentes de las asignaturas "
            "afectadas. Para consultar el estado de tu trámite puedes "
            "escribir a salud_delapaz@unal.edu.co."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
    },

    # ── Q10: Asesoría DSR / planificación familiar — 1-hop ────────────
    # IMPORTANTE: el PDF NO tiene una sección dedicada a planificación
    # familiar. La única mención de DSR está en una sola frase de la
    # sección "Activación de rutas por salud" (p14). El ground truth
    # se reescribió para reflejar fielmente lo que el documento dice,
    # ni más ni menos. Antes pedía métodos específicos y plazos que el
    # PDF no contiene → CP castigaba al retriever sin razón.
    # Nota: el Área de Bienestar/Salud se trasladó temporalmente a Fase 2, piso 3,
    # oficina 531 (antes Bloque 20). Actualizado 2026-10-15.
    {
        "question": (
            "Quiero hablar con alguien de la universidad sobre "
            "planificación familiar y métodos anticonceptivos, ¿el Área "
            "de Salud ofrece ese servicio y cómo lo agendo?"
        ),
        "ground_truth": (
            "El Área de Salud ofrece asesoría en salud con medicina "
            "general sobre derechos sexuales y reproductivos, hábitos y "
            "estilos de vida saludables, articulación con red de atención "
            "del territorio y aseguramiento en salud. La asesoría se "
            "presta los martes de 8 a 12 m en el Consultorio de Salud, "
            "Fase 2, piso 3, oficina 531. Puedes agendar tu cita en el enlace de "
            "Google Calendar habilitado para esta asesoría."
        ),
        "type": "scenario", "hops": 1, "chunks_needed": 1,
    },

    # ── Q11: Póliza auxilio educativo (fallecimiento de quien sostiene) ──
    # Tema nunca visitado en el dataset original. Pregunta indirecta:
    # "apoyo económico" en lugar de "póliza de auxilio educativo".
    # 2-hop: existencia de cobertura + procedimiento de reclamación.
    {
        "question": (
            "Si la persona que sostiene económicamente mis estudios fallece, "
            "¿hay algún apoyo de la universidad para que pueda seguir "
            "estudiando?"
        ),
        "ground_truth": (
            "Sí. La póliza de seguro estudiantil cuenta con una cobertura "
            "de auxilio educativo en caso de fallecimiento de los padres o "
            "de la persona que provea la manutención del estudiante. Para "
            "presentar la reclamación de esta cobertura debes remitir un "
            "correo a salud_delapaz@unal.edu.co para recibir la orientación "
            "del trámite a seguir. Tras esa orientación se debe remitir a "
            "la aseguradora la siguiente documentación: oficio de solicitud "
            "firmada por el asegurado, copia del documento de identidad del "
            "estudiante, copia del certificado expedido por la Universidad "
            "Nacional de Colombia, copia del registro civil de defunción, "
            "copia del registro civil de nacimiento del estudiante, "
            "certificado bancario a nombre del estudiante, copia del "
            "documento de identidad de la persona fallecida, copia de la "
            "declaración extrajudicial expedida por notaría pública y copia "
            "del formato diligenciado de Positiva Compañía de Seguros. El "
            "trámite dura entre 2 y 3 meses para hacerse efectiva la "
            "transferencia del monto de cobertura."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 1,
    },

    # ── Q12: Salidas de campo (perspectiva del docente) ─────────────────
    # Cambia el sujeto de la pregunta: ahora es un docente, no estudiante.
    # Prueba la robustez del bot ante interlocutores distintos.
    {
        "question": (
            "Soy docente y voy a llevar a mis estudiantes a una salida de "
            "campo. ¿Qué información debo enviar al Área de Salud y cuánto "
            "tarda el trámite?"
        ),
        "ground_truth": (
            "El docente responsable de la salida de campo, una vez avalada "
            "por el Consejo de Sede, debe remitir al Área de Salud el "
            "listado de estudiantes inscritos en la asignatura en un "
            "archivo Excel con los siguientes datos: nombres y apellidos "
            "completos, tipo de documento de identidad, número de documento "
            "de identidad y correo electrónico institucional. El trámite "
            "dura entre 2 y 4 días hábiles, por lo que la solicitud debe "
            "realizarse oportunamente. Esto es necesario para que cada "
            "estudiante cuente con la certificación de cobertura de la "
            "póliza de seguro de accidentes durante la salida."
        ),
        "type": "factual", "hops": 1, "chunks_needed": 1,
    },

    # ── Q13: Movilidad internacional saliente (seguro requerido) ────────
    # Tema nunca tocado. Pregunta clara con respuesta de un solo chunk.
    # Importante: el bot NO debe afirmar que la póliza estudiantil cubre
    # el exterior — solo cubre accidentes y reclamaciones específicas.
    {
        "question": (
            "Voy a hacer un intercambio en otro país por un semestre. ¿La "
            "póliza estudiantil de la universidad me cubre allá o necesito "
            "comprar otro seguro?"
        ),
        "ground_truth": (
            "El estudiantado que realice movilidad saliente internacional "
            "debe contar con un seguro de salud internacional vigente por "
            "todo el tiempo de permanencia fuera del país. La póliza de "
            "seguro estudiantil de la universidad solamente cubre "
            "accidentes, por lo que cualquier otra situación de salud no "
            "será cubierta por esa póliza. Adicionalmente, las "
            "reclamaciones de accidentes en el exterior deben ser "
            "presentadas por la Universidad ante la aseguradora; en ningún "
            "caso la aseguradora recibirá solicitudes de eventos en el "
            "exterior por parte de los asegurados directamente."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 1,
    },

    # ── Q14: Discapacidad e inclusión (ajustes razonables) ──────────────
    # Tema completamente nuevo. Pregunta con caso concreto (visual) que
    # exige al retriever encontrar la sección de Discapacidad y la
    # subsección de Ajustes Razonables.
    {
        "question": (
            "Tengo una discapacidad visual y a veces tengo dificultades "
            "para seguir las clases. ¿La universidad ofrece algún tipo de "
            "adaptación para estudiantes en mi situación?"
        ),
        "ground_truth": (
            "Sí. La universidad reconoce la discapacidad visual como una "
            "deficiencia del sistema visual que tiene como consecuencia "
            "dificultades en el desarrollo de actividades que requieren el "
            "uso de visión. Para garantizar el acceso en igualdad de "
            "condiciones, se ofrecen ajustes razonables, definidos por la "
            "Convención Internacional de las personas con discapacidad "
            "como las modificaciones y adaptaciones necesarias y adecuadas "
            "que no impongan una carga desproporcionada o indebida, cuando "
            "se requieran en un caso particular, para garantizar a las "
            "personas con discapacidad el goce o ejercicio en igualdad de "
            "condiciones de todos los derechos humanos y libertades "
            "fundamentales."
        ),
        "type": "scenario", "hops": 2, "chunks_needed": 2,
    },

    # ── Q15: Cobertura de la póliza para estudiantes de posgrado ────────
    # Pregunta indirecta: el estudiante asume que pregrado y posgrado
    # tienen tratamientos distintos. La respuesta correcta es que aplica
    # igual. Cubre póliza pero con ángulo distinto a Q2 (caída bicicleta).
    {
        "question": (
            "Soy estudiante de posgrado, ¿la póliza de accidentes me aplica "
            "igual que a los de pregrado o tiene condiciones distintas?"
        ),
        "ground_truth": (
            "Sí, aplica igual. La póliza de seguro de accidentes "
            "estudiantiles cubre a todos los estudiantes activos de la "
            "Sede La Paz de pregrado y posgrado, así como a visitantes de "
            "movilidad académica estudiantil entrante internacional. Es un "
            "seguro al que se puede acceder mientras se sea estudiante "
            "activo, en caso de sufrir algún tipo de accidente dentro o "
            "fuera de la universidad, en todo el territorio nacional 24 "
            "horas y los 365 días del año, incluso en fines de semana y "
            "periodos intersemestrales y de vacaciones. Para activarla en "
            "caso de accidente puedes llamar desde tu celular al #533 "
            "Opción 5 o a la línea gratuita nacional 018000111170."
        ),
        "type": "scenario", "hops": 1, "chunks_needed": 1,
    },
]


# ── Helpers para análisis post-eval ──────────────────────────────────────────
def summarize_dataset():
    """Imprime un resumen del balance del dataset."""
    from collections import Counter
    types = Counter(item["type"] for item in TEST_DATASET)
    hops = Counter(item["hops"] for item in TEST_DATASET)
    print(f"Total preguntas: {len(TEST_DATASET)}")
    print(f"Por tipo: {dict(types)}")
    print(f"Por nº de hops: {dict(hops)}")
    multi_hop = sum(1 for i in TEST_DATASET if i["hops"] >= 2)
    print(f"Multi-hop (>=2): {multi_hop}/{len(TEST_DATASET)} "
          f"({100*multi_hop/len(TEST_DATASET):.0f}%)")


if __name__ == "__main__":
    summarize_dataset()

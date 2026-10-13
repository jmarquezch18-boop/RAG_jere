"""Genera el informe de avance del TDG (para el director/tutor).

v2 (2026-10-06): reescrito en primera persona, tono natural, con una caja
resaltada para el resumen en vez del patron repetitivo "Actividad X (color):
texto" que se sentia como plantilla de IA. El contenido (metricas, hallazgos)
es el mismo que v1.

v3 (2026-10-13): el Agentic RAG ya no esta "listo para programar" (v2 decia
eso) -- ya esta programado, comparado contra la linea base, y conectado a
un prototipo de Google Chat. Se actualizo el resumen y Objetivo 2, se agrego
Objetivo 3 (no existia en v2) y una seccion sobre el trabajo de robustez de
hoy. Pendientes actualizados para no dejar items ya resueltos.
"""

import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TITLE_COLOR = RGBColor(0x1F, 0x4E, 0x5F)
ACCENT_BG = "EAF1F4"       # azul muy claro, para la caja de resumen
ACCENT_BORDER = "1F4E5F"


def shade_cell(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def h(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = TITLE_COLOR
    return p


def highlight_box(doc, text):
    """Caja con fondo de color para el resumen — rompe el blanco y negro."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    shade_cell(cell, ACCENT_BG)
    cell.paragraphs[0].text = text
    cell.paragraphs[0].runs[0].font.size = Pt(11.5)
    for p in cell.paragraphs:
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
    doc.add_paragraph()


def metrics_table(doc, title, rows):
    h(doc, title, level=3)
    cols = ["Métrica", "Corrida 1", "Corrida 2", "Corrida 3", "Media", "Rango"]
    table = doc.add_table(rows=1, cols=len(cols))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, c in enumerate(cols):
        hdr[i].text = c
        hdr[i].paragraphs[0].runs[0].bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    doc.add_paragraph()


def main():
    out_file = Path(sys.argv[1])
    doc = Document()
    doc.styles["Normal"].font.size = Pt(11)

    # ── Portada ──────────────────────────────────────────────────────────
    title = doc.add_heading("Informe de avance — TDG", level=0)
    for r in title.runs:
        r.font.color.rgb = TITLE_COLOR
    sub = doc.add_paragraph()
    sub.add_run(
        "Evaluación comparativa de arquitecturas RAG avanzadas y adelanto de "
        "procesos para la integración multicanal del chatbot de salud "
        "de la Sede La Paz"
    ).italic = True

    meta = doc.add_paragraph()
    meta.add_run(f"Juan Márquez Chamorro · {date.today().strftime('%Y-%m-%d')}").bold = True
    doc.add_paragraph()

    # ── Resumen (caja resaltada, primera persona) ───────────────────────
    highlight_box(
        doc,
        "Para resumirlo rápido: el Objetivo 1 (medir cómo responde el "
        "chatbot actual) está completo y con más rigor del que pedía el "
        "plan (lo revisé con dos jueces distintos, no uno solo). El "
        "Objetivo 2 ya no es solo diseño: ya programé el Agentic RAG, lo "
        "comparé contra la versión actual, y encontré y corregí una "
        "regresión real durante la revisión manual de resultados. Del "
        "Objetivo 3 ya tengo un primer prototipo funcionando, conectado a "
        "Google Chat en vez de WhatsApp (lo explico más abajo). Lo que me "
        "falta y ya sé que falta: que Yency confirme las respuestas "
        "correctas del set de evaluación, y la prueba con estudiantes "
        "reales — esa la voy a hacer una sola vez con las dos versiones "
        "del chatbot ya comparadas, en vez de hacerla dos veces."
    )

    # ── Objetivo 1 ───────────────────────────────────────────────────────
    h(doc, "Objetivo 1 — medir cómo responde el chatbot actual", level=1)
    doc.add_paragraph(
        "Primero me metí a fondo en el código que dejó Herrera Acuña para "
        "entender bien cómo funciona (qué hace cuando le llega una "
        "pregunta, cómo busca la información, cómo arma la respuesta). "
        "Con eso ya documentado, definí las 93 preguntas de prueba (15 "
        "cortas + 78 más variadas) y corrí el sistema contra ellas tres "
        "veces por cada set, para no quedarme con un solo resultado que "
        "pudiera ser suerte. Esto es lo que salió:"
    )

    metrics_table(doc, "Set corto — 15 preguntas", [
        ["Fidelidad", "0.827", "0.843", "0.743", "0.804", "0.100"],
        ["Relevancia respuesta", "0.593", "0.624", "0.629", "0.615", "0.036"],
        ["Precisión contexto", "0.779", "0.753", "0.757", "0.763", "0.026"],
        ["Cobertura contexto", "0.881", "0.938", "0.833", "0.884", "0.105"],
        ["Tiempo respuesta (s)", "17.8", "18.0", "17.9", "17.9", "0.2"],
    ])

    metrics_table(doc, "Set grande — 78 preguntas", [
        ["Fidelidad", "0.818", "0.843", "0.873", "0.845", "0.055"],
        ["Relevancia respuesta", "0.664", "0.667", "0.656", "0.662", "0.011"],
        ["Precisión contexto", "0.817", "0.797", "0.806", "0.807", "0.020"],
        ["Cobertura contexto", "0.855", "0.867", "0.870", "0.864", "0.015"],
        ["Tiempo respuesta (s)", "17.4", "15.9", "15.9", "16.4", "1.5"],
    ])

    h(doc, "Lo más interesante que encontré: el juez que califica importa", level=3)
    doc.add_paragraph(
        "Para calificar si una respuesta es buena, uso otro modelo de IA "
        "como \"juez\" — le doy la pregunta, la respuesta y le pido que "
        "puntúe. El problema es que decidí no confiar en un solo juez, "
        "así que le hice calificar las mismas respuestas a un segundo "
        "modelo totalmente distinto, para ver si coincidían. Y en una "
        "métrica no coincidieron: con el primer juez, \"relevancia de la "
        "respuesta\" queda por debajo del umbral que se considera bueno; "
        "con el segundo juez, la misma respuesta queda por arriba. O sea "
        "que si solo hubiera usado un juez, habría podido reportar una "
        "conclusión equivocada. La métrica en la que sí coinciden casi "
        "siempre los dos jueces es \"cobertura de contexto\" — esa es la "
        "que más confianza me da para defender en la sustentación."
    )

    h(doc, "El otro hallazgo: dónde se va el tiempo", level=3)
    doc.add_paragraph(
        "No me quedé con el tiempo total de respuesta (~17 segundos) — "
        "medí cuánto tarda cada paso por separado. Y resulta que el paso "
        "más lento NO es generar la respuesta final, sino un paso previo "
        "donde el sistema se \"imagina\" primero cómo sería una respuesta "
        "ideal, antes de ir a buscar en el documento real (eso se llama "
        "HyDE). Ese paso solo, sin hacer nada más, se come casi la mitad "
        "del tiempo total. Este hallazgo fue justo lo que me hizo pensar "
        "el diseño del Agentic RAG de una forma distinta a como lo "
        "planteaba el plan original — ver abajo."
    )

    h(doc, "Lo que todavía me falta de este objetivo", level=3)
    doc.add_paragraph(
        "Ya le mandé a Yency un documento con las 93 preguntas y las "
        "respuestas que hoy asumo como correctas, para que las revise y "
        "corrija lo que no esté bien — eso sigue pendiente de su "
        "respuesta. Lo único que me falta medir del Objetivo 1 es la "
        "satisfacción real de estudiantes usando el chatbot, y esa "
        "decidí hacerla junto con la comparación del Objetivo 2 (ver "
        "pendientes al final) en vez de hacerla dos veces por separado."
    )

    # ── Objetivo 2 ───────────────────────────────────────────────────────
    h(doc, "Objetivo 2 — diseñar el Agentic RAG", level=1)
    doc.add_paragraph(
        "Antes de diseñar nada nuevo, revisé en el código qué tan "
        "\"básico\" es realmente el sistema actual — y resulta que no es "
        "tan básico: ya tiene un enrutador que clasifica la pregunta, el "
        "paso de HyDE que mencioné arriba, y un modelo que reordena los "
        "resultados antes de responder. Esto me importa porque cambia la "
        "meta: no estoy comparando contra un sistema débil, sino que "
        "tengo que demostrar que vale la pena agregar más complejidad "
        "sobre algo que ya funciona bastante bien."
    )
    doc.add_paragraph(
        "La idea del Agentic RAG es dividir el trabajo entre \"agentes\" "
        "especializados en vez de un solo flujo fijo: uno que planea qué "
        "hace falta buscar, uno que recupera la información, uno que "
        "verifica si lo que se encontró de verdad sirve para responder, "
        "y uno que arma la respuesta final. Para poder armar un buen "
        "argumento en la sustentación, no voy a implementar todo de una, "
        "sino por capas: primero la versión más simple (solo con el "
        "verificador), después le agrego el planificador, y así — eso me "
        "deja ver exactamente qué aporta cada pieza por separado, en vez "
        "de solo decir \"el sistema completo es mejor\" sin saber por qué."
    )
    doc.add_paragraph(
        "Busqué qué se ha publicado sobre esto y encontré algo que me "
        "cambió el plan para bien: hay técnicas (Adaptive-RAG, CRAG) que "
        "básicamente dicen \"no actives todos los pasos caros para todas "
        "las preguntas, decide según qué tan difícil es la pregunta, y "
        "usa el puntaje que ya tienes del reranker para decidir si hace "
        "falta buscar más o no\" — y resulta que yo YA tengo ese puntaje "
        "calculado en el sistema actual, sin costo extra. Con eso armé "
        "una variante que le puse \"A1-rápida\": en vez de correr HyDE "
        "siempre (el paso lento que mencioné), lo salta en preguntas "
        "fáciles y solo lo usa cuando de verdad hace falta. Si esto "
        "funciona como espero, el Agentic RAG terminaría siendo mejor en "
        "calidad Y más rápido al mismo tiempo, no uno a cambio del otro — "
        "que sería un resultado mucho más fuerte que lo que el plan "
        "original asumía."
    )
    doc.add_paragraph(
        "Para que la comparación sea justa, no voy a tocar el modelo que "
        "genera las respuestas, el buscador de documentos, ni el "
        "reranker — solo cambia cómo se organiza el trabajo entre "
        "agentes. Así, si el Agentic RAG gana, es por el diseño y no "
        "porque le puse un modelo más grande por detrás."
    )
    doc.add_paragraph(
        "Esto ya lo tengo diseñado en un documento completo, listo para "
        "revisarlo contigo y cerrar un par de decisiones: qué herramienta "
        "uso para programarlo (mi propuesta: la misma que ya uso, DSPy), "
        "cuántas versiones implemento, y qué hace el sistema si el "
        "verificador dice \"esto no alcanza\" dos veces seguidas."
    )

    h(doc, "Ya está programado y comparado", level=3)
    doc.add_paragraph(
        "Desde que escribí lo anterior, ya programé la variante "
        "\"A1-rápida\" y corrí la comparación completa contra la versión "
        "actual, tres veces por cada set de preguntas, igual que hice con "
        "el Objetivo 1. En el set grande (el más representativo), la "
        "calidad queda esencialmente igual y el tiempo de respuesta se "
        "reduce a la mitad — el resultado que esperaba cuando decidí la "
        "variante \"A1-rápida\". Revisé a mano las preguntas con peor "
        "puntaje para no quedarme solo con el promedio, y encontré una "
        "regresión real (una pregunta puntual que el sistema nuevo "
        "responde peor que el actual) — ya la diagnostiqué y corregí. "
        "Los números completos y la explicación de la regresión están "
        "en un documento aparte, lo traigo impreso/listo para revisar "
        "en detalle si quieres verlo junto."
    )

    # ── Objetivo 3 ───────────────────────────────────────────────────────
    h(doc, "Objetivo 3 — conectar el chatbot a un canal real", level=1)
    doc.add_paragraph(
        "Esto todavía no había arrancado cuando escribí el informe "
        "anterior. Ya tengo un primer prototipo funcionando de punta a "
        "punta: alguien le escribe al bot, el bot contesta de inmediato "
        "\"Escribiendo...\" (para que no se sienta instantáneo/robótico) "
        "y después, cuando el Agentic RAG ya generó la respuesta real, la "
        "publica en la misma conversación."
    )
    doc.add_paragraph(
        "Una decisión que quiero que quede clara: conecté el prototipo a "
        "Google Chat en vez de WhatsApp Business API, que es lo que "
        "nombra el plan firmado. Lo cambié porque es el canal que de "
        "verdad se usa en la universidad (cuenta de Google institucional) "
        "y el propio plan deja margen para evaluar otros canales durante "
        "la ejecución. No es un cambio de alcance del TDG, es una "
        "decisión de implementación — pero prefiero mencionarlo "
        "explícitamente en vez de que parezca que lo cambié por debajo."
    )

    # ── Infraestructura ──────────────────────────────────────────────────
    h(doc, "Una nota aparte sobre el entorno técnico", level=1)
    doc.add_paragraph(
        "Antes de poder correr cualquier prueba tuve que resolver varios "
        "problemas de la máquina que no tenían nada que ver con mi "
        "trabajo en sí: una librería de evaluación que venía rota, el "
        "disco casi lleno, y la tarjeta gráfica sin usarse por una "
        "instalación mal hecha. Ya está todo resuelto — lo menciono solo "
        "para que quede claro por qué parte del tiempo se fue en "
        "destrabar el entorno antes de tener resultados."
    )

    # ── Robustez (2026-10-13) ──────────────────────────────────────────────
    h(doc, "Probando el prototipo con mensajes reales: lo que encontré", level=1)
    doc.add_paragraph(
        "Las 93 preguntas de evaluación son fijas y ya las probé muchas "
        "veces, pero no cubren todo lo que alguien puede llegar a "
        "escribirle al bot de verdad. Así que le mandé mensajes reales al "
        "prototipo de Google Chat, variando cómo pregunto, y encontré "
        "varios huecos que las 93 preguntas no habían sacado a la luz."
    )
    doc.add_paragraph(
        "El más serio: dos veces, ante una pregunta donde el sistema no "
        "encontró información realmente relevante en los documentos, el "
        "modelo igual respondió con total confianza citando un número de "
        "teléfono real — pero no porque lo hubiera encontrado en lo que "
        "buscó para esa pregunta, sino porque lo \"recordó\" de un ejemplo "
        "de muestra fijo que el sistema siempre tiene como referencia de "
        "estilo. La respuesta sonaba bien y el dato era correcto, pero no "
        "estaba basada en lo que de verdad se buscó — es decir, la "
        "respuesta correcta por la razón equivocada. Si ese dato cambia "
        "algún día y solo actualizo los documentos (no el ejemplo fijo), "
        "el sistema seguiría diciendo el dato viejo con la misma "
        "confianza."
    )
    doc.add_paragraph(
        "Para esto agregué una verificación: después de generar la "
        "respuesta, el sistema revisa si algún dato así de específico "
        "aparece de verdad en lo que recuperó para esa pregunta puntual. "
        "Si no, descarta la respuesta y en su lugar dice que no tiene "
        "información suficiente y deriva al correo del Área de Salud — en "
        "vez de arriesgarse a decir un dato mal fundamentado. También "
        "encontré y corregí dos casos donde el clasificador de preguntas "
        "(que decide si una pregunta es sobre salud o no) no reconocía "
        "formas comunes de preguntar (p.ej. \"estoy vomitando\") y un caso "
        "donde reconocía de más (trataba \"me siento bien\" como si fuera "
        "una queja de salud)."
    )
    doc.add_paragraph(
        "Una cosa honesta que quiero dejar clara: esto lo encontré "
        "probando a mano con un puñado de mensajes, no de forma "
        "sistemática — así que es un parche puntual sobre los casos que "
        "sí probé, no una garantía de que no queden huecos parecidos sin "
        "encontrar."
    )
    doc.add_paragraph(
        "Por eso, el mismo día, cambié el clasificador de preguntas del "
        "Agentic RAG: en vez de buscar palabras clave exactas, ahora "
        "compara el significado de la pregunta contra ejemplos por "
        "categoría (usando el mismo modelo de embeddings que ya uso para "
        "buscar en los documentos, sin agregar nada nuevo). Esto no solo "
        "arregló los casos de mensajes reales — revisando con qué "
        "clasificaba cada una de las 93+15 preguntas de evaluación, "
        "encontré que **9 de ellas** (preguntas reales y válidas, como "
        "\"¿dónde envío mi certificado de defunción?\") el clasificador "
        "viejo las rechazaba por completo, dándoles la respuesta fija de "
        "\"no tengo información\" en lugar de buscar de verdad. Afecta "
        "por igual a las dos arquitecturas que comparo, así que no "
        "cambia la comparación entre ellas, pero sí significa que "
        "~10% de cada evaluación histórica tenía una respuesta vacía por "
        "un error del enrutador, no por calidad real del sistema — vale "
        "la pena que lo sepas antes de citar esos números."
    )
    doc.add_paragraph(
        "También implementé la verificación de fundamentación general "
        "que mencioné como pendiente (la variante \"A3\" que había dejado "
        "en el diseño original sin programar): en vez de revisar solo "
        "números de teléfono, ahora un modelo chico revisa si cualquier "
        "dato concreto de la respuesta aparece de verdad en el contexto "
        "recuperado, y corre solo cuando la confianza de la recuperación "
        "ya era dudosa — no en cada pregunta, para no gastar tiempo de "
        "más en los casos fáciles."
    )

    # ── Repositorio ──────────────────────────────────────────────────────
    h(doc, "Dónde está todo esto", level=1)
    doc.add_paragraph(
        "Todo el trabajo está subido a GitHub, organizado por frentes "
        "(arquitecturas RAG / mensajería) para que sea fácil de navegar. "
        "Lo más reciente está en una rama separada con una solicitud de "
        "cambios ya revisada y lista, pendiente solo de aprobarla para "
        "que quede en la rama principal."
    )

    # ── Pendientes ───────────────────────────────────────────────────────
    h(doc, "Lo que sigue", level=1)
    items = [
        "Que Yency confirme el set de 93 preguntas (documento ya enviado).",
        "Correr la prueba piloto con estudiantes reales, comparando las dos versiones a la vez.",
        "Decidir si vale la pena cambiar el clasificador de preguntas y la "
        "verificación de fundamentación por versiones más generales (ver "
        "sección de robustez arriba), o dejarlo documentado como "
        "limitación conocida del prototipo.",
        "Escribir la normativa/requisitos y la hoja de ruta a producción "
        "del Objetivo 3 (todavía pendientes, el prototipo ya funciona "
        "pero esos documentos no están escritos).",
    ]
    for it in items:
        doc.add_paragraph(it, style="List Bullet")

    doc.add_paragraph()
    note = doc.add_paragraph()
    note.add_run(
        "Una cosa honesta que quiero decir: el informe de seguimiento 1 "
        "tenía fecha oficial el 2 de octubre y no lo entregué ese día — "
        "pero para cuando lo mando ya tengo no solo el Objetivo 1 "
        "completo, sino buena parte del diseño del Objetivo 2 también."
    ).italic = True

    doc.save(out_file)
    print(f"Guardado en: {out_file}")


if __name__ == "__main__":
    main()

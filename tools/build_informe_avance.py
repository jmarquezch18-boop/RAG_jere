"""Genera el informe de avance del TDG (para el director/tutor).

Resume lo logrado hasta la fecha, organizado por Objetivo/Actividad del plan
firmado, con resultados reales (no solo narrativa). Pensado para enviar o
imprimir antes de una reunion de seguimiento.
"""

import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

TITLE_COLOR = RGBColor(0x1F, 0x4E, 0x5F)
OK_COLOR = RGBColor(0x1E, 0x7A, 0x34)
WARN_COLOR = RGBColor(0xB3, 0x5C, 0x00)
TODO_COLOR = RGBColor(0x99, 0x33, 0x33)


def h(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = TITLE_COLOR
    return p


def status_line(doc, label, color, text):
    p = doc.add_paragraph()
    r = p.add_run(f"{label}: ")
    r.bold = True
    r.font.color.rgb = color
    p.add_run(text)
    return p


def bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r = p.add_run(bold_lead + " ")
        r.bold = True
    p.add_run(text)
    return p


def metrics_table(doc, title, rows):
    h(doc, title, level=3)
    cols = ["Metrica", "Corrida 1", "Corrida 2", "Corrida 3", "Media", "Rango"]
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
    title = doc.add_heading("Informe de avance — Trabajo de Grado", level=0)
    for r in title.runs:
        r.font.color.rgb = TITLE_COLOR
    sub = doc.add_paragraph()
    sub.add_run(
        "Evaluación comparativa de arquitecturas RAG avanzadas y adelanto de "
        "procesos para la integración multicanal de un chatbot de salud "
        "universitaria en la Universidad Nacional de Colombia, Sede La Paz"
    ).italic = True

    meta = doc.add_paragraph()
    meta.add_run("Estudiante: ").bold = True
    meta.add_run("Juan Márquez Chamorro\n")
    meta.add_run("Director: ").bold = True
    meta.add_run("Juan Pablo Hoyos Sánchez\n")
    meta.add_run("Tutora (Área de Salud): ").bold = True
    meta.add_run("Yency Soleydy Cardoso Vásquez\n")
    meta.add_run("Fecha del informe: ").bold = True
    meta.add_run(date.today().strftime("%Y-%m-%d"))
    doc.add_paragraph()

    # ── Resumen ejecutivo ────────────────────────────────────────────────
    h(doc, "Resumen ejecutivo", level=1)
    doc.add_paragraph(
        "El Objetivo 1 (caracterización de la línea base) está técnicamente "
        "completo y corrido sin errores, con validación cruzada entre dos "
        "jueces independientes — más rigor del mínimo exigido por el plan. "
        "El Objetivo 2 (Agentic RAG) tiene su diseño (Actividad 2.1) "
        "terminado y documentado, con revisión de literatura real, listo "
        "para implementación. Quedan dos piezas pendientes y conocidas: la "
        "validación del ground truth con la tutora de Salud (Actividad 1.2) "
        "y la prueba piloto de satisfacción (Actividad 1.3), que por diseño "
        "se hará una sola vez comparando ambas arquitecturas, no dos veces."
    )

    # ── Objetivo 1 ───────────────────────────────────────────────────────
    h(doc, "Objetivo 1 — Caracterizar el sistema base", level=1)

    status_line(doc, "Actividad 1.1", OK_COLOR,
                "completa. Arquitectura, código y limitaciones del sistema "
                "heredado (Herrera Acuña) revisados y documentados.")
    status_line(doc, "Actividad 1.2", WARN_COLOR,
                "parcial. El conjunto de evaluación (93 preguntas, datasets "
                "v2 y v5) está definido. Se generó y envió a la tutora un "
                "documento Word con las 93 preguntas y sus respuestas de "
                "referencia actuales, para que marque correcto/incorrecto y "
                "corrija. Pendiente su confirmación.")
    status_line(doc, "Actividad 1.3", TODO_COLOR,
                "parcial. Fidelidad, relevancia del contexto y latencia "
                "promedio ya están medidas (ver tablas abajo). La "
                "satisfacción en prueba piloto controlada, exigida por el "
                "plan, está diseñada para ejecutarse junto con la "
                "comparación del Objetivo 2 (un solo piloto con ambas "
                "arquitecturas, no uno por arquitectura).")

    doc.add_paragraph()
    doc.add_paragraph(
        "Resultados oficiales (3 corridas por dataset, sin errores, "
        "máquina con GPU NVIDIA RTX A5000):"
    )

    metrics_table(doc, "Dataset v2 — 15 preguntas", [
        ["Faithfulness", "0.827", "0.843", "0.743", "0.804", "0.100"],
        ["Answer Relevancy", "0.593", "0.624", "0.629", "0.615", "0.036"],
        ["Context Precision", "0.779", "0.753", "0.757", "0.763", "0.026"],
        ["Context Recall", "0.881", "0.938", "0.833", "0.884", "0.105"],
        ["Latencia (s)", "17.8", "18.0", "17.9", "17.9", "0.2"],
    ])

    metrics_table(doc, "Dataset v5 — 78 preguntas", [
        ["Faithfulness", "0.818", "0.843", "0.873", "0.845", "0.055"],
        ["Answer Relevancy", "0.664", "0.667", "0.656", "0.662", "0.011"],
        ["Context Precision", "0.817", "0.797", "0.806", "0.807", "0.020"],
        ["Context Recall", "0.855", "0.867", "0.870", "0.864", "0.015"],
        ["Latencia (s)", "17.4", "15.9", "15.9", "16.4", "1.5"],
    ])

    h(doc, "Hallazgo: validación cruzada del juez RAGAS", level=3)
    doc.add_paragraph(
        "Se re-evaluaron las mismas respuestas con un segundo juez "
        "independiente (llama3.1:8b, familia distinta a qwen3:14b y al "
        "generador gemma3:4b). El resultado es un hallazgo real, no un "
        "trámite resuelto: Answer Relevancy cambia de veredicto según el "
        "juez — con el juez oficial queda bajo el umbral de 0.70 en ambos "
        "datasets, con el segundo juez queda por encima (0.747 y 0.870). "
        "Context Recall es la métrica más estable entre jueces (diferencia "
        "de 0.011 a 0.094) y la más confiable para citar como número duro. "
        "Esto se documenta como limitación honesta del método de "
        "evaluación, con recomendación de presentar ambos jueces en la "
        "sustentación en vez de un solo número."
    )

    h(doc, "Hallazgo: latencia por paso del pipeline", level=3)
    doc.add_paragraph(
        "Se instrumentó el tiempo de cada paso del pipeline (no solo el "
        "total). El paso más costoso es la generación de la hipótesis HyDE "
        "(~7 s de ~16 s totales) — más caro que la generación final de la "
        "respuesta (~6 s). Este hallazgo motivó directamente el diseño de "
        "la variante 'A1-rápida' del Agentic RAG (ver Objetivo 2): evitar "
        "HyDE en preguntas simples es la optimización de mayor impacto "
        "disponible."
    )

    # ── Objetivo 2 ───────────────────────────────────────────────────────
    h(doc, "Objetivo 2 — Arquitectura Agentic RAG", level=1)
    status_line(doc, "Actividad 2.1", OK_COLOR,
                "diseño completo (borrador v0.2), pendiente de revisión "
                "con el director para cerrar decisiones abiertas.")

    doc.add_paragraph(
        "El diseño parte de verificar en código qué hace realmente la "
        "línea base hoy: ya tiene enrutador, HyDE y reranker — no es un "
        "RAG lineal ingenuo como lo describe el marco teórico del plan. "
        "Esto redefine la pregunta de investigación: el Agentic RAG debe "
        "demostrar valor agregado sobre un pipeline ya optimizado, no "
        "sobre una base débil."
    )

    bullet(doc, "roles diferenciados (Planificador, Recuperación, "
                "Verificador, Síntesis, chequeo de fundamentación opcional) "
                "con un bucle acotado a máximo 1 re-recuperación.",
           "Arquitectura propuesta:")
    bullet(doc, "A0 (línea base) hasta A3 (verificación + planificación + "
                "fundamentación), para poder aislar qué agente aporta qué.",
           "Variantes para ablación:")
    bullet(doc, "basada en papers reales (Adaptive-RAG, CRAG, Self-RAG, "
                "Speculative RAG, MA-RAG), concluye en una variante nueva "
                "'A1-rápida' que reutiliza el puntaje del reranker ya "
                "existente como evaluador casi gratuito — podría mejorar "
                "calidad Y latencia a la vez, en vez del trade-off que el "
                "plan original asumía.",
           "Revisión de literatura:")
    bullet(doc, "mismo vector store, mismo generador, mismo reranker y "
                "mismo juez — solo cambia la orquestación. Así el Agentic "
                "RAG no puede ganar por usar un modelo más grande.",
           "Comparación controlada:")

    doc.add_paragraph(
        "Decisiones abiertas para resolver con el director: framework de "
        "implementación (propuesto: DSPy, ya usado en la línea base), "
        "número de variantes a implementar (A1 obligatoria; A2/A3 según "
        "tiempo), qué hacer si la verificación falla dos veces, y los "
        "umbrales de decisión para elegir la arquitectura ganadora."
    )

    # ── Infraestructura ──────────────────────────────────────────────────
    h(doc, "Infraestructura (contexto, no es trabajo del TDG en sí)", level=1)
    doc.add_paragraph(
        "El entorno técnico en esta máquina (servidor GPU de la "
        "universidad) tenía varios problemas reales que impedían correr "
        "cualquier evaluación: una librería de evaluación (ragas) rota por "
        "un import obsoleto, el disco del sistema casi sin espacio, y la "
        "GPU sin usarse por una librería mal instalada. Todo esto ya está "
        "corregido y documentado; se menciona aquí solo para explicar por "
        "qué hubo tiempo invertido en el entorno antes de obtener "
        "resultados."
    )

    # ── Repositorio ──────────────────────────────────────────────────────
    h(doc, "Estado del repositorio", level=1)
    doc.add_paragraph(
        "Todo el trabajo está en GitHub (repositorio público, sin datos "
        "sensibles), organizado por frentes del TDG (arquitecturas RAG / "
        "mensajería). El trabajo de este informe vive en una rama separada "
        "(reorganizar-estructura-frentes-tdg) con un pull request abierto, "
        "ya verificado y pendiente solo de la aprobación final para "
        "integrarse a la rama principal."
    )

    # ── Pendientes ───────────────────────────────────────────────────────
    h(doc, "Pendientes inmediatos", level=1)
    bullet(doc, "confirmación de la tutora Yency sobre el ground truth "
                "(documento ya enviado).", "1.2 —")
    bullet(doc, "diseñar y ejecutar junto con Yency, una vez exista el "
                "Agentic RAG (comparación en un solo piloto, no dos).",
           "1.3 —")
    bullet(doc, "revisar el diseño con el director (decisiones de la "
                "sección correspondiente) e implementar la variante "
                "A1-rápida.", "2.1 → 2.2 —")
    bullet(doc, "aún no iniciado; según cronograma empieza en las semanas "
                "11-15 (≈ 2 nov – 4 dic).", "Objetivo 3 (mensajería) —")
    bullet(doc, "el informe de seguimiento 1 (fecha del plan: "
                "2026-10-02) no se entregó en la fecha formal; este "
                "documento cubre su contenido con trabajo adicional del "
                "Objetivo 2 ya en curso.", "Nota de cronograma —")

    doc.save(out_file)
    print(f"Guardado en: {out_file}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Convierte DOCUMENTACION_PROYECTO.md a PDF usando reportlab.
Genera un PDF profesional con tabla de contenidos, estilos y formato.
"""

import sys
from pathlib import Path
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle, LineStyle
    from reportlab.lib.colors import HexColor, black, white, grey
    from reportlab.lib.units import cm, inch
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
        KeepTogether, Preformatted, Flowable, Image
    )
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
    from reportlab.pdfgen import canvas
except ImportError:
    print("❌ Error: reportlab no está instalado.")
    print("Instala con: pip install reportlab")
    sys.exit(1)


class NumberedCanvas(canvas.Canvas):
    """Canvas con números de página."""
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_graphic_state = None

    def showPage(self):
        self._doSave()
        self._startPage()

    def save(self):
        page_num = self._pageNumber
        self.setFont("Helvetica", 9)
        self.setFillColor(grey)
        self.drawRightString(
            7.5 * inch,
            0.5 * inch,
            f"Página {page_num}"
        )
        canvas.Canvas.save(self)


def escape_html(text):
    """Escapa caracteres HTML peligrosos."""
    return (text
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
    )


def markdown_to_html(text):
    """Convierte markdown simple a HTML seguro para reportlab."""
    import re
    
    # Escapar HTML primero
    text = escape_html(text)
    
    # Convertir ** a <b></b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    
    # Convertir __ a <b></b>
    text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
    
    # Convertir ` a <font face="Courier"></font>
    text = re.sub(r'`([^`]+)`', r'<font face="Courier">\1</font>', text)
    
    return text
    """
    Parsea markdown básico a una lista de elementos Flowable.
    Soporta: títulos, párrafos, listas, código, tablas.
    """
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='Custom',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        textColor=black,
    ))
    styles.add(ParagraphStyle(
        name='Title1',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        textColor=HexColor("#1F6FB4"),
        spaceAfter=12,
        fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        name='Title2',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        textColor=HexColor("#1F6FB4"),
        spaceAfter=8,
        spaceBefore=8,
        fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        name='Title3',
        parent=styles['Heading3'],
        fontSize=13,
        leading=16,
        textColor=HexColor("#333333"),
        spaceAfter=6,
        spaceBefore=6,
        fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        name='CodeBlock',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=9,
        leading=11,
        textColor=HexColor("#333333"),
        backColor=HexColor("#f5f5f5"),
        leftIndent=15,
        rightIndent=10,
        spaceBefore=6,
        spaceAfter=6,
    ))

    elements = []
    lines = md_text.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i].rstrip()

        # Títulos H1
        if line.startswith('# '):
            text = line[2:].strip()
            elements.append(Paragraph(text, styles['Title1']))
            elements.append(Spacer(1, 0.2 * inch))
            i += 1
            continue

        # Títulos H2
        if line.startswith('## '):
            text = line[3:].strip()
            elements.append(PageBreak())
            elements.append(Paragraph(text, styles['Title2']))
            elements.append(Spacer(1, 0.15 * inch))
            i += 1
            continue

        # Títulos H3
        if line.startswith('### '):
            text = line[4:].strip()
            elements.append(Paragraph(text, styles['Title3']))
            elements.append(Spacer(1, 0.1 * inch))
            i += 1
            continue

        # Línea horizontal
        if line.startswith('---') or line.startswith('━'):
            elements.append(Spacer(1, 0.1 * inch))
            elements.append(Paragraph('<b>─' * 50 + '</b>', styles['Normal']))
            elements.append(Spacer(1, 0.1 * inch))
            i += 1
            continue

        # Bloques de código
        if line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            code_text = '\n'.join(code_lines).strip()
            if code_text:
                elements.append(Preformatted(code_text, styles['CodeBlock']))
                elements.append(Spacer(1, 0.1 * inch))
            i += 1
            continue

        # Listas
        if line.startswith('- ') or line.startswith('* '):
            list_items = []
            while i < len(lines) and (lines[i].startswith('- ') or lines[i].startswith('* ')):
                item_text = lines[i][2:].strip()
                list_items.append(f"• {item_text}")
                i += 1
            list_para = '<br/>'.join(list_items)
            elements.append(Paragraph(list_para, styles['Custom']))
            elements.append(Spacer(1, 0.1 * inch))
            continue

        # Tablas (markdown table)
        if '|' in line and i + 2 < len(lines):
            if '|' in lines[i + 1] and '---' in lines[i + 1]:
                table_rows = []
                # Header
                header = [cell.strip() for cell in line.split('|')[1:-1]]
                table_rows.append(header)
                # Separator (skip)
                i += 2
                # Data rows
                while i < len(lines) and '|' in lines[i]:
                    row = [cell.strip() for cell in lines[i].split('|')[1:-1]]
                    if row and row != header:
                        table_rows.append(row)
                    i += 1

                if len(table_rows) > 1:
                    table = Table(table_rows, colWidths=[inch * 1.8] * len(header))
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), HexColor("#1F6FB4")),
                        ('TEXTCOLOR', (0, 0), (-1, 0), white),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                        ('BACKGROUND', (0, 1), (-1, -1), HexColor("#f9f9f9")),
                        ('GRID', (0, 0), (-1, -1), 1, grey),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor("#f9f9f9")]),
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 0.15 * inch))
                continue

        # Párrafos normales
        if line.strip():
            formatted = line.strip()
            formatted = markdown_to_html(formatted)
            elements.append(Paragraph(formatted, styles['Custom']))
            elements.append(Spacer(1, 0.08 * inch))
        else:
            elements.append(Spacer(1, 0.05 * inch))

        i += 1

    return elements


def main():
    md_file = Path("DOCUMENTACION_PROYECTO.md")
    pdf_file = Path("DOCUMENTACION_PROYECTO.pdf")

    if not md_file.exists():
        print(f"❌ Error: {md_file} no encontrado")
        sys.exit(1)

    print(f"📖 Leyendo {md_file}...")
    md_text = md_file.read_text(encoding='utf-8')

    print(f"🔄 Convirtiendo a PDF...")
    
    # Crear documento
    doc = SimpleDocTemplate(
        str(pdf_file),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        canvasmaker=NumberedCanvas,
    )

    # Portada
    elements = []
    styles = getSampleStyleSheet()
    
    styles.add(ParagraphStyle(
        name='TitlePage',
        fontSize=28,
        leading=36,
        textColor=HexColor("#1F6FB4"),
        fontName='Helvetica-Bold',
        alignment=TA_CENTER,
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        name='Subtitle',
        fontSize=14,
        leading=18,
        textColor=HexColor("#666666"),
        alignment=TA_CENTER,
        spaceAfter=24,
    ))

    elements.append(Spacer(1, 1.5 * inch))
    elements.append(Paragraph("DOCUMENTACIÓN DE ARQUITECTURA", styles['TitlePage']))
    elements.append(Paragraph("Proyecto RAG Chatbot Bienestar Universitario", styles['Subtitle']))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(f"<b>Fecha:</b> {datetime.now().strftime('%d de %B, %Y')}", styles['Normal']))
    elements.append(Paragraph("<b>Versión:</b> 1.0", styles['Normal']))
    elements.append(Paragraph("<b>Estado:</b> Producción", styles['Normal']))
    elements.append(PageBreak())

    # Contenido parseado
    content_elements = parse_markdown_basic(md_text)
    elements.extend(content_elements)

    # Build PDF
    print(f"📝 Generando {pdf_file}...")
    doc.build(elements)

    print(f"✅ PDF generado exitosamente: {pdf_file}")
    print(f"   Tamaño: {pdf_file.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

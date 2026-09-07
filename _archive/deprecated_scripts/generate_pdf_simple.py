#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Convierte DOCUMENTACION_PROYECTO.md a PDF usando reportlab.
Versión simplificada y robusta.
"""

import sys
import re
from pathlib import Path
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.colors import HexColor, black, white, grey
    from reportlab.lib.units import cm, inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
except ImportError:
    print("❌ Error: reportlab no está instalado.")
    sys.exit(1)


def escape_html_chars(text):
    """Escapa caracteres XML/HTML especiales."""
    return (text
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
    )


def markdown_inline_to_html(text):
    """Convierte inline markdown (**bold**, `code`) a HTML."""
    text = escape_html_chars(text)
    # **bold** → <b>bold</b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # `code` → <font face="Courier">code</font>
    text = re.sub(r'`([^`]+)`', r'<font face="Courier">\1</font>', text)
    return text


def main():
    md_file = Path("DOCUMENTACION_PROYECTO.md")
    pdf_file = Path("DOCUMENTACION_PROYECTO.pdf")

    if not md_file.exists():
        print(f"❌ Error: {md_file} no encontrado")
        sys.exit(1)

    print(f"📖 Leyendo {md_file}...")
    md_text = md_file.read_text(encoding='utf-8')

    print(f"🔄 Preparando contenido...")
    
    # Setup styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    styles.add(ParagraphStyle(
        name='CustomBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
    ))
    
    styles.add(ParagraphStyle(
        name='H1',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        textColor=HexColor("#1F6FB4"),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER,
    ))
    
    styles.add(ParagraphStyle(
        name='H2',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        textColor=HexColor("#1F6FB4"),
        spaceAfter=10,
        spaceBefore=10,
        fontName='Helvetica-Bold',
    ))
    
    styles.add(ParagraphStyle(
        name='H3',
        parent=styles['Heading3'],
        fontSize=12,
        leading=16,
        textColor=HexColor("#333333"),
        spaceAfter=6,
        spaceBefore=6,
        fontName='Helvetica-Bold',
    ))

    # Parsear markdown
    lines = md_text.split('\n')
    elements = []
    
    # Portada
    elements.append(Spacer(1, 1.5 * inch))
    elements.append(Paragraph("DOCUMENTACIÓN DE ARQUITECTURA", styles['H1']))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph("Proyecto RAG Chatbot Bienestar Universitario", styles['CustomBody']))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(f"<b>Fecha:</b> {datetime.now().strftime('%d de %B, %Y')}", styles['CustomBody']))
    elements.append(Paragraph("<b>Versión:</b> 1.0", styles['CustomBody']))
    elements.append(PageBreak())

    # Procesar líneas
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # H1
        if line.startswith('# '):
            elements.append(PageBreak())
            text = line[2:].strip()
            elements.append(Paragraph(markdown_inline_to_html(text), styles['H1']))
            elements.append(Spacer(1, 0.2 * inch))
            i += 1
            continue
        
        # H2
        if line.startswith('## '):
            if elements:  # No hacer pagebreak al inicio
                elements.append(PageBreak())
            text = line[3:].strip()
            elements.append(Paragraph(markdown_inline_to_html(text), styles['H2']))
            elements.append(Spacer(1, 0.12 * inch))
            i += 1
            continue
        
        # H3
        if line.startswith('### '):
            text = line[4:].strip()
            elements.append(Paragraph(markdown_inline_to_html(text), styles['H3']))
            elements.append(Spacer(1, 0.08 * inch))
            i += 1
            continue
        
        # Código
        if line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            i += 1  # Skip cierre ```
            
            code_text = '\n'.join(code_lines).strip()
            if code_text:
                # Escapar el código
                code_text = escape_html_chars(code_text)
                para = Paragraph(
                    f'<font face="Courier" size="8">{code_text.replace(chr(10), "<br/>")}</font>',
                    styles['CustomBody']
                )
                elements.append(para)
                elements.append(Spacer(1, 0.1 * inch))
            continue
        
        # Tabla
        if '|' in line and i + 1 < len(lines) and '|' in lines[i + 1] and ('---' in lines[i + 1] or '|' in lines[i + 1]):
            rows = []
            # Header
            header = [cell.strip() for cell in line.split('|')[1:-1]]
            rows.append(header)
            # Skip separator
            i += 2
            # Data
            while i < len(lines) and '|' in lines[i]:
                cells = [cell.strip() for cell in lines[i].split('|')[1:-1]]
                if cells:
                    rows.append(cells)
                i += 1
            
            if len(rows) > 1:
                table = Table(rows, colWidths=[inch * 1.3] * len(header))
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), HexColor("#1F6FB4")),
                    ('TEXTCOLOR', (0, 0), (-1, 0), white),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
                    ('GRID', (0, 0), (-1, -1), 0.5, grey),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                ]))
                elements.append(table)
                elements.append(Spacer(1, 0.1 * inch))
            continue
        
        # Listas
        if line.startswith('- ') or line.startswith('* '):
            items = []
            while i < len(lines) and (lines[i].startswith('- ') or lines[i].startswith('* ')):
                text = lines[i][2:].strip()
                items.append(markdown_inline_to_html(text))
                i += 1
            
            list_html = '<br/>'.join([f'• {item}' for item in items])
            elements.append(Paragraph(list_html, styles['CustomBody']))
            elements.append(Spacer(1, 0.08 * inch))
            continue
        
        # Párrafo normal
        if line.strip() and not line.startswith(('---', '━', '```')):
            text = markdown_inline_to_html(line.strip())
            elements.append(Paragraph(text, styles['CustomBody']))
            elements.append(Spacer(1, 0.06 * inch))
            i += 1
            continue
        
        # Espacios
        if not line.strip():
            elements.append(Spacer(1, 0.04 * inch))
        
        i += 1

    # Build PDF
    print(f"📝 Generando {pdf_file}...")
    doc = SimpleDocTemplate(
        str(pdf_file),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    
    doc.build(elements)

    print(f"✅ PDF generado exitosamente: {pdf_file}")
    size_kb = pdf_file.stat().st_size / 1024
    print(f"   Tamaño: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()

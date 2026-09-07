"""
ingest.py — Carga un PDF, lo divide en chunks por sección y los almacena en ChromaDB.

Backend de parsing: Docling (https://docling-project.github.io/docling/)

Por qué Docling en vez de pdfplumber:
  - Detecta jerarquía estructural con modelos ML, sin depender de Bold en el fontname.
  - Maneja tablas (las exporta como markdown limpio dentro del chunk).
  - Soporta OCR automático para PDFs escaneados.
  - Generaliza a documentos arbitrarios sin necesidad de adaptar la heurística.

Estrategia: UN CHUNK = UNA SECCIÓN (o sub-chunk de una sección si es muy larga)

  - Cada sección del documento se convierte en uno o más chunks.
  - Nunca se mezcla contenido de dos secciones distintas en el mismo chunk.
  - Cero overlap entre secciones.
  - Secciones largas se dividen por párrafo, nunca por tamaño arbitrario.
  - Las secciones de salud mental y DSR usan chunks más pequeños (1500 chars)
    para mejorar context_precision en preguntas tipo Q6/Q7/Q10.

Uso:
    python ingest.py                          # ingest Salud1.pdf con qwen3-embedding:4b
    python ingest.py --pdf otro_doc.pdf       # otro PDF (mismo embed)
    python ingest.py --embed bge-m3:latest    # cambiar embedder
    python ingest.py --dry-run                # solo parsear y listar secciones
                                              # (no llama a Ollama, no toca ChromaDB)

Backup de la versión con pdfplumber: ingest_pdfplumber.py.bak
"""

import re
import sys
import unicodedata
import requests
import chromadb

# ── Configuración ─────────────────────────────────────────────────────────────
PDF_PATH    = "./Salud1.pdf"
CHROMA_PATH = "./data/vector_store/chroma_db"
OLLAMA_URL  = "http://10.4.191.115:11434"

EMBED_MODEL_DEFAULT = "qwen3-embedding:4b"

# Límite de chars por chunk según el contexto máximo de cada modelo.
_MAX_CHUNK_CHARS_BY_MODEL: dict[str, int] = {
    "mxbai-embed-large":        1400,
    "mxbai-embed-large:latest": 1400,
}
_MAX_CHUNK_CHARS_DEFAULT = 2500

# ── Chunking más fino para secciones problemáticas ────────────────────────────
# El INFORME de checkpoint marcó Q6 (estrés sin psicoterapia), Q7 (ideación
# suicida) y Q10 (planificación familiar / DSR) como casos donde el retriever
# no clava porque los chunks son largos y mezclan varios temas. Bajar el
# tamaño máximo en estas secciones sube context_precision.
_FINE_GRAIN_CHARS = 1500
_FINE_GRAIN_KEYWORDS = (
    # Salud mental y bienestar
    "mental", "psico", "escucha", "vital", "suicid", "ansied",
    "estres", "emocion", "duelo", "crisis", "bienestar",
    # Derechos sexuales y reproductivos (DSR)
    "sexual", "reproductiv", "planificacion", "dsr", "anticoncep",
    "ginecolog", "embarazo",
)


def _normalize(text: str) -> str:
    """Quita tildes y baja a minúsculas para matching robusto."""
    return unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("ascii").lower()


def _is_fine_grain_section(title: str) -> bool:
    """True si la sección entra en el set de salud mental / DSR."""
    norm = _normalize(title)
    return any(kw in norm for kw in _FINE_GRAIN_KEYWORDS)


# ── Detección de títulos truncados (Docling parte headings de 2 líneas) ──────
# Síntoma observado: en Salud1.pdf, los títulos tipo "¿Si estoy en el campus,
# dónde acudir si me siento enfermo o enferma?" están en dos líneas en el PDF
# y Docling solo capturó la primera. Estos helpers detectan y reparan.
_TITLE_END_PUNCT = ('.', '?', '!', ':', '"', "'", ')', '…')
_SHORT_CONNECTORS = {
    'y', 'o', 'a', 'e', 'u', 'que', 'de', 'la', 'el', 'lo', 'los', 'las',
    'en', 'con', 'por', 'para', 'sin', 'sobre', 'del', 'al', 'mi', 'tu', 'su',
    'un', 'una', 'unos', 'unas', 'no', 'si', 'es', 'son',
}


def _looks_truncated_title(title: str) -> bool:
    """
    True si el título parece estar cortado a mitad. Heurística:
      - No termina en puntuación de cierre (. ? ! : etc.).
      - Y la última palabra es muy corta (<=3 chars) o un conector.
    """
    if not title:
        return False
    t = title.rstrip()
    if not t or t.endswith(_TITLE_END_PUNCT):
        return False
    words = t.split()
    if not words:
        return False
    last = words[-1].rstrip(',.;:').lower()
    if len(last) <= 3:
        return True
    if last in _SHORT_CONNECTORS:
        return True
    return False


def _max_chunk_chars(embed_model: str, section_title: str = "") -> int:
    """
    Máximo de chars por chunk. Usa el cap del modelo de embedding como techo.
    Si la sección es de salud mental o DSR, baja el cap a 1500 (acotado por
    el techo del modelo).
    """
    base = _MAX_CHUNK_CHARS_BY_MODEL.get(embed_model, _MAX_CHUNK_CHARS_DEFAULT)
    if section_title and _is_fine_grain_section(section_title):
        return min(_FINE_GRAIN_CHARS, base)
    return base


def _collection_name(embed_model: str) -> str:
    return "salud_" + embed_model.replace("-", "_").replace(".", "_").replace(":", "_")


# ── Embedding via Ollama REST API ─────────────────────────────────────────────
def get_embedding(text: str, embed_model: str = EMBED_MODEL_DEFAULT) -> list[float]:
    """
    Genera embedding para `text` usando Ollama /api/embed.
    Reintenta con texto truncado si recibe NaN o error HTTP.

    Errores recuperables (NaN, HTTP 5xx) → reintenta con texto más corto.
    Errores fatales (Ollama caído, modelo no instalado) → mensaje claro y
    aborta sin reintentar (no tiene sentido seguir).
    """
    import math
    candidate = text
    last_warn = ""
    for attempt in range(4):
        try:
            resp = requests.post(
                f"{OLLAMA_URL}/api/embed",
                json={"model": embed_model, "input": candidate},
                timeout=60,
            )
        except requests.exceptions.ConnectionError as e:
            raise RuntimeError(
                f"\n  [ERROR] No se pudo conectar a Ollama en {OLLAMA_URL}.\n"
                f"          Verifica que Ollama esté corriendo:\n"
                f"            • Local: abre Ollama Desktop o ejecuta `ollama serve`.\n"
                f"            • GPU U: confirma que la máquina universitaria esté prendida.\n"
                f"          Y que el modelo '{embed_model}' esté disponible:\n"
                f"            ollama pull {embed_model}"
            ) from e
        except requests.exceptions.Timeout:
            last_warn = f"timeout 60s (intento {attempt+1})"
            print(f"\n  [warn] {last_warn}, truncando texto...")
            candidate = candidate[: max(200, len(candidate) // 2)]
            continue

        if resp.status_code == 200:
            vec = resp.json()["embeddings"][0]
            if not any(math.isnan(v) for v in vec):
                return vec
            last_warn = f"NaN en embedding (intento {attempt+1})"
            print(f"\n  [warn] {last_warn}, truncando texto...")
        elif resp.status_code == 404:
            raise RuntimeError(
                f"\n  [ERROR] Ollama responde 404: el modelo '{embed_model}' "
                f"no está instalado.\n          Ejecuta: ollama pull {embed_model}"
            )
        else:
            last_warn = f"HTTP {resp.status_code} (intento {attempt+1})"
            print(f"\n  [warn] {last_warn}, truncando texto...")
        candidate = candidate[: max(200, len(candidate) // 2)]

    raise RuntimeError(
        f"No se pudo generar embedding tras 4 intentos. Último error: {last_warn}. "
        f"Texto inicial (80 chars): {text[:80]!r}"
    )


# ── Extracción de secciones con Docling ───────────────────────────────────────
# Etiquetas (DocItemLabel) que tratamos como heading (abren nueva sección).
_HEADING_LABELS = {"title", "section_header", "subsection_header"}

# Etiquetas que tratamos como cuerpo de texto.
_TEXT_LABELS = {"text", "paragraph", "caption", "footnote", "code"}

# Etiquetas que ignoramos (artefactos de página, decoraciones, etc.).
_SKIP_LABELS = {"page_header", "page_footer", "picture", "formula"}

# Títulos que omitimos (suelen ser portada o nombre del documento general).
_SKIP_TITLES = {
    "Área de Salud – Universidad Nacional de Colombia, Sede de La Paz",
    "Universidad Nacional de Colombia",
}


def _item_label(item) -> str:
    """Devuelve el label de un item Docling como string lowercase."""
    label = getattr(item, "label", None)
    if label is None:
        return ""
    # DocItemLabel es un enum; .value es el string
    if hasattr(label, "value"):
        return str(label.value).lower()
    return str(label).lower()


def _item_page(item, default: int = 1) -> int:
    """Extrae el número de página del primer ProvenanceItem del item."""
    prov = getattr(item, "prov", None) or []
    if prov:
        try:
            page_no = prov[0].page_no
            if page_no:
                return int(page_no)
        except (AttributeError, IndexError, ValueError):
            pass
    return default


def _table_to_markdown(item, doc) -> str:
    """
    Intenta exportar un TableItem de Docling como markdown.
    Hay variaciones de API según versión: probamos varias.
    """
    # API moderna: item.export_to_markdown(doc=doc)
    try:
        md = item.export_to_markdown(doc=doc)
        if md and md.strip():
            return md.strip()
    except (TypeError, AttributeError):
        pass
    # API alterna: sin argumento doc
    try:
        md = item.export_to_markdown()
        if md and md.strip():
            return md.strip()
    except Exception:
        pass
    # Fallback: pasar a DataFrame y luego a markdown
    try:
        df = item.export_to_dataframe()
        return df.to_markdown(index=False)
    except Exception:
        pass
    # Último recurso: texto plano si lo hubiera
    text = getattr(item, "text", "") or ""
    return text.strip()


def load_sections(path: str) -> list[tuple[str, str, int]]:
    """
    Extrae secciones del PDF usando Docling.

    Retorna: [(title, content, page_number), ...]

    Cada heading (title/section_header) abre una nueva sección. El contenido
    entre headings se acumula como párrafos. Las tablas se exportan a markdown
    y se incluyen en el contenido de la sección actual.
    """
    try:
        from docling.document_converter import DocumentConverter
    except ImportError as e:
        raise ImportError(
            "Docling no está instalado. Instala con:\n"
            "  pip install docling\n"
            "Si quieres rollback al parser anterior, restaura ingest.py "
            "desde ingest_pdfplumber.py.bak."
        ) from e

    print(f"  [docling] Convirtiendo {path} ...")
    print(f"  [docling] (la primera vez descarga modelos ML, puede tardar 1-3 min)")
    converter = DocumentConverter()
    result = converter.convert(path)
    doc = result.document

    sections: list[tuple[str, str, int]] = []
    current_title = ""
    current_content: list[str] = []
    current_page = 1

    def _flush():
        nonlocal current_content
        if current_content:
            content = "\n\n".join(current_content).strip()
            if content:
                sections.append((current_title, content, current_page))
        current_content = []

    # Recorrer todos los items en orden de lectura del documento.
    for item, level in doc.iterate_items():
        label = _item_label(item)
        text  = (getattr(item, "text", "") or "").strip()
        page  = _item_page(item, default=current_page)

        if label in _SKIP_LABELS:
            continue

        if label in _HEADING_LABELS:
            if not text or text in _SKIP_TITLES:
                continue
            # Caso continuación: un heading anterior trunco + sin cuerpo +
            # este heading es corto y termina con puntuación → es la 2da
            # línea del mismo título. Los unimos en vez de crear secciones.
            if (current_title
                and not current_content
                and _looks_truncated_title(current_title)
                and len(text) < 60
                and text.rstrip().endswith(_TITLE_END_PUNCT)):
                current_title = f"{current_title} {text}".strip()
                current_page = page
                continue
            _flush()
            current_title = text
            current_page  = page
            continue

        if label in _TEXT_LABELS:
            if text:
                current_content.append(text)
            continue

        if label == "list_item":
            if text:
                current_content.append(f"- {text}")
            continue

        if label == "table":
            md = _table_to_markdown(item, doc)
            if md:
                current_content.append(md)
            continue

        # Etiqueta desconocida: si tiene texto, la incluimos como párrafo;
        # esto cubre versiones futuras de Docling con labels nuevos.
        if text:
            current_content.append(text)

    _flush()

    # Post-procesamiento: si el merge en el loop no agarró un caso porque
    # Docling categorizó la 2da línea como TEXT (no como heading), la
    # absorbemos desde el contenido. Ej: title="...enfermo o" + content
    # empieza con "enferma?" → unimos a un título correcto.
    fixed: list[tuple[str, str, int]] = []
    for title, content, page in sections:
        if _looks_truncated_title(title) and content:
            parts = content.split("\n\n", 1)
            first = parts[0].strip()
            if (len(first) < 60
                and first.endswith(_TITLE_END_PUNCT)
                and not first.startswith(("-", "*", "1.", "2.", "3.", "4.", "5."))):
                new_title   = f"{title} {first}".strip()
                new_content = parts[1].strip() if len(parts) > 1 else ""
                fixed.append((new_title, new_content, page))
                continue
        fixed.append((title, content, page))
    return fixed


# ── Exportación visual de chunks a PDF ───────────────────────────────────────
def export_chunks_pdf(
    chunk_tuples: list[tuple[str, str]],
    output_path: str = "chunks_visualization.pdf",
    pdf_source: str = "",
) -> None:
    """
    Genera un PDF que muestra cada chunk con su título de sección y contenido
    completo. Permite revisar visualmente que el chunking sea correcto.

    Args:
        chunk_tuples: lista de (chunk_text, section_title) producida por split_section.
        output_path:  ruta del PDF a generar.
        pdf_source:   nombre del PDF original (solo decorativo).
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.colors import HexColor, white
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether,
        )
        from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
    except ImportError:
        print(f"      [warn] reportlab no instalado, no se generará PDF visual de chunks.")
        print(f"             Instala con: pip install reportlab")
        return

    C_BORDER = HexColor("#333333")
    C_HEADER_BG = HexColor("#1F6FB4")
    C_FINE_BG   = HexColor("#7E42A8")
    C_GREY      = HexColor("#666666")

    styles = getSampleStyleSheet()
    title_st = ParagraphStyle(
        "Title", parent=styles["Title"], fontSize=18, spaceAfter=4,
    )
    sub_st = ParagraphStyle(
        "Sub", parent=styles["Normal"], fontSize=10,
        textColor=C_GREY, spaceAfter=14,
    )
    meta_st = ParagraphStyle(
        "Meta", parent=styles["Normal"], fontSize=8.5,
        textColor=C_GREY, spaceAfter=2, leading=11,
    )
    body_st = ParagraphStyle(
        "Body", parent=styles["Normal"], fontSize=9.5, leading=13,
        alignment=TA_JUSTIFY, spaceAfter=4,
    )
    section_label_st = ParagraphStyle(
        "SectionLabel", parent=styles["Normal"], fontSize=10,
        fontName="Helvetica-Bold", textColor=white, leading=14,
    )

    story = []
    story.append(Paragraph(f"Visualización de chunks", title_st))
    src_label = pdf_source if pdf_source else "(sin nombre)"
    story.append(Paragraph(
        f"Fuente: <b>{src_label}</b> · Total de chunks: <b>{len(chunk_tuples)}</b>. "
        f"Cada chunk se almacenó en ChromaDB con su sección de origen como prefijo. "
        f"Este documento permite revisar manualmente que el chunking sea correcto.",
        sub_st,
    ))

    def _esc(t: str) -> str:
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    for i, (chunk_text, section) in enumerate(chunk_tuples, 1):
        chars = len(chunk_text)
        section_disp = section if section else "(sin título)"
        is_fine = _is_fine_grain_section(section_disp)
        bg = C_FINE_BG if is_fine else C_HEADER_BG

        # Header del chunk como tabla coloreada
        fine_tag = " · CHUNKING FINO" if is_fine else ""
        header_data = [[Paragraph(
            f"Chunk {i}/{len(chunk_tuples)} &nbsp;·&nbsp; {chars} chars{fine_tag}",
            section_label_st,
        )]]
        header_tbl = Table(header_data, colWidths=[16.5 * cm])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), bg),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))

        section_meta = Paragraph(
            f"<b>Sección:</b> {_esc(section_disp)}", meta_st,
        )

        # Cuerpo del chunk: respetar saltos de línea
        body_blocks = []
        for para in chunk_text.split("\n\n"):
            para = para.strip()
            if not para:
                continue
            safe = _esc(para).replace("\n", "<br/>")
            body_blocks.append(Paragraph(safe, body_st))

        block = [header_tbl, Spacer(1, 2), section_meta, Spacer(1, 4), *body_blocks, Spacer(1, 12)]
        # KeepTogether intenta mantener el chunk en la misma página
        story.append(KeepTogether(block))

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        rightMargin=2 * cm, leftMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title=f"Chunks de {src_label}",
    )
    doc.build(story)
    print(f"      PDF de chunks generado: {output_path}")


# ── División de secciones largas en sub-chunks ────────────────────────────────
def split_section(title: str, content: str, max_chars: int) -> list[tuple[str, str]]:
    """
    Divide el contenido de una sección en chunks si supera max_chars.
    Nunca cruza fronteras de párrafo.
    Cada chunk lleva el título de sección como prefijo.
    Cero overlap: cada sub-chunk es auto-contenido.
    """
    prefix = f"{title}\n" if title else ""
    full   = f"{prefix}{content}".strip()

    if len(full) <= max_chars:
        return [(full, title)]

    paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
    chunks: list[tuple[str, str]] = []
    current = prefix.rstrip("\n")

    for para in paragraphs:
        sep       = "\n\n" if current.strip() else ""
        candidate = current + sep + para

        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current.strip() and current.strip() != title:
                chunks.append((current.strip(), title))
            # Si el párrafo solo ya excede max_chars → dividir por oraciones
            if len(prefix + para) > max_chars:
                sentences = re.split(r"(?<=[.!?])\s+", para)
                temp = prefix.rstrip("\n")
                for sent in sentences:
                    candidate_s = (temp + " " + sent).strip()
                    if len(candidate_s) <= max_chars:
                        temp = candidate_s
                    else:
                        if temp.strip() and temp.strip() != title:
                            chunks.append((temp.strip(), title))
                        temp = (prefix.rstrip("\n") + " " + sent).strip()
                current = temp
            else:
                current = (prefix.rstrip("\n") + "\n\n" + para).strip()

    if current.strip() and current.strip() != title:
        chunks.append((current.strip(), title))

    return chunks if chunks else [(full[:max_chars].strip(), title)]


# ── Ingesta principal ─────────────────────────────────────────────────────────
def ingest(
    embed_model: str = EMBED_MODEL_DEFAULT,
    pdf_path: str = PDF_PATH,
    dry_run: bool = False,
    ollama_url: str | None = None,
) -> None:
    """
    Pipeline completo de ingesta.

    Args:
        embed_model: modelo Ollama para embeddings.
        pdf_path:    ruta al PDF a indexar.
        dry_run:     si True, solo parsea y lista las secciones, no toca
                     Ollama ni ChromaDB. Útil para validar el parser sobre
                     un PDF nuevo antes de comprometerse con la ingesta real.
        ollama_url:  URL del servidor Ollama. Si es None, usa el default
                     del módulo (GPU universitaria). Para correr local pasa
                     "http://localhost:11434".
    """
    if ollama_url:
        global OLLAMA_URL
        OLLAMA_URL = ollama_url
        print(f"  [config] Ollama URL: {OLLAMA_URL}")
    col_name = _collection_name(embed_model)
    print(f"[1/4] Extrayendo secciones de: {pdf_path}")
    sections = load_sections(pdf_path)
    print(f"      {len(sections)} secciones detectadas:")
    for title, content, page in sections:
        title_disp = title if title else "(sin título)"
        # No truncamos el título: queremos ver si la fix de continuación funcionó.
        print(f"        p{page:>3}  [{len(content):>5d} chars]  {title_disp}")

    base_chars = _max_chunk_chars(embed_model)
    print(f"\n[2/4] Dividiendo secciones largas (max {base_chars} chars, "
          f"{_FINE_GRAIN_CHARS} para salud mental / DSR)...")
    chunk_tuples: list[tuple[str, str]] = []
    fine_grain_titles: list[str] = []
    for title, content, _ in sections:
        section_max = _max_chunk_chars(embed_model, title)
        if section_max < base_chars:
            fine_grain_titles.append(title)
        chunk_tuples.extend(split_section(title, content, section_max))
    print(f"      {len(chunk_tuples)} chunks creados.")
    if fine_grain_titles:
        print(f"      {len(fine_grain_titles)} secciones con chunking fino "
              f"(max {_FINE_GRAIN_CHARS} chars):")
        for t in fine_grain_titles:
            print(f"        · {t}")

    # ── Generar PDF visual de chunks (siempre, como auditoría) ──────────
    print(f"\n[opcional] Generando PDF visual de chunks para auditoría...")
    pdf_chunks_out = "chunks_visualization.pdf"
    try:
        export_chunks_pdf(
            chunk_tuples,
            output_path=pdf_chunks_out,
            pdf_source=pdf_path,
        )
    except Exception as e:
        print(f"      [warn] No se pudo generar PDF de chunks: {type(e).__name__}: {e}")

    if dry_run:
        print(f"\n[dry-run] No se llamó a Ollama ni a ChromaDB.")
        print(f"          Los {len(chunk_tuples)} chunks NO se almacenaron.")
        return

    print(f"\n[3/4] Conectando a ChromaDB (colección: {col_name})...")
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    existing = [c.name for c in client.list_collections()]
    if col_name in existing:
        client.delete_collection(col_name)
        print("      Colección anterior eliminada.")
    collection = client.create_collection(
        name=col_name,
        metadata={"hnsw:space": "cosine"},
    )

    print(f"[4/4] Generando embeddings con '{embed_model}' y almacenando...")
    BATCH = 8
    texts           = [t for t, _ in chunk_tuples]
    sections_labels = [s for _, s in chunk_tuples]

    total = len(texts)
    for i in range(0, total, BATCH):
        batch_texts = texts[i : i + BATCH]
        batch_secs  = sections_labels[i : i + BATCH]
        ids         = [f"chunk_{j}" for j in range(i, i + len(batch_texts))]
        metas       = [
            {"source": pdf_path, "section": sec, "idx": j}
            for j, sec in enumerate(batch_secs, i)
        ]
        embeddings = [get_embedding(t, embed_model) for t in batch_texts]
        collection.add(
            documents=batch_texts,
            embeddings=embeddings,
            ids=ids,
            metadatas=metas,
        )
        done = i + len(batch_texts)
        pct  = 100 * done / total
        bar  = "█" * int(pct // 5) + "·" * (20 - int(pct // 5))
        print(f"      [{bar}] {pct:5.1f}%  ({done}/{total})", end="\r")

    print()  # newline después de la barra

    # ── Verificación final: ChromaDB confirma el conteo de chunks ────────
    try:
        final_count = collection.count()
    except Exception:
        final_count = -1
    if final_count == total:
        print(f"\n[OK] Verificación: {final_count} chunks almacenados correctamente.")
    elif final_count >= 0:
        print(f"\n[ADVERTENCIA] Esperaba {total} chunks, ChromaDB reporta {final_count}.")
        print(f"             Revisa los warnings arriba.")
    else:
        print(f"\n[ADVERTENCIA] No se pudo verificar conteo en ChromaDB.")

    print(f"\nIngesta completada: {total} chunks en '{CHROMA_PATH}/{col_name}'")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--embed",
        default=EMBED_MODEL_DEFAULT,
        help="Modelo de embedding Ollama (ej. qwen3-embedding:4b, bge-m3:latest, mxbai-embed-large)",
    )
    parser.add_argument(
        "--pdf",
        default=PDF_PATH,
        help="Ruta al PDF a indexar (default: ./Salud1.pdf)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Solo parsea y lista secciones, no toca Ollama ni ChromaDB.",
    )
    parser.add_argument(
        "--ollama-url",
        default=None,
        help="URL Ollama. Default: GPU universidad. Local: http://localhost:11434",
    )
    args = parser.parse_args()
    ingest(
        embed_model=args.embed,
        pdf_path=args.pdf,
        dry_run=args.dry_run,
        ollama_url=args.ollama_url,
    )

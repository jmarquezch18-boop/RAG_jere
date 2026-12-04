"""
build_external_dataset.py — Procesa todos los PDFs de una carpeta con Docling,
genera pares QA con el LLM local y produce dos archivos:

  1. dataset_externos_<timestamp>.json   — dataset raw (pregunta, ground_truth,
                                           contexto, dificultad, fuente)
  2. test_dataset_v<N>.py               — módulo Python con TEST_DATASET en el
                                           formato exacto de test_dataset_v2.py,
                                           listo para importar en evaluate_ragas.py

Flujo:
    carpeta db_externos/
        ├── doc1.pdf  ─┐
        ├── doc2.pdf   ├─► Docling → texto → chunks → LLM → QA items
        └── doc3.pdf  ─┘
                            └─► dataset_externos_<ts>.json
                            └─► test_dataset_v5.py  (o v6, v7… auto-numerado o --version especificado)

Uso:
    # Básico (usa la carpeta db_externos por defecto) - ~50 preguntas
    python build_external_dataset.py

    # Generar 120 preguntas con archivo test_dataset_v5.py
    python build_external_dataset.py --total-qa 120 --version 5

    # Carpeta personalizada
    python build_external_dataset.py --folder mi_carpeta_pdfs

    # Ajustar cantidad de preguntas manualmente
    python build_external_dataset.py --qa-per-chunk 3 --max-chunks 40 --version 5

    # Solo construir el JSON sin generar el .py
    python build_external_dataset.py --only-json

    # Usar un JSON ya construido para solo generar el .py
    python build_external_dataset.py --from-json dataset_externos_20260511.json

Dependencias:
    pip install docling requests
    # El resto ya está en requirements.txt
"""

import os, sys, re, json, argparse, warnings, time, textwrap
from pathlib import Path
from datetime import datetime

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
UNIV_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")

ap = argparse.ArgumentParser(description="Build dataset QA desde carpeta de PDFs")
ap.add_argument("--folder",        default="db_externos",
                help="Carpeta con los PDFs a procesar")
ap.add_argument("--ollama-url",    default=UNIV_URL)
ap.add_argument("--llm",           default="qwen2.5:14b",
                help="Modelo LLM para generar preguntas QA")
ap.add_argument("--chunk-words",   type=int, default=350)
ap.add_argument("--chunk-overlap", type=int, default=50)
ap.add_argument("--total-qa",      type=int, default=None,
                help="Total de preguntas deseadas (ej. 120). Calcula qa-per-chunk y max-chunks automáticamente")
ap.add_argument("--qa-per-chunk",  type=int, default=None,
                help="Pares QA a generar por chunk (si no se especifica --total-qa, default=2)")
ap.add_argument("--max-chunks",    type=int, default=None,
                help="Máximo de chunks por PDF (si no se especifica --total-qa, default=25)")
ap.add_argument("--lang",          default="es",
                help="Idioma de los PDFs: es (español) o en (inglés)")
ap.add_argument("--only-json",     action="store_true",
                help="Generar solo el JSON, sin el archivo .py")
ap.add_argument("--from-json",     default=None,
                help="Ruta a un JSON ya construido para generar solo el .py")
ap.add_argument("--version",       default=None, type=int,
                help="Versión forzada del test_dataset_vN.py (por defecto auto)")
args = ap.parse_args()

# Calcular qa-per-chunk y max-chunks si se especifica --total-qa
if args.total_qa:
    # Estrategia: usar 3 preguntas por chunk y calcular max-chunks
    qa_per_chunk = 3
    max_chunks = max(1, args.total_qa // qa_per_chunk)
    args.qa_per_chunk = qa_per_chunk
    args.max_chunks = max_chunks
    print(f"  [--total-qa {args.total_qa}] → qa-per-chunk={qa_per_chunk}, max-chunks={max_chunks}")
else:
    # Usar defaults si no se especificó
    args.qa_per_chunk = args.qa_per_chunk or 2
    args.max_chunks = args.max_chunks or 25


# ─────────────────────────────────────────────────────────────────────────────
# Extracción con Docling
# ─────────────────────────────────────────────────────────────────────────────
def extract_with_docling(pdf_path: Path) -> str:
    """Extrae texto estructurado de un PDF usando Docling."""
    print(f"    [Docling] Procesando: {pdf_path.name}")
    try:
        from docling.document_converter import DocumentConverter
    except ImportError:
        print("    [ERROR] Docling no instalado. Ejecuta: pip install docling")
        return ""
    try:
        converter = DocumentConverter()
        result    = converter.convert(str(pdf_path))
        text      = result.document.export_to_markdown()
        # Limpiar marcadores Markdown
        text = re.sub(r"#{1,6}\s*", "", text)
        text = re.sub(r"\*{1,2}([^*]+)\*{1,2}", r"\1", text)
        text = re.sub(r"_{1,2}([^_]+)_{1,2}", r"\1", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        print(f"    → {len(text):,} caracteres extraídos")
        return text
    except Exception as exc:
        print(f"    [ERROR] Docling falló en {pdf_path.name}: {exc}")
        return ""


# ─────────────────────────────────────────────────────────────────────────────
# Chunking
# ─────────────────────────────────────────────────────────────────────────────
def chunk_text(text: str, chunk_words: int, overlap: int) -> list[str]:
    """Divide texto en chunks respetando límites de párrafo."""
    paragraphs = [p.strip() for p in re.split(r"\n\n+", text) if p.strip()]
    chunks, current, count = [], [], 0

    for para in paragraphs:
        words = para.split()
        if count + len(words) > chunk_words and current:
            chunks.append(" ".join(current))
            current = current[-overlap:] + words if overlap else words
            count   = len(current)
        else:
            current.extend(words)
            count += len(words)

    if current:
        chunks.append(" ".join(current))

    # Fallback si no había párrafos
    if len(chunks) <= 1 and len(text.split()) > chunk_words:
        words  = text.split()
        chunks = []
        i = 0
        while i < len(words):
            chunks.append(" ".join(words[i : i + chunk_words]))
            i += chunk_words - overlap

    return chunks


# ─────────────────────────────────────────────────────────────────────────────
# Generación QA con LLM local
# ─────────────────────────────────────────────────────────────────────────────
PROMPT_ES = """\
Eres un experto en evaluación de sistemas RAG para servicios universitarios \
de salud en español.

A partir del CONTEXTO dado, genera exactamente {n} pares pregunta-respuesta \
siguiendo estas reglas:

NIVELES DE DIFICULTAD:
- easy   : pregunta directa cuya respuesta aparece EXPLÍCITAMENTE en el texto.
           Redáctala como la haría un estudiante real (vocabulario informal,
           NO uses los títulos o encabezados literales del documento).
- medium : pregunta que requiere INFERIR o COMBINAR información del contexto.
           Usa un escenario concreto (ej: "Estoy en el campus y...").

REGLAS ESTRICTAS:
1. La respuesta debe poderse dar SOLO con el contexto dado, sin inventar datos.
2. Respuesta completa y parafraseada (NO copiar literal el texto).
3. Responde ÚNICAMENTE con un array JSON válido, sin texto adicional.
4. Formato exacto:
   [{{"question": "...", "answer": "...", "difficulty": "easy|medium"}}]

CONTEXTO:
{context}

JSON ({n} elementos):"""

PROMPT_EN = """\
You are an expert in RAG evaluation for university health services.
From the CONTEXT, generate exactly {n} QA pairs:
- easy: direct question with explicit answer in the text
- medium: requires inference or combining info

Rules: answer only from context, paraphrase (no verbatim copy),
return ONLY a valid JSON array.
Format: [{{"question":"...","answer":"...","difficulty":"easy|medium"}}]

CONTEXT:
{context}

JSON ({n} elements):"""


def call_ollama(prompt: str) -> str:
    """Llama a Ollama /api/generate y retorna el texto generado."""
    import requests
    try:
        r = requests.post(
            f"{args.ollama_url}/api/generate",
            json={
                "model":   args.llm,
                "prompt":  prompt,
                "stream":  False,
                "options": {"temperature": 0.3, "num_predict": 1024},
            },
            timeout=120,
        )
        r.raise_for_status()
        return r.json().get("response", "").strip()
    except Exception as exc:
        print(f"      [Ollama] Error: {exc}")
        return ""


def parse_qa_json(raw: str) -> list[dict]:
    """Extrae el array JSON de la respuesta del LLM con tolerancia a errores."""
    start = raw.find("[")
    end   = raw.rfind("]")
    if start == -1 or end == -1:
        return []
    try:
        items = json.loads(raw[start : end + 1])
        valid = []
        for item in items:
            if isinstance(item, dict) and "question" in item and "answer" in item:
                valid.append({
                    "question":   str(item["question"]).strip(),
                    "answer":     str(item["answer"]).strip(),
                    "difficulty": str(item.get("difficulty", "easy")).strip(),
                })
        return valid
    except json.JSONDecodeError:
        return []


def generate_qa(chunk: str, n: int, source_name: str, chunk_idx: int) -> list[dict]:
    """Genera pares QA para un chunk y añade metadatos."""
    tmpl   = PROMPT_ES if args.lang == "es" else PROMPT_EN
    prompt = tmpl.format(n=n, context=chunk[:3000])
    raw    = call_ollama(prompt)
    pairs  = parse_qa_json(raw)

    if not pairs:
        print(f"      [warn] chunk {chunk_idx}: LLM no retornó JSON válido")

    for p in pairs:
        p["ground_truth"]       = p["answer"]   # alias para evaluate_ragas.py
        p["context"]            = chunk
        p["source"]             = source_name
        p["chunk_idx"]          = chunk_idx
        # Inferir hops y type desde dificultad (heurística simple)
        p["type"]               = "scenario" if p["difficulty"] == "medium" else "factual"
        p["hops"]               = 2 if p["difficulty"] == "medium" else 1
        p["chunks_needed"]      = 2 if p["difficulty"] == "medium" else 1

    return pairs


# ─────────────────────────────────────────────────────────────────────────────
# Procesar una carpeta de PDFs
# ─────────────────────────────────────────────────────────────────────────────
def process_folder(folder: Path) -> list[dict]:
    """Procesa todos los PDFs de una carpeta y retorna los QA items."""
    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        print(f"  [WARN] No se encontraron PDFs en: {folder}")
        return []

    print(f"  PDFs encontrados: {len(pdfs)}")
    for p in pdfs:
        print(f"    - {p.name}")

    all_qa: list[dict] = []

    for pdf_idx, pdf_path in enumerate(pdfs, 1):
        print(f"\n  ── PDF {pdf_idx}/{len(pdfs)}: {pdf_path.name} ──")

        text = extract_with_docling(pdf_path)
        if not text.strip():
            print(f"    [SKIP] Sin texto extraíble en {pdf_path.name}")
            continue

        chunks = chunk_text(text, args.chunk_words, args.chunk_overlap)
        print(f"    Chunks: {len(chunks)}")

        if len(chunks) > args.max_chunks:
            print(f"    Limitando a {args.max_chunks} chunks")
            chunks = chunks[: args.max_chunks]

        pdf_qa: list[dict] = []
        for i, chunk in enumerate(chunks, 1):
            preview = chunk[:55].replace("\n", " ")
            print(f"    [chunk {i}/{len(chunks)}] {preview}...")
            pairs = generate_qa(
                chunk=chunk,
                n=args.qa_per_chunk,
                source_name=pdf_path.stem,
                chunk_idx=i,
            )
            pdf_qa.extend(pairs)
            print(f"      → {len(pairs)} pares (acum. PDF: {len(pdf_qa)})")
            time.sleep(0.2)

        print(f"    Total PDF '{pdf_path.stem}': {len(pdf_qa)} pares QA")
        all_qa.extend(pdf_qa)

    print(f"\n  TOTAL global: {len(all_qa)} pares QA de {len(pdfs)} PDFs")
    return all_qa


# ─────────────────────────────────────────────────────────────────────────────
# Guardar JSON raw
# ─────────────────────────────────────────────────────────────────────────────
def save_json(all_qa: list[dict], ts: str) -> Path:
    path = Path(f"dataset_externos_{ts}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_qa, f, ensure_ascii=False, indent=2)
    print(f"\n  [JSON] Dataset guardado en: {path}")
    return path


# ─────────────────────────────────────────────────────────────────────────────
# Generar test_dataset_vN.py con formato idéntico a test_dataset_v2.py
# ─────────────────────────────────────────────────────────────────────────────
def next_version() -> int:
    """Detecta el número de versión siguiente para test_dataset_vN.py."""
    if args.version:
        return args.version
    existing = sorted(Path(".").glob("test_dataset_v*.py"))
    if not existing:
        return 3
    last = existing[-1].stem          # ej. "test_dataset_v2"
    match = re.search(r"v(\d+)$", last)
    return int(match.group(1)) + 1 if match else 3


def format_multiline_str(text: str, indent: int = 12) -> str:
    """
    Formatea un string largo como concatenación de líneas Python
    para que quepa en 80 columnas, igual que en test_dataset_v2.py.
    """
    pad    = " " * indent
    words  = text.split()
    lines  = []
    current = ""

    for word in words:
        if len(current) + len(word) + 1 <= 60:
            current = (current + " " + word).lstrip()
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    if not lines:
        return '""'

    if len(lines) == 1:
        return f'"{lines[0]}"'

    parts = [f'"{line} "\n{pad}' for line in lines[:-1]]
    parts.append(f'"{lines[-1]}"')
    return "(\n" + pad + pad.join(p if i == 0 else p for i, p in enumerate(parts)) + "\n" + " " * (indent - 4) + ")"


def generate_py_module(all_qa: list[dict], version: int, ts: str) -> Path:
    """
    Genera test_dataset_vN.py con el formato exacto de test_dataset_v2.py:
      - Docstring con principios de diseño
      - TEST_DATASET = [ ... ] con comentarios por item
      - Función summarize_dataset()
      - if __name__ == "__main__"
    """
    out_path = Path(f"test_dataset_v{version}.py")

    # Agrupar por fuente para estadísticas del docstring
    sources = {}
    for item in all_qa:
        src = item.get("source", "desconocido")
        sources.setdefault(src, []).append(item)

    src_summary = "\n".join(
        f"  - {src}: {len(items)} preguntas ({sum(1 for i in items if i['difficulty']=='easy')} easy, "
        f"{sum(1 for i in items if i['difficulty']=='medium')} medium)"
        for src, items in sources.items()
    )

    easy_n   = sum(1 for i in all_qa if i.get("difficulty") == "easy")
    medium_n = sum(1 for i in all_qa if i.get("difficulty") == "medium")

    lines = []

    # ── Docstring ─────────────────────────────────────────────────────────────
    lines.append(f'''\
"""
test_dataset_v{version}.py — Dataset de evaluación generado automáticamente.

Generado por: build_external_dataset.py
Fecha:        {ts}
Fuentes:      carpeta db_externos/ ({len(sources)} PDFs)

{src_summary}

Total: {len(all_qa)} preguntas ({easy_n} easy, {medium_n} medium)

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
    from test_dataset_v{version} import TEST_DATASET
    # En evaluate_ragas.py: reemplazar TEST_DATASET por este módulo
"""
''')

    # ── TEST_DATASET ──────────────────────────────────────────────────────────
    lines.append("TEST_DATASET = [")

    for idx, item in enumerate(all_qa, 1):
        q      = item["question"]
        gt     = item["ground_truth"]
        diff   = item.get("difficulty", "easy")
        src    = item.get("source", "?")
        itype  = item.get("type", "factual")
        hops   = item.get("hops", 1)
        chunks = item.get("chunks_needed", 1)

        # Comentario del item
        diff_label = "Directa" if diff == "easy" else "Inferencia/escenario"
        lines.append(f"\n    # ── Q{idx}: [{diff.upper()}] {diff_label} — fuente: {src} ──")

        # question — escapar backslashes primero, luego comillas
        q_escaped  = q.replace("\\", "\\\\").replace('"', '\\"')
        gt_escaped = gt.replace("\\", "\\\\").replace('"', '\\"')

        # Formatear question y ground_truth multilinea si son largos
        sep = ' "\n            "'
        if len(q_escaped) <= 72:
            q_str = f'        "question": "{q_escaped}",'
        else:
            wrapped_q = textwrap.wrap(q_escaped, width=60)
            inner     = sep.join(wrapped_q)
            q_str     = f'        "question": (\n            "{inner}"\n        ),'

        if len(gt_escaped) <= 72:
            gt_str = f'        "ground_truth": "{gt_escaped}",'
        else:
            wrapped_gt = textwrap.wrap(gt_escaped, width=60)
            inner_gt   = sep.join(wrapped_gt)
            gt_str     = f'        "ground_truth": (\n            "{inner_gt}"\n        ),'

        lines.append("    {")
        lines.append(q_str)
        lines.append(gt_str)
        lines.append(f'        "type": "{itype}", "hops": {hops}, "chunks_needed": {chunks},')
        lines.append(f'        "source": "{src}", "difficulty": "{diff}",')
        lines.append("    },")

    lines.append("]")

    # ── summarize_dataset ─────────────────────────────────────────────────────
    lines.append("""

# ── Helpers para análisis post-eval ──────────────────────────────────────────
def summarize_dataset():
    \"\"\"Imprime un resumen del balance del dataset.\"\"\"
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
""")

    # Escribir archivo
    content = "\n".join(lines)
    out_path.write_text(content, encoding="utf-8")
    print(f"  [PY]  Módulo guardado en: {out_path}")
    return out_path


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────
def main() -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    print("=" * 65)
    print("  BUILD EXTERNAL DATASET — PDFs → QA → test_dataset_vN.py")
    print("=" * 65)
    print(f"  Carpeta   : {args.folder}")
    print(f"  Ollama    : {args.ollama_url}")
    print(f"  LLM       : {args.llm}")
    print(f"  QA/chunk  : {args.qa_per_chunk}  |  Max chunks/PDF: {args.max_chunks}")
    estimated = args.qa_per_chunk * args.max_chunks
    print(f"  Estimado  : ~{estimated} preguntas (ajusta --qa-per-chunk o --max-chunks)")
    print(f"  Idioma    : {args.lang}")
    print("=" * 65)

    # ── Cargar QA items ───────────────────────────────────────────────────────
    if args.from_json:
        print(f"\n[Modo] Cargando JSON existente: {args.from_json}")
        with open(args.from_json, encoding="utf-8") as f:
            all_qa = json.load(f)
        print(f"  {len(all_qa)} pares cargados")
    else:
        folder = Path(args.folder)
        if not folder.exists():
            print(f"\n[ERROR] La carpeta '{folder}' no existe.")
            print(f"  Créala y coloca tus PDFs ahí:  mkdir {folder}")
            sys.exit(1)

        print(f"\n[FASE 1] Procesando PDFs en: {folder.resolve()}")
        all_qa = process_folder(folder)

        if not all_qa:
            print("\n[ABORT] No se generó ningún par QA.")
            sys.exit(1)

        # Guardar JSON raw siempre
        save_json(all_qa, ts)

    if args.only_json:
        print("\n[--only-json] Terminado. Solo se generó el JSON.")
        return

    # ── Generar .py ───────────────────────────────────────────────────────────
    version  = next_version()
    print(f"\n[FASE 2] Generando test_dataset_v{version}.py...")
    py_path  = generate_py_module(all_qa, version, ts)

    # ── Resumen final ─────────────────────────────────────────────────────────
    easy_n   = sum(1 for i in all_qa if i.get("difficulty") == "easy")
    medium_n = sum(1 for i in all_qa if i.get("difficulty") == "medium")
    sources  = {i.get("source", "?") for i in all_qa}

    print("\n" + "=" * 65)
    print("  RESUMEN FINAL")
    print("=" * 65)
    print(f"  PDFs procesados : {len(sources)}")
    print(f"  Total pares QA  : {len(all_qa)}")
    print(f"  Easy            : {easy_n}")
    print(f"  Medium          : {medium_n}")
    print(f"  Archivo JSON    : dataset_externos_{ts}.json")
    print(f"  Módulo Python   : {py_path}")
    print("=" * 65)
    print(f"\n  Para evaluar con tu pipeline:")
    print(f"  → En evaluate_ragas.py cambia la importación:")
    print(f"    from test_dataset_v{version} import TEST_DATASET")
    print()


if __name__ == "__main__":
    main()
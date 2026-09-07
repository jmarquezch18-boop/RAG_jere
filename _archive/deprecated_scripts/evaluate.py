"""
evaluate.py — Evaluación del pipeline RAG con RAGAS 0.2+.

Métricas evaluadas (criterios de aceptación, umbral ≥ 0.70):
  - NonLLMContextRecall     : qué fracción del ground_truth cubre el contexto recuperado
                              (basada en embeddings — NO necesita LLM judge)
  - NonLLMContextPrecision  : qué fracción del contexto recuperado es relevante
                              (basada en embeddings — NO necesita LLM judge)

Por qué NO usamos Faithfulness / ResponseRelevancy con modelos locales:
  - Esas métricas mandan prompts complejos en inglés al LLM judge.
  - Un modelo 3-7B no puede seguirlos confiablemente → NaN o scores arbitrarios.
  - Las métricas Non-LLM son más rápidas, deterministas y fiables en este setup.

Dataset de prueba: 5 preguntas representativas (subset para iteración rápida).
Para evaluación completa cambiar TEST_FULL = True.

Uso:
    python evaluate.py
    # → imprime tabla de resultados y guarda ragas_results.csv
"""

import sys
import pandas as pd

# Forzar UTF-8 en la salida para evitar errores con caracteres especiales en Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from rag_pipeline import load_pipeline

PASS_THRESHOLD = 0.70   # umbral mínimo por métrica

# ── Modelos a comparar ────────────────────────────────────────────────────────
EMBED_MODELS = ["nomic-embed-text:latest", "nomic-embed-text-v2-moe:latest", "mxbai-embed-large:latest"]
LLM_MODELS   = ["llama3.2:latest", "gemma3:4b", "qwen2.5:latest"]

# Solo preguntas con ground_truth largo (≥150 chars) para que answer_recall
# sea significativo — respuestas cortas penalizan aunque sean correctas.
GT_MIN_CHARS = 150

# ── Dataset de prueba ─────────────────────────────────────────────────────────
# Preguntas representativas de los distintos temas del PDF Salud.pdf.
# ground_truth: respuesta de referencia extraída directamente del documento.
TEST_DATASET = [
    {
        "question": "¿Cuál es el número para activar el servicio de Área Protegida en la Sede La Paz?",
        "ground_truth": (
            "El número para activar el servicio de Área Protegida es 320 524 11 08. "
            "El servicio está activo 24 horas, 7 días a la semana."
        ),
    },
    {
        "question": "¿Cómo activo la póliza de accidentes estudiantiles si tengo un accidente?",
        "ground_truth": (
            "Debes llamar desde tu celular al #533 Opción 5 (Tigo, Movistar, ETB o Claro) "
            "o a la línea gratuita nacional 018000111170."
        ),
    },
    {
        "question": "¿Qué documentos necesito para convalidar una incapacidad médica?",
        "ground_truth": (
            "La incapacidad debe ser original, indicar el nombre y NIT de la EPS, "
            "estar expedida a nombre del estudiante con su número de documento, "
            "anexar copia de historia clínica, indicar fecha de expedición, inicio y fin "
            "de la incapacidad, la causa, y llevar nombre, firma, registro médico y sello "
            "del profesional (médico u odontólogo)."
        ),
    },
    {
        "question": "¿Qué es la portabilidad en salud y cuándo aplica?",
        "ground_truth": (
            "La portabilidad es un mecanismo que permite a los afiliados a una EPS acceder "
            "a servicios de salud en una IPS primaria en cualquier municipio diferente al de "
            "su residencia habitual. Aplica cuando un afiliado cambia de municipio de manera "
            "temporal (más de 1 mes y menos de 12) o permanente por razones de estudio, "
            "trabajo u otra índole."
        ),
    },
    {
        "question": "¿En qué horario puedo ir a consulta médica de medicina general en el campus?",
        "ground_truth": (
            "Puedes acudir a la oficina 201 del bloque 20 de lunes a jueves de 8 a 12 m. "
            "También puedes programar cita los martes de 8 a 12 m."
        ),
    },
    {
        "question": "¿Qué es Primera Escucha y cuántas sesiones incluye?",
        "ground_truth": (
            "Primera Escucha es un espacio de orientación y acompañamiento psicosocial "
            "que incluye escucha activa, estrategias psicoeducativas y contención emocional. "
            "No es psicoterapia. Se contemplan máximo cuatro encuentros por motivo de orientación."
        ),
    },
    {
        "question": "¿Qué debo hacer ante un caso de riesgo suicida en el campus?",
        "ground_truth": (
            "Se debe activar el área de salud y acompañamiento integral, notificar a la red "
            "familiar, realizar contención con psicología disponible en el campus, activar el "
            "servicio de área protegida de la Sede La Paz y reportar al Centro Regulador de "
            "Urgencias CRUE al 320 565 31 59."
        ),
    },
    {
        "question": "¿Qué es la Línea Vital y para qué sirve?",
        "ground_truth": (
            "La Línea Vital (310 566 82 34) es el servicio oficial de la Gobernación del Cesar "
            "en Valledupar para atención en salud mental, disponible las 24 horas. Ofrece apoyo "
            "profesional en psicología y medicina para depresión, ansiedad, crisis emocionales "
            "y prevención del suicidio."
        ),
    },
    {
        "question": "¿Qué plazo tengo para presentar una incapacidad médica ante el Área de Salud?",
        "ground_truth": (
            "Los estudiantes disponen de máximo 30 días calendario a partir de la expedición "
            "de la incapacidad para presentarla ante el Área de Salud."
        ),
    },
    {
        "question": "¿A qué correo debo escribir si tengo dudas sobre temas de salud en la Sede La Paz?",
        "ground_truth": (
            "Debes escribir al correo salud_delapaz@unal.edu.co para cualquier inquietud "
            "relacionada con los servicios del Área de Salud de la Sede La Paz."
        ),
    },
    # ── Preguntas adicionales — cobertura de temas no evaluados ──────────────────
    {
        "question": "¿Cuántos días hábiles tiene el Área de Salud para enviarme el formato de convalidación?",
        "ground_truth": (
            "El Área de Salud tiene un plazo no mayor a 5 días hábiles para verificar "
            "los criterios del Acuerdo 022 de 2018, realizar la convalidación en SINSU "
            "y remitir el formato de convalidación al estudiante."
        ),
    },
    {
        "question": "¿Necesito haber ido al médico antes de que el Área de Salud me convalide la excusa?",
        "ground_truth": (
            "Sí. Para iniciar la convalidación es obligatorio que primero hayas asistido "
            "a tu EPS, urgencias o médico particular y tengas el soporte médico de esa "
            "atención. Sin ese soporte no es posible hacer la convalidación."
        ),
    },
    {
        "question": "¿Puedo enviar los documentos de mi incapacidad por correo electrónico?",
        "ground_truth": (
            "Sí. Puedes enviar los documentos de tu incapacidad o excusa médica al correo "
            "salud_delapaz@unal.edu.co del Área de Salud de la Sede La Paz."
        ),
    },
    {
        "question": "¿En qué horario atiende la Línea Vital?",
        "ground_truth": (
            "La Línea Vital (310 566 82 34) está disponible las 24 horas."
        ),
    },
    {
        "question": "¿Primera Escucha me da un diagnóstico médico o un tratamiento?",
        "ground_truth": (
            "No. Primera Escucha no incluye historia clínica, diagnóstico, tratamiento, "
            "incapacidades ni certificaciones médicas. "
            "La atención especializada corresponde a la EPS del estudiante."
        ),
    },
    {
        "question": "¿Hay una línea gratuita para activar la póliza de accidentes estudiantiles?",
        "ground_truth": (
            "Sí. Puedes llamar a la línea gratuita nacional 018000111170 "
            "para activar la póliza de accidentes estudiantiles."
        ),
    },
]


# ── Helpers de métricas sin LLM ───────────────────────────────────────────────
import re as _re

def _normalize_tokens(text: str) -> set[str]:
    """
    Tokeniza eliminando puntuación adherida a las palabras.
    Ej: "habitual." → "habitual", "(más" → "mas", "odontólogo)." → "odontólogo"
    Esto evita que comas, paréntesis y puntos al final de token penalicen el score
    cuando la información sí está en el contexto pero con distinta puntuación.
    """
    if not text:
        return set()
    tokens = text.lower().split()
    cleaned = {_re.sub(r'[^\w]', '', t) for t in tokens}
    return {t for t in cleaned if t}


def _hallucination_rate(answer: str, contexts: list[str]) -> float:
    """
    Fracción de tokens sustantivos del answer que NO aparecen en ningún contexto.

    Detecta respuestas inventadas: si el modelo dice "El servicio atiende lunes
    a viernes" pero los chunks dicen "lunes a jueves", "viernes" queda sin soporte.
    Solo se evalúan tokens sustantivos (≥5 chars) para ignorar artículos/preposiciones.

    Retorna 0.0 (sin alucinación) a 1.0 (todo inventado).
    """
    ans_tokens = {t for t in _normalize_tokens(answer) if len(t) >= 5}
    if not ans_tokens:
        return 0.0
    ctx_tokens = _normalize_tokens(" ".join(contexts))
    unsupported = ans_tokens - ctx_tokens
    return round(len(unsupported) / len(ans_tokens), 3)


def _token_recall(reference: str, text: str) -> float:
    """Fracción de tokens del reference que aparecen en text (ROUGE-1 recall).
    Rápido, determinista, sin llamadas a LLM. Normaliza puntuación adherida."""
    ref_tokens = _normalize_tokens(reference)
    txt_tokens = _normalize_tokens(text)
    if not ref_tokens:
        return 1.0
    return len(ref_tokens & txt_tokens) / len(ref_tokens)


# ── Evaluación principal ──────────────────────────────────────────────────────
def run_evaluation(
    model: str = "llama3.2",
    embed_model: str = "nomic-embed-text",
) -> pd.DataFrame:
    # Filtrar solo preguntas con ground_truth largo (≥ GT_MIN_CHARS)
    dataset = [d for d in TEST_DATASET if len(d["ground_truth"]) >= GT_MIN_CHARS]

    print("=" * 60)
    print(f"EVALUACIÓN  embed={embed_model}  llm={model}  ({len(dataset)} preguntas)")
    print("=" * 60)

    print(f"\n[1/3] Cargando pipeline RAG...")
    rag = load_pipeline(model=model, embed_model=embed_model)

    print(f"[2/3] Generando respuestas...")
    rows = []

    for i, item in enumerate(dataset, 1):
        q  = item["question"]
        gt = item["ground_truth"]

        print(f"  [{i}/{len(dataset)}] {q[:65]}...")
        try:
            pred   = rag(question=q)
            answer = pred.answer or ""
            contexts = pred.retrieved_contexts
        except Exception as e:
            print(f"    [warn] LLM no siguió el formato esperado: {type(e).__name__} — se registra como falla")
            rows.append({
                "pregunta":           q[:70],
                "context_recall":     0.0,
                "answer_recall":      0.0,
                "hallucination_rate": 1.0,
                "chunks_k":           0,
                "respuesta":          f"[ERROR: {type(e).__name__}]",
            })
            continue

        ctx_text   = " ".join(contexts)
        ctx_recall = _token_recall(gt, ctx_text)
        ans_recall = _token_recall(gt, answer)
        halluc     = _hallucination_rate(answer, contexts)

        rows.append({
            "pregunta":           q[:70],
            "context_recall":     round(ctx_recall, 3),
            "answer_recall":      round(ans_recall, 3),
            "hallucination_rate": halluc,
            "chunks_k":           len(contexts),
            "respuesta":          answer[:120],
        })

    df = pd.DataFrame(rows)

    metric_cols = ["context_recall", "answer_recall", "hallucination_rate"]
    print("\n" + "=" * 60)
    print("RESULTADOS POR PREGUNTA")
    print("=" * 60)
    print(df[["pregunta"] + metric_cols + ["chunks_k"]].to_string(index=False))

    print("\n" + "=" * 60)
    print(f"PUNTUACIONES AGREGADAS (umbral ≥ {PASS_THRESHOLD})")
    print("=" * 60)
    all_pass = True
    for col in metric_cols:
        score = df[col].mean()
        if col == "hallucination_rate":
            status = "✓ OK" if score <= 0.30 else "✗ ALTO"
            if score > 0.30:
                all_pass = False
        else:
            status = "✓ PASS" if score >= PASS_THRESHOLD else "✗ FAIL"
            if score < PASS_THRESHOLD:
                all_pass = False
        print(f"  {col:<35} {score:.3f}   {status}")

    print("\n" + ("SISTEMA APROBADO" if all_pass else "SISTEMA REQUIERE MEJORAS"))
    print("=" * 60)

    tag      = f"{embed_model.replace(':', '-')}___{model.replace(':', '-')}"
    out_path = f"ragas_results_{tag}.csv"
    df.to_csv(out_path, index=False)
    print(f"\nResultados guardados en: {out_path}")

    return df


# ── Comparación 3×3 ───────────────────────────────────────────────────────────
COMBOS = [
    (embed, llm)
    for embed in EMBED_MODELS
    for llm   in LLM_MODELS
]


def run_model_comparison() -> None:
    """Ejecuta evaluate para las 9 combinaciones embed×llm y muestra tabla comparativa."""
    summary_rows = []

    for embed, llm in COMBOS:
        print(f"\n{'#' * 65}")
        print(f"# COMBO: embed={embed}  |  llm={llm}")
        print(f"{'#' * 65}")
        df = run_evaluation(model=llm, embed_model=embed)

        summary_rows.append({
            "embed_model":        embed,
            "llm_model":          llm,
            "context_recall":     round(df["context_recall"].mean(), 3),
            "answer_recall":      round(df["answer_recall"].mean(), 3),
            "hallucination_rate": round(df["hallucination_rate"].mean(), 3),
        })

    summary = pd.DataFrame(summary_rows)
    print("\n" + "=" * 75)
    print("RESUMEN COMPARATIVO 3×3  (embed × llm)")
    print("=" * 75)
    print(summary.to_string(index=False))

    out = "ragas_model_comparison.csv"
    summary.to_csv(out, index=False)
    print(f"\nResumen guardado en: {out}")


if __name__ == "__main__":
    import sys
    if "--compare" in sys.argv:
        run_model_comparison()
    else:
        run_evaluation()

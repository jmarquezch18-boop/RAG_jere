"""Muestra la comparación de los 3 sistemas (Corrida 4) como tablas
bonitas en la terminal — para capturas de pantalla, mostrarle al
director/tutor sin tener que abrir Excel.

Uso (PowerShell necesita forzar UTF-8 primero, si no los acentos y los
bordes de la tabla salen mal — "M�trica" en vez de "Métrica"):
    $env:PYTHONIOENCODING = "utf-8"
    python tools/mostrar_comparacion.py

En bash/Git Bash: export PYTHONIOENCODING=utf-8 antes de correrlo.
"""

from pathlib import Path

import pandas as pd
from rich.console import Console
from rich.table import Table

REPO = Path(__file__).resolve().parents[1]
console = Console()

ARCHIVOS = {
    "Línea base": {
        "v2": [
            "results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_164855.csv",
            "results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_172957.csv",
            "results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_180954.csv",
        ],
        "v5": [
            "results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_184925.csv",
            "results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_211034.csv",
            "results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_233005.csv",
        ],
    },
    "Agentic anterior": {
        "v2": [
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_121101.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_124704.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_132206.csv",
        ],
        "v5": [
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_135830.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_155629.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_175411.csv",
        ],
    },
    "Agentic robusto": {
        "v2": [
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_014851.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_023100.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_031536.csv",
        ],
        "v5": [
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_035747.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_064146.csv",
            "results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_092754.csv",
        ],
    },
}

METRICAS = [
    ("faithfulness", "Faithfulness", False),
    ("answer_relevancy", "Answer Relevancy", False),
    ("context_precision", "Context Precision", False),
    ("context_recall", "Context Recall", False),
    ("latency_s", "Latencia (s)", True),  # True = menor es mejor
]


def media_sistema(dataset: str) -> dict:
    medias = {}
    for sistema, por_dataset in ARCHIVOS.items():
        corridas = []
        for archivo in por_dataset[dataset]:
            df = pd.read_csv(REPO / archivo, encoding="utf-8-sig")
            corridas.append({m: df[m].mean() for m, _, _ in METRICAS})
        tabla = pd.DataFrame(corridas)
        medias[sistema] = tabla.mean()
    return medias


def tabla_dataset(dataset: str, titulo: str) -> Table:
    medias = media_sistema(dataset)
    sistemas = list(ARCHIVOS.keys())

    table = Table(title=titulo, title_style="bold cyan", show_lines=True)
    table.add_column("Métrica", style="bold")
    for s in sistemas:
        table.add_column(s, justify="right")

    for col, nombre, menor_mejor in METRICAS:
        valores = [medias[s][col] for s in sistemas]
        mejor = min(valores) if menor_mejor else max(valores)
        fila = [nombre]
        for v in valores:
            txt = f"{v:.3f}" if col != "latency_s" else f"{v:.1f}s"
            if abs(v - mejor) < 1e-9:
                txt = f"[bold green]{txt}[/bold green]"
            fila.append(txt)
        table.add_row(*fila)

    return table


def main():
    console.print()
    console.print(tabla_dataset("v2", "v2 — 15 preguntas (media de 3 corridas)"))
    console.print()
    console.print(tabla_dataset("v5", "v5 — 78 preguntas (media de 3 corridas)"))
    console.print()
    console.print(
        "[dim]Verde = mejor valor de la fila. Fuente: Corrida 4, ver "
        "docs/A_arquitecturas_rag/2.3_comparacion_resultados.md[/dim]"
    )


if __name__ == "__main__":
    main()

"""Muestra el progreso (%) de la corrida de línea base (Paso 6: 3x v2 + 3x v5).

Uso (desde D:\\TDG-juan\\RAG, con el .venv activo o directo):
    .venv\\Scripts\\python.exe tools\\ver_progreso.py

Lee _baseline_run_log.txt y calcula el % ponderado por cantidad de
preguntas (v5 pesa más que v2 porque tiene 78 preguntas contra 15) — un
"33% de corridas completadas" NO es lo mismo que "33% del tiempo total",
porque las corridas de v5 tardan ~5x más que las de v2. Este script pondera
correctamente para que el % refleje tiempo real, no solo cantidad de
corridas.
"""

import re
import sys
from pathlib import Path

# Windows a veces abre la consola en cp1252, que no puede imprimir ✅/→.
# Forzar UTF-8 acá para que el script funcione sin que el usuario tenga que
# configurar nada (mismo fix que ya usa evaluate_ragas.py).
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LOG = Path(r"D:\TDG-juan\RAG\_baseline_run_log.txt")

# Tamaño de cada dataset (preguntas), usado como "peso" de cada corrida.
SIZES = {"v2": 15, "v5": 78}
RUNS_PER_VERSION = 3
TOTAL_WEIGHT = sum(SIZES[v] * RUNS_PER_VERSION for v in SIZES)


def main():
    if not LOG.exists():
        print(f"No se encontró {LOG} — ¿ya se inició la corrida?")
        sys.exit(1)

    text = LOG.read_text(encoding="utf-8", errors="replace")

    # Cada corrida empieza con "=== v2 run 1/3 ===" o similar.
    run_starts = list(re.finditer(r"=== (v[25]) run (\d)/3 ===", text))
    if not run_starts:
        print("Corrida no iniciada todavía (o log vacío).")
        sys.exit(0)

    if "TODAS LAS CORRIDAS TERMINADAS" in text:
        print("✅ Las 6 corridas terminaron. Progreso: 100%.")
        sys.exit(0)

    completed_weight = 0.0
    last_start = run_starts[-1]
    current_version, current_run_num = last_start.group(1), last_start.group(2)

    # Todo lo anterior a la última corrida iniciada cuenta como completado
    # (cada "=== ... ===" solo aparece cuando la corrida anterior ya terminó).
    for m in run_starts[:-1]:
        v = m.group(1)
        completed_weight += SIZES[v]

    # Progreso dentro de la corrida actual: última línea "Evaluating: NN%"
    # después del último "=== ... ===" (tqdm sobreescribe con \r, así que
    # puede haber muchas en una sola "línea" real del archivo).
    current_section = text[last_start.end():]
    pct_matches = re.findall(r"Evaluating:\s*(\d+)%", current_section)
    current_pct = int(pct_matches[-1]) / 100 if pct_matches else 0.0

    current_weight = SIZES[current_version] * current_pct
    total_done = completed_weight + current_weight
    overall_pct = 100 * total_done / TOTAL_WEIGHT

    run_index = len(run_starts)  # 1..6, corrida actual (empezando en 1)
    print(f"Progreso total: {overall_pct:.1f}%")
    print(f"Corrida actual: {run_index}/6 "
          f"({current_version} run {current_run_num}/3, "
          f"{SIZES[current_version]} preguntas)")
    if pct_matches:
        print(f"  → dentro de esta corrida, evaluando con RAGAS: {pct_matches[-1]}%")
    else:
        print("  → todavía generando respuestas (antes de la fase de evaluación RAGAS)")


if __name__ == "__main__":
    main()

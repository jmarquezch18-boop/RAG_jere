"""Prueba estadística (bootstrap pareado) para las comparaciones de la Actividad 2.3.

Responde una sola pregunta para cada comparación "sistema A vs. sistema B":
¿la diferencia entre los promedios es real o puede ser casualidad?

Cómo funciona (en palabras simples):
  1. Para cada sistema se juntan sus 3 repeticiones y se saca, POR PREGUNTA, el
     promedio de cada métrica (así el ruido del juez entre repeticiones se suaviza).
  2. Se emparejan las preguntas que calificaron AMBOS sistemas (mismo texto de
     pregunta) y se calcula, pregunta por pregunta, la diferencia B − A.
  3. Bootstrap: se arman 10.000 "listas falsas" de preguntas, sacando al azar con
     reemplazo de las preguntas reales, y se calcula la diferencia promedio de cada
     una. El 95% central de esos 10.000 valores es el intervalo de confianza (IC 95%).
     Si el intervalo NO toca el cero, la diferencia es real; si lo toca, no se puede
     afirmar que un sistema sea mejor que el otro.
  4. Además: p-valor por permutación (se le cambia el signo al azar a cada diferencia,
     10.000 veces) y ese p corregido por Holm, porque se hacen muchas pruebas a la vez
     y algunas saldrían "significativas" solo por azar.

No necesita Ollama, GPU ni el entorno del RAG: solo lee los CSV que ya existen, incluso
los que están en otras ramas (con `git show rama:ruta`, sin cambiar de rama). Usa
solo numpy y pandas, poca RAM y tarda segundos.

Uso:
    python tools/prueba_estadistica_bootstrap.py
    python tools/prueba_estadistica_bootstrap.py --B 20000 --seed 7

Salida (en results/2_comparacion/, = config.RESULTS_COMPARISON_DIR):
    bootstrap_pareado_<timestamp>.csv   una fila por comparación × dataset × métrica
    bootstrap_pareado_<timestamp>.md    las mismas tablas, legibles, con la lectura
"""

import argparse
import io
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Misma carpeta que config.RESULTS_COMPARISON_DIR. No se importa src.config para no
# exigir OLLAMA_URL: este script no habla con ningún modelo.
OUT_DIR = ROOT / "results" / "2_comparacion"

METRICAS = ["faithfulness", "answer_relevancy", "context_precision", "context_recall", "latency_s"]
# En latencia, menos es mejor; en el resto, más es mejor.
MENOS_ES_MEJOR = {"latency_s"}

# ── Sistemas: de dónde sale cada corrida (rama + timestamps de los CSV) ──────────────
# Fuente de cada lista: docs/A_arquitecturas_rag/2.3_comparacion_resultados.md (§CSV
# fuente, Corrida 4) y 2.4_historial_experimentos.md (E20 Corrida 6, E23 modelos nuevos).
# El dataset (v2 o v5) de cada CSV se detecta solo, por las preguntas que trae.
SISTEMAS = {
    "base_C4": dict(
        nombre="Línea base (Corrida 4)", ref="master", carpeta="results/1_baseline",
        ts=["20261019_164855", "20261019_172957", "20261019_180954",
            "20261019_184925", "20261019_211034", "20261019_233005"]),
    "anterior_C4": dict(
        nombre="Agentic anterior (Corrida 4)", ref="master", carpeta="results/2_agentic",
        ts=["20261020_121101", "20261020_124704", "20261020_132206",
            "20261020_135830", "20261020_155629", "20261020_175411"]),
    "robusto_C4": dict(
        nombre="Agentic robusto (Corrida 4)", ref="master", carpeta="results/2_agentic",
        ts=["20261020_014851", "20261020_023100", "20261020_031536",
            "20261020_035747", "20261020_064146", "20261020_092754"]),
    "anterior_C6": dict(
        nombre="Agentic anterior + fix demos (Corrida 6, referencia vigente)",
        ref="agentic-v1-anterior-kb-nuevo", carpeta="results/2_agentic",
        ts=["20261105_143403", "20261105_152019", "20261105_162542",
            "20261105_172730", "20261105_205404", "20261106_002059"]),
    "robusto_C6": dict(
        nombre="Agentic robusto sin chequeo LLM (Corrida 6)",
        ref="corrida-6-a2-robusto-formal", carpeta="results/2_agentic",
        ts=["20261106_034411", "20261106_045413", "20261106_060140",
            "20261106_071218", "20261106_111602", "20261106_154055"]),
    "anterior_nuevos": dict(
        nombre="Agentic anterior, modelos nuevos (E23)",
        ref="agentic-v1-anterior-modelos-nuevos", carpeta="results/2_agentic",
        ts=["20261110_060936", "20261110_064429", "20261110_071757",
            "20261110_075340", "20261110_095227", "20261110_115043"]),
    "robusto_nuevos": dict(
        nombre="Agentic robusto, modelos nuevos (E23)",
        ref="agentic-v2-robusto-modelos-nuevos", carpeta="results/2_agentic",
        ts=["20261110_134905", "20261110_143021", "20261110_151301",
            "20261110_155319", "20261110_183431", "20261110_211431"]),
}

# (referencia A, sistema B, grupo). La diferencia se reporta como B − A.
COMPARACIONES = [
    ("base_C4", "anterior_C4", "Corrida 4 (tabla vigente de 2.3)"),
    ("base_C4", "robusto_C4", "Corrida 4 (tabla vigente de 2.3)"),
    ("anterior_C4", "robusto_C4", "Corrida 4 (tabla vigente de 2.3)"),
    ("base_C4", "anterior_C6", "Referencias vigentes (Corrida 6)"),
    ("base_C4", "robusto_C6", "Referencias vigentes (Corrida 6)"),
    ("anterior_C6", "robusto_C6", "Referencias vigentes (Corrida 6)"),
    ("anterior_C6", "anterior_nuevos", "E23: modelos nuevos vs. viejos"),
    ("robusto_C4", "robusto_nuevos", "E23: modelos nuevos vs. viejos"),
]


def _git(*args) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def _norm(q: str) -> str:
    return re.sub(r"\s+", " ", str(q)).strip().lower()


def _preguntas_dataset(version: str) -> set:
    sys.path.insert(0, str(ROOT / "evaluation" / "datasets"))
    mod = __import__(f"test_dataset_{version}")
    return {_norm(item["question"]) for item in mod.TEST_DATASET}


def cargar_sistema(clave: str, q_v2: set, log: list) -> dict:
    """Devuelve {dataset: DataFrame por pregunta (promedio de las repeticiones)}."""
    s = SISTEMAS[clave]
    try:
        archivos = _git("ls-tree", "-r", "--name-only", s["ref"], s["carpeta"]).decode().split("\n")
    except subprocess.CalledProcessError:
        log.append(f"- **{clave}**: la rama `{s['ref']}` no existe en este clon; se omite.")
        return {}
    por_dataset = {"v2": [], "v5": []}
    for ts in s["ts"]:
        cand = [a for a in archivos if "ragas_official_" in a and ts in a
                and "rejudged" not in a and a.endswith(".csv")]
        if len(cand) != 1:
            log.append(f"- **{clave}**: no se encontró un único CSV para `{ts}` en `{s['ref']}` ({len(cand)}); se omite esa repetición.")
            continue
        df = pd.read_csv(io.BytesIO(_git("show", f"{s['ref']}:{cand[0]}")), encoding="utf-8-sig")
        df["q"] = df["question"].map(_norm)
        en_v2 = df["q"].isin(q_v2).mean()
        ds = "v2" if (en_v2 > 0.5 or len(df) <= 15) else "v5"
        por_dataset[ds].append(df)
        log.append(f"- {clave} · `{ts}` → {ds} ({len(df)} preguntas calificadas) · `{s['ref']}:{cand[0]}`")
    out = {}
    for ds, dfs in por_dataset.items():
        if not dfs:
            continue
        todo = pd.concat(dfs, ignore_index=True)
        cols = [m for m in METRICAS if m in todo.columns]
        agg = todo.groupby("q")[cols].mean()          # promedio por pregunta (NaN se ignoran)
        agg["n_reps"] = todo.groupby("q").size()
        out[ds] = agg
    return out


def bootstrap_ic(d: np.ndarray, B: int, rng) -> tuple:
    idx = rng.integers(0, len(d), size=(B, len(d)))
    medias = d[idx].mean(axis=1)
    lo, hi = np.percentile(medias, [2.5, 97.5])
    return float(lo), float(hi)


def permutacion_p(d: np.ndarray, B: int, rng) -> float:
    signos = rng.choice([-1.0, 1.0], size=(B, len(d)))
    nulas = np.abs((signos * d).mean(axis=1))
    obs = abs(d.mean())
    return float((1 + np.sum(nulas >= obs - 1e-12)) / (B + 1))


def holm(p: np.ndarray) -> np.ndarray:
    orden = np.argsort(p)
    m = len(p)
    ajust = np.empty(m)
    acum = 0.0
    for rango, i in enumerate(orden):
        acum = max(acum, min(1.0, (m - rango) * p[i]))
        ajust[i] = acum
    return ajust


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--B", type=int, default=10_000, help="remuestreos del bootstrap y de la permutación")
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)

    q_v2 = _preguntas_dataset("v2")
    log = []
    datos = {k: cargar_sistema(k, q_v2, log) for k in SISTEMAS}

    filas = []
    for a, b, grupo in COMPARACIONES:
        if not datos.get(a) or not datos.get(b):
            continue
        for ds in ["v2", "v5", "v2+v5"]:
            if ds == "v2+v5":
                if not all(x in datos[a] and x in datos[b] for x in ["v2", "v5"]):
                    continue
                A = pd.concat([datos[a]["v2"], datos[a]["v5"]])
                Bdf = pd.concat([datos[b]["v2"], datos[b]["v5"]])
            else:
                if ds not in datos[a] or ds not in datos[b]:
                    continue
                A, Bdf = datos[a][ds], datos[b][ds]
            comunes = A.index.intersection(Bdf.index)
            for m in METRICAS:
                if m not in A.columns or m not in Bdf.columns:
                    continue
                par = pd.DataFrame({"A": A.loc[comunes, m], "B": Bdf.loc[comunes, m]}).dropna()
                if len(par) < 5:
                    continue
                d = (par["B"] - par["A"]).to_numpy()
                lo, hi = bootstrap_ic(d, args.B, rng)
                filas.append(dict(
                    grupo=grupo, A=a, B=b, dataset=ds, metrica=m, n_pares=len(par),
                    n_calificadas_A=int(A[m].notna().sum()), n_calificadas_B=int(Bdf[m].notna().sum()),
                    media_A=par["A"].mean(), media_B=par["B"].mean(), diferencia=d.mean(),
                    ic95_bajo=lo, ic95_alto=hi, p_perm=permutacion_p(d, args.B, rng)))

    res = pd.DataFrame(filas)
    res["p_holm"] = holm(res["p_perm"].to_numpy())

    def veredicto(r):
        if r.ic95_bajo <= 0 <= r.ic95_alto:
            return "no se puede afirmar"
        mejor = (r.diferencia < 0) if r.metrica in MENOS_ES_MEJOR else (r.diferencia > 0)
        txt = "B mejor" if mejor else "B peor"
        return txt + ("" if r.p_holm < 0.05 else " (no resiste Holm)")
    res["veredicto"] = res.apply(veredicto, axis=1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = OUT_DIR / f"bootstrap_pareado_{ts}.csv"
    res.to_csv(csv_path, index=False, encoding="utf-8-sig", float_format="%.4f")

    md = [f"# Prueba estadística — bootstrap pareado ({ts})", "",
          f"Generado por `tools/prueba_estadistica_bootstrap.py` (B = {args.B}, semilla = {args.seed}).",
          "Diferencia = **B − A**, sobre las preguntas que calificaron ambos sistemas (promedio de las 3",
          "repeticiones por pregunta). IC 95% por bootstrap percentil; p por permutación de signos;",
          f"p_holm corregido por Holm sobre las {len(res)} pruebas de este archivo.", "",
          "**Cómo leerlo:** si el IC 95% no incluye el 0, la diferencia es real (✓). Si lo incluye, no se",
          "puede afirmar que un sistema sea mejor que el otro en esa métrica (—). En latencia, una",
          "diferencia negativa es B más rápido. \"No resiste Holm\" = el IC no toca el 0 pero, al",
          "corregir por hacer muchas pruebas a la vez, ya no es concluyente.", ""]
    for grupo in dict.fromkeys(res["grupo"]):
        md += [f"## {grupo}", ""]
        sub = res[res["grupo"] == grupo]
        for (a, b) in dict.fromkeys(zip(sub["A"], sub["B"])):
            s2 = sub[(sub["A"] == a) & (sub["B"] == b)]
            md += [f"### B = {SISTEMAS[b]['nombre']}  vs.  A = {SISTEMAS[a]['nombre']}", "",
                   "| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |",
                   "|---|---|---|---|---|---|---|---|---|"]
            for r in s2.itertuples():
                marca = "—" if r.veredicto == "no se puede afirmar" else "✓"
                md.append(f"| {r.metrica} | {r.dataset} | {r.n_pares} | {r.media_A:.3f} | {r.media_B:.3f} | "
                          f"{r.diferencia:+.3f} | [{r.ic95_bajo:+.3f}, {r.ic95_alto:+.3f}] | {r.p_holm:.3f} | {marca} {r.veredicto} |")
            md.append("")
    md += ["## Preguntas calificadas por sistema", "",
           "El filtro dinámico descarta en cada corrida las preguntas sin contexto recuperable, así que",
           "no todos los sistemas se califican sobre las mismas preguntas. Las tablas de arriba solo",
           "comparan las preguntas comunes; los promedios de 2.3 usan todas las de cada sistema.", "",
           "| Sistema | Dataset | Preguntas distintas calificadas |", "|---|---|---|"]
    for k, pords in datos.items():
        for ds, df in pords.items():
            md.append(f"| {SISTEMAS[k]['nombre']} | {ds} | {len(df)} |")
    md += ["", "## CSV usados", ""] + log + [""]
    md_path = OUT_DIR / f"bootstrap_pareado_{ts}.md"
    md_path.write_text("\n".join(md), encoding="utf-8")

    pd.set_option("display.width", 200)
    print(res[["A", "B", "dataset", "metrica", "n_pares", "diferencia", "ic95_bajo", "ic95_alto", "p_holm", "veredicto"]]
          .to_string(index=False, float_format=lambda x: f"{x:+.3f}"))
    print(f"\nGuardado:\n  {csv_path}\n  {md_path}")


if __name__ == "__main__":
    main()

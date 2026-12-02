"""Arma el Excel de la prueba con usuarios: solo quienes respondieron la encuesta.

AGREGADO 2026-12-01. Cruza logs/encuesta_respuestas.jsonl (calificaciones,
ver tools/enviar_encuesta.py) con logs/chat_full_log.jsonl (todas las
conversaciones) y deja logs/resultados_prueba_usuarios.xlsx con 3 hojas:

  - Resumen:        una fila por participante (código P01, P02...), sus notas,
                    su comentario, cuántas preguntas hizo y el tiempo medio.
  - Totales:        promedios y número de participantes.
  - Conversaciones: todas las preguntas y respuestas de esos participantes.

Quien no respondió la encuesta no entra. Si alguien respondió dos veces,
cuenta su última respuesta. El Excel tiene nombres reales: se queda en
logs/ (fuera del repo, ver .gitignore).

Uso (desde la raíz del worktree):
    python tools/exportar_encuesta_excel.py
    python tools/exportar_encuesta_excel.py --desde 2026-12-01
"""

import argparse
import datetime as dt
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
LOGS = RAIZ / "logs"


def leer_jsonl(ruta: Path) -> pd.DataFrame:
    filas = []
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if linea:
                filas.append(json.loads(linea))
    return pd.DataFrame(filas)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--desde", default=(dt.date.today() - dt.timedelta(days=7)).isoformat(),
                    help="fecha AAAA-MM-DD desde la que cuentan las conversaciones (por defecto, hace 7 días)")
    ap.add_argument("--salida", default=str(LOGS / "resultados_prueba_usuarios.xlsx"))
    args = ap.parse_args()

    encuesta = leer_jsonl(LOGS / "encuesta_respuestas.jsonl")
    encuesta = encuesta.sort_values("timestamp").groupby("space", as_index=False).last()

    chats = leer_jsonl(LOGS / "chat_full_log.jsonl")
    chats = chats[(chats["timestamp"].str[:10] >= args.desde) & chats["space"].isin(encuesta["space"])]

    encuesta = encuesta.sort_values("timestamp").reset_index(drop=True)
    encuesta["participante"] = [f"P{i + 1:02d}" for i in range(len(encuesta))]
    codigos = dict(zip(encuesta["space"], encuesta["participante"]))

    por_persona = chats.groupby("space").agg(
        n_preguntas=("pregunta", "count"),
        tiempo_medio_s=("elapsed_s", "mean"),
        primera=("timestamp", "min"),
        ultima=("timestamp", "max"),
    ).reset_index()

    resumen = encuesta.merge(por_persona, on="space", how="left")
    resumen["tiempo_medio_s"] = resumen["tiempo_medio_s"].round(1)
    resumen = resumen.rename(columns={"timestamp": "fecha_encuesta", "estudiante": "nombre"})[[
        "participante", "nombre", "utilidad", "confianza", "comentario",
        "n_preguntas", "tiempo_medio_s", "primera", "ultima", "fecha_encuesta",
    ]]

    totales = pd.DataFrame([
        ("Participantes que respondieron", len(resumen)),
        ("Utilidad promedio (1-5)", round(resumen["utilidad"].mean(), 2)),
        ("Utilidad mediana (1-5)", resumen["utilidad"].median()),
        ("Confianza promedio (1-5)", round(resumen["confianza"].mean(), 2)),
        ("Confianza mediana (1-5)", resumen["confianza"].median()),
        ("% con utilidad 4 o 5", round(100 * (resumen["utilidad"] >= 4).mean(), 1)),
        ("% con confianza 4 o 5", round(100 * (resumen["confianza"] >= 4).mean(), 1)),
        ("Preguntas en total", int(resumen["n_preguntas"].fillna(0).sum())),
        ("Tiempo medio de respuesta (s)", round(chats["elapsed_s"].mean(), 1) if len(chats) else None),
    ], columns=["indicador", "valor"])

    conversaciones = chats.assign(participante=chats["space"].map(codigos)).sort_values(
        ["participante", "timestamp"])
    columnas = ["participante", "timestamp", "pregunta", "respuesta", "complejidad", "elapsed_s",
                "used_hyde", "crag_decision", "crag_max_score", "n_llm_calls", "n_retrievals"]
    conversaciones = conversaciones[[c for c in columnas if c in conversaciones.columns]]

    with pd.ExcelWriter(args.salida, engine="openpyxl") as xw:
        resumen.to_excel(xw, sheet_name="Resumen", index=False)
        totales.to_excel(xw, sheet_name="Totales", index=False)
        conversaciones.to_excel(xw, sheet_name="Conversaciones", index=False)
        for hoja in xw.sheets.values():
            hoja.freeze_panes = "A2"
            for col in hoja.columns:
                ancho = max(len(str(c.value or "")) for c in col[:50])
                hoja.column_dimensions[col[0].column_letter].width = min(max(10, ancho + 2), 60)

    print(f"Listo: {args.salida}")
    print(f"  {len(resumen)} participantes, {len(conversaciones)} preguntas")


if __name__ == "__main__":
    main()

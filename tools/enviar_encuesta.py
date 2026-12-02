"""Envía la encuesta de cierre de la prueba con usuarios por Google Chat.

AGREGADO 2026-12-01. Lee logs/chat_full_log.jsonl, toma cada espacio
(conversación) que le escribió al bot desde --desde, y le manda un mensaje
con 2 preguntas (1 a 5) + comentario opcional. Las respuestas las guarda
el servidor (ver _registrar_encuesta en src/channels/google_chat/server.py)
en logs/encuesta_respuestas.jsonl.

Uso (desde la raíz del worktree, con las mismas variables de entorno del
servidor — GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL — y el servidor corriendo
para recibir las respuestas):

    python tools/enviar_encuesta.py                      # solo muestra a quién
    python tools/enviar_encuesta.py --enviar             # envía de verdad
    python tools/enviar_encuesta.py --desde 2026-12-01 --excluir spaces/AAA --enviar

Se puede correr otra vez sin problema: quien ya la recibió no la vuelve a
recibir (salvo con --reenviar).
"""

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

LOGS = RAIZ / "logs"
LOG_COMPLETO = LOGS / "chat_full_log.jsonl"
ENVIADA = LOGS / "encuesta_enviada.json"

MENSAJE = (
    "¡Hola{nombre}! Gracias por probar el chatbot de Salud esta semana. "
    "Para cerrar la prueba, respóndeme en UN solo mensaje con dos números "
    "del 1 al 5 y, si quieres, un comentario:\n\n"
    "1) ¿Qué tan útiles te parecieron las respuestas? (1 = nada, 5 = mucho)\n"
    "2) ¿Confiarías en este chatbot para dudas de salud de la universidad? "
    "(1 = nada, 5 = totalmente)\n\n"
    "Ejemplo: *4 5 me gustaría que respondiera más rápido*"
)


def espacios_activos(desde: dt.date) -> dict:
    """space -> nombre del estudiante (el último visto), desde `desde`."""
    out = {}
    with open(LOG_COMPLETO, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            r = json.loads(linea)
            if not r.get("space") or r.get("timestamp", "")[:10] < desde.isoformat():
                continue
            out[r["space"]] = r.get("estudiante") or out.get(r["space"])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--desde", default=(dt.date.today() - dt.timedelta(days=7)).isoformat(),
                    help="fecha AAAA-MM-DD desde la que cuentan las conversaciones (por defecto, hace 7 días)")
    ap.add_argument("--excluir", nargs="*", default=[], help="espacios a no incluir (ej. el tuyo)")
    ap.add_argument("--enviar", action="store_true", help="enviar de verdad (sin esto solo muestra la lista)")
    ap.add_argument("--reenviar", action="store_true", help="enviar también a quien ya la recibió")
    args = ap.parse_args()

    desde = dt.date.fromisoformat(args.desde)
    espacios = {s: n for s, n in espacios_activos(desde).items() if s not in args.excluir}

    previo = {"espacios": [], "enviada_en": {}}
    if ENVIADA.exists():
        previo = json.loads(ENVIADA.read_text(encoding="utf-8"))
    ya = set(previo.get("espacios", []))

    print(f"Conversaciones desde {desde}: {len(espacios)}")
    for s, n in espacios.items():
        marca = " (ya la recibió)" if s in ya else ""
        print(f"  {s}  {n or '(sin nombre)'}{marca}")

    if not args.enviar:
        print("\nNo se envió nada. Agrega --enviar para mandarla.")
        return

    if not os.environ.get("GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL"):
        sys.exit("Falta GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL (ver lanzar_google_chat.bat).")

    from src.channels.google_chat.server import _create_message

    enviados = 0
    for s, n in espacios.items():
        if s in ya and not args.reenviar:
            continue
        texto = MENSAJE.format(nombre=f", {n}" if n else "")
        if _create_message(s, texto):
            ya.add(s)
            previo.setdefault("enviada_en", {})[s] = dt.datetime.now().isoformat(timespec="seconds")
            enviados += 1
            # Se guarda después de cada envío: si algo falla a la mitad, el
            # servidor ya reconoce las respuestas de quienes sí la recibieron.
            previo["espacios"] = sorted(ya)
            LOGS.mkdir(exist_ok=True)
            ENVIADA.write_text(json.dumps(previo, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"  enviada a {s}")
        else:
            print(f"  ERROR enviando a {s} (ver mensaje de arriba)")
    print(f"\nEnviadas: {enviados}")


if __name__ == "__main__":
    main()

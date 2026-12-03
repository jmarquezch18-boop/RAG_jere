"""Conexión con Google Chat por Cloud Pub/Sub — SIN túnel ni URL pública.

AGREGADO 2026-11-26: el webhook HTTP (server.py) necesita una URL pública
(ngrok/cloudflared). Con túnel rápido esa URL cambia en cada arranque y hay
que volver a pegarla en la consola de Google Cloud. Con Pub/Sub, Google Chat
publica cada evento en un tema de Pub/Sub y este proceso lo LEE desde aquí
(conexión saliente, como un navegador) — no hay nada expuesto a internet y
no hay URL que renovar. Ver docs oficiales: "Build a Google Chat app behind a
firewall with Pub/Sub".

Diferencias frente a server.py:
  - No hay respuesta síncrona al webhook: todo (saludo, "reportar", la
    respuesta real) se publica con la API de Chat (_create_message), con la
    misma cuenta de servicio por impersonation.
  - No hace falta verificar el token del evento: solo Google Chat
    (chat-api-push@system.gserviceaccount.com) tiene permiso de publicar en
    el tema.
  - El evento llega en formato "clásico" de Chat (type/message/space/user),
    no envuelto en "chat" como en Workspace Add-ons. Igual se aceptan las dos
    formas por si acaso.

Toda la lógica de respuesta (historial, nombre, logs, placeholder +
edición) se reutiliza de server.py sin duplicarla.

Variables de entorno:
    OLLAMA_URL                          — igual que el resto del proyecto.
    GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL   — igual que server.py.
    GOOGLE_CHAT_PUBSUB_SUBSCRIPTION     — ruta completa de la suscripción,
        ej. projects/<ID_PROYECTO>/subscriptions/<NOMBRE_SUSCRIPCION>

Uso:
    python -m src.channels.google_chat.pubsub_worker
"""

import json
import os
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from src.channels.google_chat import server as chat  # noqa: E402

SUBSCRIPTION = os.environ.get("GOOGLE_CHAT_PUBSUB_SUBSCRIPTION", "")

SALUDO = "¡Hola! Soy el asistente del Área de Salud. Escríbeme tu pregunta."


def _extraer_evento(evento: dict) -> tuple[str | None, dict | None, str | None]:
    """Devuelve (tipo, message, space_name) aceptando el formato clásico y
    el de Workspace Add-ons."""
    if "chat" in evento:  # formato Workspace Add-ons (el de server.py)
        ce = evento["chat"]
        if "addedToSpacePayload" in ce:
            sp = ce["addedToSpacePayload"].get("space", {})
            return "ADDED_TO_SPACE", None, sp.get("name")
        mp = ce.get("messagePayload")
        if mp:
            return "MESSAGE", mp.get("message", {}), mp.get("space", {}).get("name")
        return None, None, None

    tipo = evento.get("type")
    message = evento.get("message") or {}
    space_name = (evento.get("space") or {}).get("name") or (message.get("space") or {}).get("name")
    return tipo, message, space_name


def _manejar(evento: dict) -> None:
    tipo, message, space_name = _extraer_evento(evento)
    if not space_name:
        return

    if tipo == "ADDED_TO_SPACE" and not message:
        chat._create_message(space_name, SALUDO)
        return
    if tipo != "MESSAGE" or not message:
        return

    # argumentText = texto sin la @mención al bot (en espacios grupales)
    question = (message.get("argumentText") or message.get("text") or "").strip()
    sender = message.get("sender") or evento.get("user") or {}
    student_name = chat._nombre_desde_sender(sender)

    if not question:
        chat._create_message(space_name, "No recibí tu pregunta, ¿puedes escribirla de nuevo?")
        return

    if question.lower() in chat._CODIGOS_REPORTAR:
        if chat._registrar_feedback(space_name, student_name):
            chat._create_message(space_name, "Gracias, quedó registrado para revisión.")
        else:
            chat._create_message(space_name, "Todavía no hay una pregunta/respuesta reciente para reportar.")
        return

    chat._process_and_reply(space_name, question, student_name)


def _callback(msg) -> None:
    # Se confirma (ack) de inmediato: si el pipeline tarda o falla, no
    # queremos que Pub/Sub reenvíe el mismo mensaje y el bot conteste dos veces.
    msg.ack()
    try:
        evento = json.loads(msg.data.decode("utf-8"))
    except Exception as e:
        print(f"[pubsub] Mensaje no es JSON válido, se ignora: {e}")
        return
    print(f"[pubsub] Evento recibido: type={evento.get('type') or list(evento.get('chat', {}).keys())}")
    threading.Thread(target=_manejar, args=(evento,), daemon=True).start()


def main() -> None:
    if not SUBSCRIPTION:
        sys.exit("Falta GOOGLE_CHAT_PUBSUB_SUBSCRIPTION (ver docstring).")
    if not chat.SERVICE_ACCOUNT_EMAIL:
        sys.exit("Falta GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL.")

    from google.cloud import pubsub_v1

    # Precarga del pipeline para que el primer estudiante no espere el cold start.
    chat._get_rag()

    subscriber = pubsub_v1.SubscriberClient()
    flow = pubsub_v1.types.FlowControl(max_messages=4)
    future = subscriber.subscribe(SUBSCRIPTION, callback=_callback, flow_control=flow)
    print(f"[pubsub] Escuchando {SUBSCRIPTION} — Ctrl+C para detener.")
    try:
        future.result()
    except KeyboardInterrupt:
        future.cancel()
        future.result()
    finally:
        subscriber.close()


if __name__ == "__main__":
    main()

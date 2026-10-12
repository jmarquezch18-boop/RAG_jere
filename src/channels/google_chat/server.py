"""Prototipo de conexión del chatbot de Salud con Google Chat (Actividad 3.2).

Arquitectura: Google Chat manda un evento HTTP (POST) cada vez que alguien le
escribe al bot. Como el pipeline RAG tarda varios segundos (8-13s medido con
el Agentic RAG, más si los modelos de Ollama están "fríos" — ver
docs/A_arquitecturas_rag/2.3_comparacion_resultados.md), no alcanza a
responder sincrónicamente dentro de lo que Chat espera. Por eso:

  1. Se responde DE INMEDIATO con un acuse de recibo ("Buscando...").
  2. La pregunta se procesa en segundo plano.
  3. La respuesta real se publica después, en el mismo espacio, llamando a
     la API de Chat con credenciales de cuenta de servicio.

Es el patrón asíncrono que ya preveía PENDIENTES.md (Frente B, 3.2) y el
diseño original. Prototipo en entorno controlado — NO es un despliegue
institucional (ver docs/B_mensajeria/ para la hoja de ruta a producción).

Variables de entorno requeridas (ver README.md de esta carpeta para cómo
conseguirlas):
    OLLAMA_URL                        — igual que el resto del proyecto.
    GOOGLE_CHAT_SERVICE_ACCOUNT_FILE  — ruta al JSON de la cuenta de servicio
                                         del Chat app (para publicar la
                                         respuesta real de forma asíncrona).
    GOOGLE_CHAT_PROJECT_NUMBER        — número del proyecto de Cloud, para
                                         verificar que el evento viene de
                                         Google de verdad. Opcional pero muy
                                         recomendado — sin esto, CUALQUIERA
                                         que encuentre la URL puede mandarle
                                         eventos falsos al bot.

Uso local (con un túnel público apuntando a este puerto, ver README.md):
    uvicorn src.channels.google_chat.server:app --host 0.0.0.0 --port 8080
"""

import os
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import requests
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.rag.agentic import load_agentic_pipeline

APP_NAME = "Chatbot Salud UNAL La Paz (prototipo Google Chat)"
CHAT_API_SCOPE = "https://www.googleapis.com/auth/chat.bot"
CHAT_ISSUER = "chat@system.gserviceaccount.com"
SERVICE_ACCOUNT_FILE = os.environ.get("GOOGLE_CHAT_SERVICE_ACCOUNT_FILE", "")
PROJECT_NUMBER = os.environ.get("GOOGLE_CHAT_PROJECT_NUMBER", "")

app = FastAPI(title=APP_NAME)

# ── Pipeline RAG: se carga UNA sola vez al arrancar, no en cada mensaje ──────
# (cargar el reranker + los modelos de Ollama por mensaje sería carísimo —
# ver los tiempos de "cold start" documentados en steps_given_2.md).
_rag = None
_rag_lock = threading.Lock()


def _get_rag():
    global _rag
    if _rag is None:
        with _rag_lock:
            if _rag is None:
                print("[google_chat] Cargando pipeline Agentic RAG (A1-rápida)...")
                _rag = load_agentic_pipeline()
                print("[google_chat] Pipeline listo.")
    return _rag


# ── Memoria de conversación en proceso (simple, por espacio) ────────────────
# Se pierde si el servidor se reinicia. Suficiente para un prototipo de
# demostración — NO para producción (ahí habría que persistirla, y sobre
# todo decidir con Yency/Bienestar qué se guarda de las conversaciones de
# salud de los estudiantes, ver docs/B_mensajeria/requisitos_y_normativa.md).
_history: dict[str, list[dict]] = {}
_HISTORY_MAX_TURNS = 4


def _verify_request(request: Request, body: dict) -> bool:
    """Verifica que el evento venga de verdad de Google Chat.

    Sin GOOGLE_CHAT_PROJECT_NUMBER configurado, esto no verifica nada —
    sirve para probar rápido en local, pero NUNCA debe quedar así si el
    túnel queda expuesto a internet por más de una sesión de prueba.
    """
    if not PROJECT_NUMBER:
        print("[google_chat] AVISO: GOOGLE_CHAT_PROJECT_NUMBER no configurado, "
              "no se está verificando el origen del request.")
        return True

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return False
    token = auth_header.removeprefix("Bearer ")

    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests as google_requests

        claims = id_token.verify_token(token, google_requests.Request())
        return (
            claims.get("iss") == CHAT_ISSUER
            and claims.get("aud") == PROJECT_NUMBER
        )
    except Exception as e:
        print(f"[google_chat] Verificación de token falló: {e}")
        return False


def _post_message_async(space_name: str, text: str) -> None:
    """Publica un mensaje en el espacio usando la cuenta de servicio del
    Chat app. Se llama desde el hilo de background, después de que el
    pipeline RAG ya generó la respuesta real."""
    if not SERVICE_ACCOUNT_FILE:
        print("[google_chat] ERROR: no hay GOOGLE_CHAT_SERVICE_ACCOUNT_FILE, "
              "no se puede publicar la respuesta real.")
        return

    from google.oauth2 import service_account
    import google.auth.transport.requests as gatr

    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=[CHAT_API_SCOPE]
    )
    creds.refresh(gatr.Request())

    resp = requests.post(
        f"https://chat.googleapis.com/v1/{space_name}/messages",
        headers={
            "Authorization": f"Bearer {creds.token}",
            "Content-Type": "application/json",
        },
        json={"text": text},
        timeout=30,
    )
    if resp.status_code >= 300:
        print(f"[google_chat] Error publicando respuesta: {resp.status_code} {resp.text}")


def _process_and_reply(space_name: str, question: str) -> None:
    """Corre en un hilo aparte: genera la respuesta real y la publica."""
    try:
        rag = _get_rag()
        history = _history.get(space_name, [])
        t0 = time.perf_counter()
        pred = rag(question=question, chat_history=history or None)
        elapsed = time.perf_counter() - t0

        answer = pred.answer or "No pude generar una respuesta — intenta de nuevo."

        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": answer})
        _history[space_name] = history[-(_HISTORY_MAX_TURNS * 2):]

        print(f"[google_chat] Respondido en {elapsed:.1f}s para {space_name}")
        _post_message_async(space_name, answer)
    except Exception as e:
        print(f"[google_chat] ERROR procesando pregunta: {type(e).__name__}: {e}")
        _post_message_async(
            space_name,
            "Tuve un problema generando la respuesta. Intenta de nuevo o "
            "escribe a salud_delapaz@unal.edu.co.",
        )


@app.post("/")
async def chat_webhook(request: Request):
    body = await request.json()

    if not _verify_request(request, body):
        return JSONResponse(status_code=403, content={"error": "No verificado"})

    event_type = body.get("type", "")

    if event_type == "ADDED_TO_SPACE":
        return {"text": f"¡Hola! Soy el asistente del Área de Salud. Escríbeme tu pregunta."}

    if event_type != "MESSAGE":
        return {}

    message = body.get("message", {})
    question = (message.get("text") or "").strip()
    space_name = body.get("space", {}).get("name") or message.get("space", {}).get("name")

    if not question or not space_name:
        return {"text": "No recibí tu pregunta, ¿puedes escribirla de nuevo?"}

    # Responder de inmediato (síncrono) y procesar la respuesta real aparte.
    threading.Thread(
        target=_process_and_reply, args=(space_name, question), daemon=True
    ).start()

    return {"text": "🤔 Buscando la respuesta, un momento..."}


@app.get("/health")
async def health():
    return {"status": "ok", "pipeline_cargado": _rag is not None}

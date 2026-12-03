"""Prototipo de conexión del chatbot de Salud con Google Chat (Actividad 3.2).

Arquitectura: Google Chat manda un evento HTTP (POST) cada vez que alguien le
escribe al bot. Como el pipeline RAG tarda varios segundos (8-13s medido con
el Agentic RAG, más si los modelos de Ollama están "fríos" — ver
docs/A_arquitecturas_rag/2.3_comparacion_resultados.md), no alcanza a
responder sincrónicamente dentro de lo que Chat espera. Por eso:

  1. Se acusa recibo de inmediato (respuesta vacía al webhook — Chat no
     necesita mostrar nada todavía).
  2. En un hilo aparte, se CREA un mensaje placeholder ("Escribiendo...")
     con un ID propio (`client-...`), usando la cuenta de servicio.
  3. La pregunta se procesa en ese mismo hilo.
  4. Ese MISMO mensaje se EDITA (no se crea uno nuevo) para que su texto
     pase a ser la respuesta real — un solo mensaje que se transforma, no
     dos mensajes sueltos. AGREGADO 2026-11-11: antes se creaba un mensaje
     nuevo para la respuesta real, dejando "Escribiendo..." como mensaje
     aparte y permanente — Google Chat no tiene indicador nativo de
     "escribiendo" (los tres puntos animados) para apps, así que esto es
     lo más cercano que permite la API (ver spaces.messages.create con
     messageId personalizado + spaces.messages.patch).

Es el patrón asíncrono que ya preveía PENDIENTES.md (Frente B, 3.2) y el
diseño original. Prototipo en entorno controlado — NO es un despliegue
institucional (ver docs/B_mensajeria/ para la hoja de ruta a producción).

Variables de entorno requeridas (ver README.md de esta carpeta para cómo
conseguirlas):
    OLLAMA_URL                        — igual que el resto del proyecto.
    GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL — email de la cuenta de servicio del
                                         Chat app, para publicar la
                                         respuesta real por *impersonation*
                                         (no hay archivo de clave — ver la
                                         nota junto a SERVICE_ACCOUNT_EMAIL
                                         más abajo sobre por qué).
    GOOGLE_CHAT_WEBHOOK_URL           — URL pública de este webhook (la del
                                         túnel, o el dominio real en
                                         producción), para verificar que el
                                         evento viene de Google de verdad.
                                         Opcional pero muy recomendado — sin
                                         esto, CUALQUIERA que encuentre la
                                         URL puede mandarle eventos falsos
                                         al bot.

Uso local (con un túnel público apuntando a este puerto, ver README.md):
    uvicorn src.channels.google_chat.server:app --host 0.0.0.0 --port 8080
"""

import json
import os
import re
import sys
import threading
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import requests
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.rag.agentic import load_agentic_pipeline

APP_NAME = "Chatbot Salud UNAL La Paz (prototipo Google Chat)"
CHAT_API_SCOPE = "https://www.googleapis.com/auth/chat.bot"
# CAMBIADO 2026-10-12: la organización de Google del usuario tiene la
# política `iam.disableServiceAccountKeyCreation` activa (cada vez más
# común por defecto en cuentas nuevas) — no se puede descargar una clave
# JSON de cuenta de servicio en absoluto, con o sin admin. En vez de eso,
# se usa "impersonation": las credenciales ADC del propio usuario (las
# suyas, via `gcloud auth application-default login`) piden prestado,
# por un rato corto, el permiso de la cuenta de servicio — sin que exista
# nunca un archivo de clave estático. Requiere que el usuario se haya
# dado a sí mismo el rol "Service Account Token Creator" sobre esa cuenta
# de servicio (IAM & Admin → IAM → Grant Access).
SERVICE_ACCOUNT_EMAIL = os.environ.get("GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL", "")
# URL pública del propio webhook (la del túnel, o el dominio real en
# producción) — es el "audience" que trae el systemIdToken. Ver
# _verify_request para el porqué del cambio frente a GOOGLE_CHAT_PROJECT_NUMBER.
WEBHOOK_URL = os.environ.get("GOOGLE_CHAT_WEBHOOK_URL", "")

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


# ── Memoria de conversación en proceso (simple, por espacio, con expiración) ─
# Se pierde si el servidor se reinicia. Suficiente para un prototipo de
# demostración — NO para producción (ahí habría que persistirla, y sobre
# todo decidir con Yency/Bienestar qué se guarda de las conversaciones de
# salud de los estudiantes, ver docs/B_mensajeria/requisitos_y_normativa.md).
#
# AGREGADO 2026-11-11 — expiración por inactividad: antes esto crecía sin
# límite durante toda la vida del proceso (un espacio que escribe una vez
# se queda en el diccionario para siempre). Dos problemas reales probando
# con preguntas adversariales: (1) memoria sin cota en un servidor de larga
# duración con muchos espacios distintos; (2) un mensaje corto y ambiguo
# ("ayuda") después de un rato largo de silencio se contestaba como
# continuación del tema anterior, en vez de tratarse como una conversación
# nueva — confuso para el estudiante. Con `_HISTORY_IDLE_TTL_S`, si pasó
# más tiempo que eso desde el último mensaje de ese espacio, se descarta
# el historial antes de usarlo (y de paso se purgan oportunistamente otros
# espacios vencidos, sin necesitar un hilo de limpieza aparte).
_history: dict[str, list[dict]] = {}
_history_last_seen: dict[str, float] = {}
_HISTORY_MAX_TURNS = 4
_HISTORY_IDLE_TTL_S = 30 * 60  # 30 min sin escribir = conversación nueva


def _historial_vigente(space_name: str) -> list[dict]:
    """Devuelve el historial de `space_name` si no expiró, purgando de
    paso cualquier otro espacio vencido (limpieza perezosa, sin hilo
    aparte)."""
    now = time.time()
    vencidos = [
        s for s, last in _history_last_seen.items()
        if now - last > _HISTORY_IDLE_TTL_S
    ]
    for s in vencidos:
        _history.pop(s, None)
        _history_last_seen.pop(s, None)
    return _history.get(space_name, [])


# ── Reportar una respuesta ambigua/mala (AGREGADO 2026-11-12) ────────────────
# El estudiante (o quien esté probando) escribe uno de los códigos de abajo
# justo después de una respuesta que le pareció rara, y se guarda la última
# pregunta+respuesta de ese espacio en un .md local — para revisar después
# los casos reales en vez de tener que inventar preguntas adversariales a
# mano cada vez. NUNCA se procesa como pregunta real (se corta antes de
# llegar al pipeline, ver chat_webhook).
#
# El .md vive fuera del repo público a propósito (ver .gitignore:
# "logs/chat_feedback.md") — puede contener preguntas reales de salud de
# quien esté probando, y eso nunca debe subir a un repo público (ver
# CLAUDE.md). Si se necesita compartir un caso puntual, se copia a mano
# a donde corresponda, ya revisado.
_CODIGOS_REPORTAR = {"reportar", "/reportar", "#reportar", "feedback", "/feedback"}
_FEEDBACK_LOG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "logs", "chat_feedback.md"
)


def _registrar_feedback(space_name: str, student_name: str | None) -> bool:
    """Guarda la última pregunta+respuesta de `space_name` en el log.
    Devuelve False si no había nada que reportar (recién empezó la
    conversación, o ya expiró el historial)."""
    history = _historial_vigente(space_name)
    if len(history) < 2:
        return False
    pregunta = history[-2]["content"]
    respuesta = history[-1]["content"]

    os.makedirs(os.path.dirname(_FEEDBACK_LOG_PATH), exist_ok=True)
    quien = student_name or space_name
    with open(_FEEDBACK_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(
            f"## {time.strftime('%Y-%m-%d %H:%M')} — {quien}\n"
            f"**Pregunta:** {pregunta}\n\n"
            f"**Respuesta:** {respuesta}\n\n"
            f"---\n\n"
        )
    print(f"[google_chat] Feedback registrado para {space_name} en {_FEEDBACK_LOG_PATH}")
    return True


# ── Encuesta de cierre de la prueba con usuarios (AGREGADO 2026-12-01) ──────
# tools/enviar_encuesta.py manda a cada espacio que le escribió al bot un
# mensaje con 2 preguntas (escala 1 a 5) + comentario opcional, y anota esos
# espacios en logs/encuesta_enviada.json. Si un espacio de esa lista
# responde empezando con dos números ("4 5", "4,5 le falta...", "4 y 5"),
# se guarda como calificación en logs/encuesta_respuestas.jsonl y NO pasa
# por el RAG. Cualquier otro mensaje de ese espacio sigue siendo una
# pregunta normal. Se responde con números en texto y no con botones
# porque los eventos de clic de botón de este modo (complemento de
# Workspace Add-ons) no se han probado con un payload real — ver la nota
# de 2026-10-12 en chat_webhook. Todo esto vive en logs/, fuera del repo
# (puede tener nombres reales).
_LOGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "logs")
_ENCUESTA_ENVIADA_PATH = os.path.join(_LOGS_DIR, "encuesta_enviada.json")
_ENCUESTA_RESPUESTAS_PATH = os.path.join(_LOGS_DIR, "encuesta_respuestas.jsonl")
_RE_ENCUESTA = re.compile(
    r"^\s*([1-5])\s*(?:[,;/\-]|\by\b)?\s*([1-5])(?!\d)[\s,;.:\-]*(.*)$",
    re.DOTALL | re.IGNORECASE,
)


def _espacios_con_encuesta() -> set:
    """Espacios a los que tools/enviar_encuesta.py ya mandó la encuesta.
    Se lee el archivo en cada mensaje (es chico) para no tener que
    reiniciar el servidor después de enviarla."""
    try:
        with open(_ENCUESTA_ENVIADA_PATH, encoding="utf-8") as f:
            return set(json.load(f).get("espacios", []))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def _registrar_encuesta(space_name: str, student_name: str | None, texto: str) -> bool:
    """True si `texto` es la respuesta a la encuesta (y quedó guardada);
    False si no lo es y hay que tratarlo como pregunta normal."""
    if space_name not in _espacios_con_encuesta():
        return False
    m = _RE_ENCUESTA.match(texto)
    if not m:
        return False
    registro = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "space": space_name,
        "estudiante": student_name,
        "utilidad": int(m.group(1)),
        "confianza": int(m.group(2)),
        "comentario": m.group(3).strip(),
        "texto_original": texto,
    }
    os.makedirs(_LOGS_DIR, exist_ok=True)
    with open(_ENCUESTA_RESPUESTAS_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    print(f"[google_chat] Encuesta registrada para {space_name}: {registro['utilidad']}/{registro['confianza']}")
    return True


def _verify_request(request: Request, body: dict) -> bool:
    """Verifica que el evento venga de verdad de Google Chat.

    CORREGIDO 2026-10-12 con un payload real: Google ya NO manda el token
    en el header "Authorization: Bearer ..." (formato "Hangouts Chat"
    clásico que documentaba mi conocimiento) — ahora el Chat app corre
    como complemento de Workspace Add-ons, y el token viene DENTRO del
    body, en `authorizationEventObject.systemIdToken`. Además el
    `audience` del token es la URL del webhook en sí (no el número de
    proyecto), y el `issuer` es el estándar de Google
    ("https://accounts.google.com"), no "chat@system.gserviceaccount.com".
    Visto en un token real: `email` = algo como
    "service-<PROJECT_NUMBER>@gcp-sa-gsuiteaddons.iam.gserviceaccount.com".

    Sin GOOGLE_CHAT_WEBHOOK_URL configurado, esto no verifica nada — sirve
    para probar rápido en local, pero NUNCA debe quedar así si el túnel
    queda expuesto a internet por más de una sesión de prueba.
    """
    if not WEBHOOK_URL:
        print("[google_chat] AVISO: GOOGLE_CHAT_WEBHOOK_URL no configurado, "
              "no se está verificando el origen del request.")
        return True

    token = body.get("authorizationEventObject", {}).get("systemIdToken", "")
    if not token:
        return False

    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests as google_requests

        claims = id_token.verify_oauth2_token(token, google_requests.Request(), audience=WEBHOOK_URL)
        issuer_ok = claims.get("iss") in ("accounts.google.com", "https://accounts.google.com")
        email_ok = claims.get("email", "").endswith("@gcp-sa-gsuiteaddons.iam.gserviceaccount.com")
        return issuer_ok and email_ok
    except Exception as e:
        print(f"[google_chat] Verificación de token falló: {e}")
        return False


def _impersonation_token() -> str | None:
    """Token de la cuenta de servicio del Chat app, pidiéndolo prestado por
    un rato corto a las credenciales ADC del usuario (impersonation) — ver
    la nota junto a SERVICE_ACCOUNT_EMAIL sobre por qué no es un archivo de
    clave. None si falta configurar GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL."""
    if not SERVICE_ACCOUNT_EMAIL:
        print("[google_chat] ERROR: no hay GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL, "
              "no se puede hablar con la API de Chat.")
        return None

    import google.auth
    from google.auth import impersonated_credentials
    import google.auth.exceptions as gaexc
    import google.auth.transport.requests as gatr

    try:
        source_creds, _ = google.auth.default()
        creds = impersonated_credentials.Credentials(
            source_credentials=source_creds,
            target_principal=SERVICE_ACCOUNT_EMAIL,
            target_scopes=[CHAT_API_SCOPE],
            lifetime=300,
        )
        creds.refresh(gatr.Request())
        return creds.token
    except gaexc.RefreshError as e:
        # AGREGADO 2026-11-12 — las credenciales ADC de una cuenta personal
        # (via `gcloud auth application-default login`) vencen cada tanto
        # (no son una clave de servicio permanente). Sin este try/except,
        # esta excepción se escapaba hasta threading.Thread, que la imprime
        # en el log del servidor y mata ese hilo EN SILENCIO — nadie en
        # Chat se enteraba de nada, se veía igual que un servidor colgado.
        # Ahora al menos se loguea claro y el llamador trata esto como
        # "no se pudo publicar" (ver _create_message/_update_message).
        print(
            f"[google_chat] ERROR: credenciales ADC vencidas, hace falta "
            f"volver a correr 'gcloud auth application-default login': {e}"
        )
        return None


def _create_message(space_name: str, text: str, message_id: str | None = None) -> str | None:
    """Crea un mensaje nuevo en el espacio. Si se pasa `message_id` (debe
    empezar con "client-"), ese mensaje se puede editar después con
    `_update_message` usando el "name" que esta función devuelve — ver
    nota en el docstring del módulo sobre el patrón "placeholder + edit".
    Devuelve None si falla (sin credenciales o error de red)."""
    token = _impersonation_token()
    if token is None:
        return None
    resp = requests.post(
        f"https://chat.googleapis.com/v1/{space_name}/messages",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        params={"messageId": message_id} if message_id else {},
        json={"text": text},
        timeout=30,
    )
    if resp.status_code >= 300:
        print(f"[google_chat] Error creando mensaje: {resp.status_code} {resp.text}")
        return None
    return resp.json().get("name")


def _update_message(message_name: str, text: str) -> bool:
    """Edita un mensaje ya creado (por su `name`, ver `_create_message`)
    para que su texto pase a ser `text`. Devuelve False si falla."""
    token = _impersonation_token()
    if token is None:
        return False
    resp = requests.patch(
        f"https://chat.googleapis.com/v1/{message_name}",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        params={"updateMask": "text"},
        json={"text": text},
        timeout=30,
    )
    if resp.status_code >= 300:
        print(f"[google_chat] Error editando mensaje: {resp.status_code} {resp.text}")
        return False
    return True


def _publicar_resultado(space_name: str, placeholder_name: str | None, text: str) -> None:
    """Muestra el texto final: edita el placeholder si se pudo crear antes,
    o crea un mensaje nuevo si no (ej. credenciales fallaron al arrancar)."""
    if placeholder_name and _update_message(placeholder_name, text):
        return
    _create_message(space_name, text)


def _log_step_timings(pred) -> None:
    """Registra en el log las decisiones internas del Agentic RAG para una
    respuesta real (no solo en evaluación offline) — sin esto, diagnosticar
    un caso raro en producción es a ciegas (ver PENDIENTES.md). Se usa
    .get() en todo porque las rutas conversacional/offscope devuelven un
    step_timings más chico, sin estas claves."""
    st = getattr(pred, "step_timings", None) or {}
    print(
        f"[google_chat]   complejidad={getattr(pred, 'complexity', '?')} "
        f"used_hyde={st.get('used_hyde')} "
        f"crag_decision={st.get('crag_decision')} "
        f"crag_max_score={st.get('crag_max_score')} "
        f"n_llm_calls={st.get('n_llm_calls')} "
        f"n_retrievals={st.get('n_retrievals')}"
    )
    numeros_flagged = st.get("numeros_sin_fundamento")
    if numeros_flagged:
        print(
            f"[google_chat]   AVISO fundamentación: {numeros_flagged} no "
            f"aparece en el contexto recuperado — ver nota en "
            f"src/rag/agentic/orchestrator.py (_numeros_sin_fundamento)."
        )


# ── Log completo de todos los intercambios (AGREGADO 2026-11-12) ────────────
# A diferencia de `_registrar_feedback` (solo lo marcado "reportar"), esto
# guarda TODA pregunta+respuesta real, sin que nadie tenga que marcarla —
# pedido para una prueba piloto donde se quiere la mayor cantidad de datos
# posible. Prueba informal, sin la restricción de anonimato del protocolo
# 1.3 (docs/A_arquitecturas_rag/1.3_protocolo_piloto_satisfaccion.md) — ese
# protocolo, si se usa, necesitaría anonimizar esto (código de participante
# en vez de nombre real, sin escenarios de salud reales). Un registro por
# línea (JSON Lines) en vez de Markdown porque esto es para analizar
# después con código, no para leer a simple vista como `chat_feedback.md`.
#
# Mismo lugar fuera del repo público que el otro log (ver .gitignore:
# "logs/chat_full_log.jsonl") — por la misma razón: puede tener preguntas
# reales de salud de quien esté probando.
_FULL_LOG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "logs", "chat_full_log.jsonl"
)


def _registrar_completo(space_name: str, student_name: str | None, question: str, pred, elapsed: float) -> None:
    """Agrega una línea JSON con la pregunta, la respuesta y las
    decisiones internas (mismos datos que `_log_step_timings` imprime en
    consola, pero persistidos)."""
    st = getattr(pred, "step_timings", None) or {}
    registro = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "space": space_name,
        "estudiante": student_name,
        "pregunta": question,
        "respuesta": pred.answer,
        "complejidad": getattr(pred, "complexity", None),
        "elapsed_s": round(elapsed, 1),
        "used_hyde": st.get("used_hyde"),
        "crag_decision": st.get("crag_decision"),
        "crag_max_score": st.get("crag_max_score"),
        "n_llm_calls": st.get("n_llm_calls"),
        "n_retrievals": st.get("n_retrievals"),
        "numeros_sin_fundamento": st.get("numeros_sin_fundamento"),
    }
    os.makedirs(os.path.dirname(_FULL_LOG_PATH), exist_ok=True)
    with open(_FULL_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def _process_and_reply(space_name: str, question: str, student_name: str | None) -> None:
    """Corre en un hilo aparte: crea el placeholder, genera la respuesta
    real, y edita ese mismo mensaje con el resultado (ver docstring del
    módulo). `student_name` viene del remitente real del evento de Chat
    (displayName o, si falta, el correo institucional) — ver
    `_nombre_desde_sender`."""
    t0 = time.perf_counter()
    placeholder_name = None
    try:
        # AGREGADO 2026-11-12 — esta llamada vivía fuera del try: una
        # excepción acá (ej. credenciales ADC vencidas) mataba el hilo
        # ANTES de llegar al except de abajo, en silencio — nadie en
        # Chat veía ni el placeholder ni ningún aviso de error. Ahora
        # _impersonation_token() ya atrapa el caso conocido (ver ahí),
        # pero esto queda de red de seguridad para cualquier otro.
        placeholder_name = _create_message(
            space_name, "Escribiendo...", message_id=f"client-{uuid.uuid4().hex}"
        )
        rag = _get_rag()
        history = _historial_vigente(space_name)
        if not history and student_name:
            # Primera vez que escribe en este espacio (o el historial ya
            # expiró, ver _historial_vigente): no hay forma de que el
            # pipeline sepa el nombre a menos que el estudiante lo diga
            # él mismo (ver _extract_name en rag_pipeline.py) — se
            # "presenta" con el nombre real que ya nos dio Chat, para que
            # las respuestas puedan personalizarse desde el primer mensaje.
            history = [
                {"role": "user", "content": f"Me llamo {student_name}."},
                {"role": "assistant", "content": f"Mucho gusto, {student_name}."},
            ]
        pred = rag(question=question, chat_history=history or None)
        elapsed = time.perf_counter() - t0

        answer = pred.answer or "No pude generar una respuesta — intenta de nuevo."
        # AGREGADO 2026-12-01: el generador escribe en Markdown (**negrita**),
        # pero Google Chat usa *un asterisco* para negrita y mostraba los
        # ** literales. Se convierte solo para Chat (el log guarda el original).
        answer_chat = re.sub(r"\*\*(.+?)\*\*", r"*\1*", answer, flags=re.DOTALL)

        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": answer})
        _history[space_name] = history[-(_HISTORY_MAX_TURNS * 2):]
        _history_last_seen[space_name] = time.time()

        print(f"[google_chat] Respondido en {elapsed:.1f}s para {space_name}")
        _log_step_timings(pred)
        _registrar_completo(space_name, student_name, question, pred, elapsed)
        _publicar_resultado(space_name, placeholder_name, answer_chat)
    except Exception as e:
        print(f"[google_chat] ERROR procesando pregunta: {type(e).__name__}: {e}")
        _publicar_resultado(
            space_name,
            placeholder_name,
            "Tuve un problema generando la respuesta. Intenta de nuevo o "
            "escribe a salud_delapaz@unal.edu.co.",
        )


def _nombre_desde_sender(sender: dict) -> str | None:
    """Primer nombre del remitente real del mensaje (no confundir con el
    nombre que el estudiante *dice* tener en la conversación, eso lo
    maneja `_extract_name` en rag_pipeline.py). Se prefiere `displayName`
    (lo da Google directo desde el perfil de Workspace, confiable); si
    falta, se deriva del correo institucional — "juan.perez@unal.edu.co"
    -> "Juan"."""
    display_name = (sender.get("displayName") or "").strip()
    if display_name:
        primero = display_name.split()[0]
        if primero.isalpha():
            return primero.title()
    email = (sender.get("email") or "").strip()
    if "@" in email:
        local = email.split("@", 1)[0]
        primero = local.split(".")[0].split("_")[0]
        if primero.isalpha():
            return primero.title()
    return None


def _sync_reply(text: str) -> dict:
    """Respuesta síncrona en el formato de complemento de Workspace Add-ons
    (confirmado con un payload real 2026-10-12 — el bare `{"text": ...}`
    de la Hangouts Chat API clásica ya no aplica aquí)."""
    return {"hostAppDataAction": {"chatDataAction": {"createMessageAction": {
        "message": {"text": text}
    }}}}


@app.post("/")
async def chat_webhook(request: Request):
    body = await request.json()

    if not _verify_request(request, body):
        return JSONResponse(status_code=403, content={"error": "No verificado"})

    # CORREGIDO 2026-10-12 con un payload real (ver git log para el diagnóstico
    # completo): el Chat app corre como complemento de Workspace Add-ons, así
    # que el evento viene envuelto en "chat", no con un "type" plano al nivel
    # raíz como documentaba mi conocimiento previo. Formas vistas de verdad:
    #   - mensaje nuevo:    body["chat"]["messagePayload"]["message"]["text"]
    #   - agregado a espacio (sin confirmar con un payload real todavía):
    #     se asume "addedToSpacePayload" seguiendo el mismo patrón de nombres.
    chat_event = body.get("chat", {})

    if "addedToSpacePayload" in chat_event:
        # Aviso agregado 2026-12-01 para la prueba con usuarios: se guardan
        # las conversaciones (logs/chat_full_log.jsonl), así que se avisa
        # desde el primer momento y se pide no poner datos personales.
        return _sync_reply(
            "¡Hola! Soy el asistente del Área de Salud de Bienestar (prototipo de un "
            "trabajo de grado). Las conversaciones se guardan solo para evaluar el "
            "chatbot: no escribas datos personales reales. Cada respuesta tarda 1 a 2 "
            "minutos. Escríbeme tu pregunta."
        )

    message_payload = chat_event.get("messagePayload")
    if not message_payload:
        return {}

    message = message_payload.get("message", {})
    question = (message.get("text") or "").strip()
    space_name = message_payload.get("space", {}).get("name")
    student_name = _nombre_desde_sender(message.get("sender") or {})

    if not question or not space_name:
        return _sync_reply("No recibí tu pregunta, ¿puedes escribirla de nuevo?")

    # Respuesta a la encuesta de cierre (ver _registrar_encuesta) — tampoco
    # es una pregunta real, no pasa por el pipeline.
    if _registrar_encuesta(space_name, student_name, question):
        return _sync_reply("¡Gracias! Quedó registrada tu calificación.")

    # "reportar" (ver _registrar_feedback) corta aquí — nunca llega al
    # pipeline, no es una pregunta real.
    if question.strip().lower() in _CODIGOS_REPORTAR:
        if _registrar_feedback(space_name, student_name):
            return _sync_reply("Gracias, quedó registrado para revisión.")
        return _sync_reply("Todavía no hay una pregunta/respuesta reciente para reportar.")

    # El hilo aparte crea el placeholder "Escribiendo..." y lo edita con la
    # respuesta real (ver _process_and_reply) — el webhook solo acusa
    # recibo vacío, ya no hace falta demorar una respuesta síncrona.
    threading.Thread(
        target=_process_and_reply,
        args=(space_name, question, student_name),
        daemon=True,
    ).start()

    return {}


@app.get("/health")
async def health():
    return {"status": "ok", "pipeline_cargado": _rag is not None}

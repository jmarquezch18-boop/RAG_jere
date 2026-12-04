# Anexo A — Despliegue en Google Chat

Cómo poner el chatbot a funcionar en Google Chat para cuentas `@unal.edu.co`.
Es la configuración que se usó en la prueba con usuarios (nov.–dic. 2026).

> Los nombres de los botones de la consola de Google Cloud cambian con el
> tiempo. Si alguno no coincide, busca la opción equivalente.

---

## A.1 Requisitos previos

- El chatbot ya instalado y funcionando en local (README, secciones 3 a 5).
- Una **cuenta del dominio `@unal.edu.co`**. Con Gmail personal no funciona:
  Google no deja compartir apps de Chat fuera de un dominio de Workspace, y
  bloquea que una cuenta externa use la cuenta de servicio del proyecto.
- [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) (`gcloud`).
- [ngrok](https://ngrok.com) con una cuenta gratuita y su **dominio fijo**
  gratuito (modo webhook). No hace falta en el modo Pub/Sub.

## A.2 Cómo funciona

```
Estudiante ──► Google Chat ──► túnel ngrok ──► server.py (FastAPI, PC GPU) ──► Agentic RAG
                    ▲                                   │
                    └──── API de Chat (cuenta de servicio, por impersonation) ◄┘
```

1. Google Chat envía cada mensaje como un `POST` al webhook.
2. El servidor responde de inmediato y publica un mensaje "Escribiendo...".
3. Procesa la pregunta en otro hilo y **edita ese mismo mensaje** con la respuesta.
   Así se evita el límite de tiempo de respuesta de Chat.

## A.3 Configuración en Google Cloud (una sola vez)

1. **Proyecto:** en [console.cloud.google.com](https://console.cloud.google.com/),
   crea un proyecto con la cuenta institucional. El del prototipo es
   `chatbot-salud-prototipo-unal`.
2. **API:** habilita la **Google Chat API**. Para el modo Pub/Sub, habilita
   también **Cloud Pub/Sub API**.
3. **Cuenta de servicio:** en *IAM y administración → Cuentas de servicio*, crea
   una cuenta (por ejemplo `chatbot-salud-bot`).
   - **No descargues clave JSON.** La organización UNAL lo bloquea
     (`iam.disableServiceAccountKeyCreation`).
   - Dale a **tu propia cuenta** el rol **Creador de tokens de cuenta de
     servicio** (*Service Account Token Creator*) sobre esa cuenta de servicio.
   - Usa esta cuenta, **no** la cuenta administrada por Google que aparece por
     defecto. Con esa, las respuestas fallan con error 403.
4. **Páginas públicas obligatorias:** Google exige que la ficha de la app tenga
   *Condiciones del servicio*, *Política de privacidad* y *Soporte*. En el
   prototipo se publicaron en Google Sites. Si cambia cómo se tratan los datos,
   hay que actualizarlas.
5. **Configuración de la app de Chat** (Google Chat API → *Configuración*):
   - Nombre, avatar y descripción.
   - Funciones: recibir mensajes 1:1 y unirse a espacios.
   - Conexión: **URL del extremo HTTP** = `https://<dominio-fijo>.ngrok-free.app`
     (modo webhook) o **Cloud Pub/Sub** con el tema (modo Pub/Sub, A.6).
   - Visibilidad: personas o grupos del dominio `unal.edu.co` que pueden usarla.
6. Guarda los cambios. La app queda disponible en Google Chat → *Buscar apps*.

## A.4 Arranque diario (modo webhook)

Orden: **credenciales → Ollama → túnel → servidor**.

```powershell
# 1. Credenciales de usuario (vencen; repetir cada día de uso)
gcloud auth application-default login

# 2. Ollama corriendo (si no está como servicio)
ollama serve

# 3. Túnel con dominio fijo (ngrok v3; en versiones antiguas: --domain=)
ngrok http --url=<dominio-fijo>.ngrok-free.app 8080

# 4. Servidor, en otra terminal, desde la raíz del repo
.venv\Scripts\activate
$env:OLLAMA_URL = "http://localhost:11434"
$env:GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL = "<cuenta>@<proyecto>.iam.gserviceaccount.com"
$env:GOOGLE_CHAT_WEBHOOK_URL = "https://<dominio-fijo>.ngrok-free.app"   # sin barra final
$env:PYTHONUNBUFFERED = "1"
python -m uvicorn src.channels.google_chat.server:app --host 0.0.0.0 --port 8080
```

Para comprobarlo:

- `http://localhost:8080/health` debe responder.
- Escríbele al bot en Google Chat. El primer mensaje tarda más porque se cargan
  los modelos.

`GOOGLE_CHAT_WEBHOOK_URL` sirve para verificar que los eventos vienen de Google.
Sin esa variable, cualquiera que conozca la URL podría enviarle mensajes al bot.

> **Script de arranque:** los cuatro pasos se juntan en `lanzar_google_chat.bat`,
> que no se versiona porque contiene datos de la cuenta. Para crearlo, copia
> `tools/plantilla_lanzar_google_chat.bat` con ese nombre y llena los tres datos
> (ver la [guía de puesta en marcha](GUIA_PUESTA_EN_MARCHA.md), paso 8).
>
> **ngrok:** tampoco está en el repositorio. Hay que instalarlo, registrar el
> token de la cuenta con `ngrok config add-authtoken <token>` (es secreto) y
> reclamar el dominio fijo gratuito en el panel de ngrok.

El PC tiene que estar **encendido** mientras el bot esté disponible.

## A.5 Qué hace el bot

| Situación | Comportamiento |
|---|---|
| Alguien agrega el bot | Saluda con el nombre del perfil y avisa que es un prototipo, que las conversaciones se guardan y que no se deben escribir datos personales reales |
| Saludos, "gracias", emojis | Respuesta fija inmediata, sin pasar por el modelo |
| Pregunta sin información en la base | Texto fijo de derivación al Área de Salud |
| Síntomas o lesiones | Texto fijo sin indicación médica; remite a Área Protegida o a la EPS |
| Señales emocionales, de violencia o de urgencia | Siempre pasan por el modelo |
| `reportar` / `feedback` | Guarda la última pregunta y respuesta en `logs/chat_feedback.md` |
| Negrita con `**` | Se convierte al formato de Chat (`*`) |

Memoria: 4 turnos por espacio, en la memoria del proceso. Se borra tras 30 min
sin escribir o al reiniciar el servidor.

## A.6 Modo alternativo sin túnel: Pub/Sub

El servidor **lee** los eventos de un tema de Pub/Sub. Como la conexión es
saliente, no hay URL pública que exponer ni renovar. Es la opción más cercana a
producción (ver `pubsub_worker.py`).

1. En Pub/Sub, crea un **tema** (por ejemplo `chat-eventos`) y una
   **suscripción de extracción** (*pull*).
2. En el tema, da el rol **Publicador de Pub/Sub** a
   `chat-api-push@system.gserviceaccount.com`.
3. Da a tu cuenta el rol **Suscriptor de Pub/Sub** sobre la suscripción.
4. En la configuración de la app de Chat, elige la conexión **Cloud Pub/Sub** con
   ese tema.
5. Arranca el worker:

```powershell
gcloud auth application-default login
$env:OLLAMA_URL = "http://localhost:11434"
$env:GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL = "<cuenta>@<proyecto>.iam.gserviceaccount.com"
$env:GOOGLE_CHAT_PUBSUB_SUBSCRIPTION = "projects/<id>/subscriptions/<nombre>"
python -m src.channels.google_chat.pubsub_worker
```

La lógica de respuesta es la misma de `server.py`.

## A.7 Encuesta de cierre y resultados

Con el servidor corriendo, para que reciba las respuestas:

```powershell
python tools/enviar_encuesta.py                          # muestra a quién se enviaría
python tools/enviar_encuesta.py --desde 2026-12-01 --enviar
python tools/exportar_encuesta_excel.py                  # → logs/resultados_prueba_usuarios.xlsx
```

- La encuesta tiene dos preguntas de 1 a 5 (utilidad y confianza) y un
  comentario opcional.
- Quien ya la recibió no la vuelve a recibir, salvo con `--reenviar`.
- El Excel tiene nombres reales: se queda en `logs/` y no se sube al repositorio.

**Limitación conocida:** si alguien responde con un solo número ("5"), el bot no
lo reconoce como calificación y lo procesa como pregunta.

## A.8 Archivos que genera el servidor

Todos están en `logs/` y fuera de git:

| Archivo | Contenido |
|---|---|
| `chat_full_log.jsonl` | Cada intercambio: pregunta, respuesta, tiempos y decisiones internas |
| `chat_feedback.md` | Solo lo marcado con `reportar` |
| `encuesta_enviada.json` | Espacios que ya recibieron la encuesta |
| `encuesta_respuestas.jsonl` | Calificaciones recibidas |
| `resultados_prueba_usuarios.xlsx` | Exportación para análisis |

## A.9 Hoja de ruta a producción

| Paso | Qué falta | Responsable |
|---|---|---|
| 1 | Aval institucional del canal y de quién es titular de la app (cuenta institucional, no personal) | Dirección de Bienestar y Jurídica |
| 2 | Aviso de privacidad, consentimiento, política de retención de logs y revisión del Registro Nacional de Bases de Datos | Jurídica y Bienestar |
| 3 | Servidor institucional siempre encendido, con dominio propio o con el modo Pub/Sub | TI de la sede |
| 4 | Credenciales que no venzan (por ejemplo, una excepción a la política de claves para esta cuenta de servicio) | Administración de Google Workspace UNAL |
| 5 | Incorporar los ajustes de la prueba con usuarios y volver a evaluar con RAGAS | Quien continúe el proyecto |

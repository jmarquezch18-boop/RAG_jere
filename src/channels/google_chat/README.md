# src/channels/google_chat/ — Prototipo de conexión con Google Chat

**Frente B, Actividad 3.2.** Prototipo de conexión en entorno controlado — NO
es un despliegue institucional. Conecta el **Agentic RAG (A1-rápida)** por
defecto (ver `server.py`, usa `src.rag.agentic.load_agentic_pipeline`).

> Nota de alcance: el plan firmado del TDG nombra WhatsApp Business API como
> canal prioritario y Telegram como alternativa documentada. Este prototipo
> usa Google Chat en su lugar — decisión del estudiante, dentro del margen
> que el propio plan deja ("la viabilidad de otros canales será evaluada
> durante la ejecución del proyecto"). Vale la pena mencionarlo al director,
> no es necesario pedir aprobación del Comité para un prototipo (solo para
> cambios de título/objetivos/alcance).

## Qué hace falta (una sola vez)

Las instrucciones exactas de la consola de Google Cloud pueden variar un
poco con el tiempo — esto es la idea general, basada en cómo funciona la
Chat API; si algún nombre de botón no coincide exactamente, buscar la
opción equivalente.

1. **Crear un proyecto de Google Cloud** (gratis): [console.cloud.google.com](https://console.cloud.google.com/) → crear proyecto nuevo.
2. **Habilitar la Google Chat API** en ese proyecto (buscar "Google Chat API" en la biblioteca de APIs → Habilitar).
3. **Configurar la app de Chat**: dentro de la Google Chat API → pestaña "Configuration" (o "Configuración"):
   - Nombre de la app: ej. "Chatbot Salud UNAL (prototipo)".
   - Tipo de conexión: **HTTP endpoint URL** → acá va la URL pública que apunte a este servidor (ver paso 5, el túnel).
   - Guardar.
4. **Crear una cuenta de servicio** para que el bot pueda publicar mensajes: IAM y administración → Cuentas de servicio → Crear. **No se descarga ninguna clave JSON** — muchas organizaciones de Google (cada vez más por defecto) bloquean esa opción con la política `iam.disableServiceAccountKeyCreation`. En vez de eso, el servidor usa *impersonation*: tus propias credenciales (`gcloud auth application-default login`) piden prestado, por un rato corto, el permiso de esa cuenta de servicio.
   - Dale a tu propia cuenta el rol **"Service Account Token Creator"** sobre esa cuenta de servicio (IAM y administración → IAM → Conceder acceso, principal = tu cuenta, recurso = la cuenta de servicio).
   - El **email** de esa cuenta de servicio (algo como `nombre@proyecto.iam.gserviceaccount.com`) es el valor de `GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL`.
5. **Levantar primero el túnel, después el servidor** (para pruebas; en producción iría en un servidor con IP/dominio propio — el orden importa porque la verificación de origen usa la URL del túnel como "audience"):
   ```powershell
   ngrok http 8080
   ```
   Copiar la URL pública que da el túnel (ej. `https://abcd1234.ngrok.io`) — se usa en dos lugares: como "HTTP endpoint URL" en el paso 3, y como `GOOGLE_CHAT_WEBHOOK_URL` abajo.
   ```powershell
   $env:OLLAMA_URL = "http://localhost:11434"
   $env:GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL = "nombre@proyecto.iam.gserviceaccount.com"
   $env:GOOGLE_CHAT_WEBHOOK_URL = "https://abcd1234.ngrok.io"   # la URL del túnel, sin barra final
   $env:PYTHONUNBUFFERED = "1"   # sin esto, los logs de una corrida larga pueden
                                  # tardar mucho en aparecer en el archivo/consola
                                  # y parecer que el servidor se colgó sin estarlo.
   .venv\Scripts\python.exe -m uvicorn src.channels.google_chat.server:app --host 0.0.0.0 --port 8080
   ```
6. **Agregar el bot a un espacio de Chat** (una conversación directa o un room) y escribirle.

## Cómo funciona (para quien lea el código)

- `server.py` expone un endpoint `POST /` donde Google Chat manda los
  eventos (mensaje nuevo, bot agregado a un espacio, etc.).
- El pipeline tarda varios segundos en responder (ver
  `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md`), más que lo que
  Chat espera para una respuesta síncrona. Por eso el servidor responde de
  inmediato con un acuse de recibo, procesa la pregunta en un hilo aparte, y
  publica la respuesta real después usando la cuenta de servicio.
- Hay una verificación opcional (pero recomendada) de que los eventos vengan
  de verdad de Google, usando `GOOGLE_CHAT_WEBHOOK_URL` (la URL pública del
  propio webhook, como "audience" del token que manda Google). Sin esa
  variable configurada, el servidor responde a cualquiera que le mande un
  POST con la forma correcta — sirve para probar rápido, pero no dejar así
  si el túnel queda expuesto por más de una sesión de prueba.
- La memoria de conversación es en memoria del proceso (un diccionario por
  espacio, máximo 4 turnos), con **expiración por inactividad** (30 min sin
  escribir ese espacio = se trata como conversación nueva) — acota cuánta
  memoria usa el servidor con muchos espacios distintos y evita que un
  mensaje corto y ambiguo ("ayuda") después de un rato largo se conteste
  como continuación de un tema viejo. Se pierde todo si el servidor se
  reinicia. Suficiente para un prototipo; una versión de producción
  necesitaría decidir qué se guarda de verdad de las conversaciones de
  salud de los estudiantes (ver `docs/B_mensajeria/requisitos_y_normativa.md`).
- **Reportar una respuesta rara (AGREGADO 2026-11-12):** escribiendo
  `reportar` (o `feedback`) justo después de una respuesta que pareció
  mala/ambigua, se guarda esa pregunta+respuesta en `logs/chat_feedback.md`
  (fuera del repo público — ver `.gitignore` — puede tener preguntas reales
  de salud). Pensado para revisar después los casos reales de prueba sin
  tener que inventar preguntas adversariales a mano cada vez. No pasa por
  el pipeline RAG — se corta en `chat_webhook` antes de llegar ahí.

## Pendiente

- Probar end-to-end con un espacio de Chat real (necesita que el usuario
  complete los pasos 1-4, que requieren su propia cuenta de Google).
- Decidir si este prototipo se queda en Google Chat o se complementa con
  WhatsApp/Telegram como describe el plan original — ver nota de alcance
  arriba.
- `docs/B_mensajeria/hoja_de_ruta.md` (Actividad 3.3): documentar los pasos
  y condiciones institucionales para llevar esto a producción de verdad.

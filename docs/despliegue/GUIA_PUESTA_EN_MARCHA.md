# Guía de puesta en marcha del chatbot (paso a paso)

Esta guía es para alguien que nunca ha montado el chatbot. Se sigue en orden y
cada paso dice cómo comprobar que quedó bien. Está pensada para un PC con
**Windows** y tarjeta gráfica **NVIDIA**, como el del laboratorio.

Hay dos partes:

- **Parte 1, instalación:** se hace una sola vez y toma unas 2 a 3 horas, casi
  todo esperando descargas.
- **Parte 2, uso diario:** encender y apagar el chatbot con doble clic.

> Si algo falla, busca el mensaje de error en el
> [Anexo B](ANEXO_B_solucion_problemas.md).

---

## Antes de empezar: qué necesitas

| Necesitas | Para qué |
|---|---|
| PC con Windows, tarjeta NVIDIA de 8 GB o más y ~40 GB libres | Ejecutar los modelos de inteligencia artificial |
| Una cuenta **@unal.edu.co** | Google solo permite compartir el bot dentro de la universidad |
| Acceso al repositorio `RAG_jere` en GitHub | Descargar el código |
| Internet | Descargas y conexión con Google Chat |

Cuatro programas hacen todo el trabajo:

- **Ollama:** ejecuta los modelos de IA en el PC.
- **Python:** ejecuta el código del chatbot.
- **ngrok:** abre un "túnel" para que Google Chat pueda llegar al PC.
- **gcloud:** permite que el bot publique las respuestas en Google Chat.

---

## Parte 1 — Instalación (una sola vez)

### Paso 1. Instalar los programas

Instala cada uno con las opciones por defecto:

1. **Git:** https://git-scm.com/download/win
2. **Python 3.10:** https://www.python.org/downloads/release/python-31011/
   (instalador *Windows installer 64-bit*). Marca la casilla **"Add Python to PATH"**.
   ⚠️ Tiene que ser 3.10: las versiones más nuevas no funcionan con este proyecto.
3. **Ollama:** https://ollama.com/download
4. **Google Cloud CLI (gcloud):** https://cloud.google.com/sdk/docs/install
5. **ngrok:** https://ngrok.com/download. Descomprime `ngrok.exe` en una carpeta,
   por ejemplo `C:\ngrok`, y agrégala al PATH: tecla Windows → escribe *variables de entorno* → *Variables de entorno* → *Path* → *Editar* → *Nuevo* → `C:\ngrok`.

**Comprobación:** abre una terminal nueva (tecla Windows → escribe `cmd` → Enter)
y ejecuta estos comandos. Cada uno debe mostrar una versión, no un error:

```
git --version
py -3.10 --version
ollama --version
gcloud --version
ngrok version
```

### Paso 2. Descargar el código

```
cd /d D:\
git clone https://github.com/jmarquezch18-boop/RAG_jere.git
cd RAG_jere
```

Puedes usar otra carpeta en lugar de `D:\`. Anota dónde quedó: la necesitas en el paso 8.

### Paso 3. Preparar Python

Desde la carpeta `RAG_jere`:

```
py -3.10 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-lock.txt
python tools/fix_ragas_vertexai_shim.py
```

Tarda entre 15 y 30 minutos. **Comprobación:** al principio de la línea de la
terminal aparece `(.venv)`, y `python -m pytest tests/` termina con *passed*.

### Paso 4. Descargar los modelos de IA

```
ollama pull qwen3.5:4b
ollama pull llama3.2:latest
ollama pull mxbai-embed-large:latest
```

**Comprobación:** `ollama list` muestra los tres modelos.

### Paso 5. Probar el chatbot en el PC, sin Google Chat

```
set OLLAMA_URL=http://localhost:11434
python -c "from src.rag.agentic import load_agentic_pipeline as L; print(L()(question='Como activo la poliza de accidentes').answer)"
```

La primera vez tarda unos minutos porque descarga el *reranker*. **Comprobación:**
aparece una respuesta sobre la póliza. Si funciona, el chatbot está bien instalado.

### Paso 6. Configurar ngrok (el túnel)

1. Crea una cuenta gratuita en https://dashboard.ngrok.com/signup.
2. En el panel, copia tu **Authtoken** y ejecuta:
   ```
   ngrok config add-authtoken TU_TOKEN
   ```
3. En el panel, ve a **Domains** y reclama tu **dominio fijo gratuito** (algo
   como `palabra-palabra.ngrok-free.app`). Anótalo.

> El token es una contraseña: no lo compartas ni lo subas a GitHub.

### Paso 7. Configurar Google Chat

Este es el paso más largo. Sigue el
**[Anexo A, sección A.3](ANEXO_A_google_chat.md#a3-configuración-en-google-cloud-una-sola-vez)**
con la cuenta @unal.edu.co. Al terminar debes tener:

- [ ] Un proyecto de Google Cloud con la **Google Chat API** habilitada.
- [ ] Una **cuenta de servicio**. Anota su correo (`...@....iam.gserviceaccount.com`).
- [ ] Tu cuenta con el rol **Creador de tokens de cuenta de servicio** sobre esa cuenta de servicio.
- [ ] Las tres páginas públicas: condiciones, privacidad y soporte.
- [ ] La app de Chat configurada con la URL `https://TU-DOMINIO.ngrok-free.app`.

Luego inicia sesión en gcloud con la cuenta @unal.edu.co:

```
gcloud auth application-default login
```

Se abre el navegador. Acepta los permisos.

### Paso 8. Crear el archivo de arranque (.bat)

1. Copia `tools\plantilla_lanzar_google_chat.bat` en la carpeta `RAG_jere` y
   cámbiale el nombre a **`lanzar_google_chat.bat`**.
2. Ábrelo con el Bloc de notas (clic derecho → *Editar*) y llena los tres datos:
   - `REPO`: la carpeta del paso 2.
   - `GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL`: el correo de la cuenta de servicio del paso 7.
   - `NGROK_DOMINIO`: el dominio del paso 6, sin `https://`.
3. Guarda.

Este archivo **no se sube a GitHub** porque tiene datos de la cuenta. Ya está
excluido en `.gitignore`.

---

## Parte 2 — Uso diario

### Encender

1. Doble clic en **`lanzar_google_chat.bat`**.
2. Si pide iniciar sesión en Google, hazlo con la cuenta @unal.edu.co. Pasa más
   o menos una vez al día, porque las credenciales vencen.
3. Se abren ventanas de Ollama y ngrok, y una tercera con el servidor. Espera a
   que aparezca `Uvicorn running on http://0.0.0.0:8080`.
4. **No cierres ninguna ventana** mientras el bot deba estar disponible.

### Comprobar que funciona

- En el navegador, abre `http://localhost:8080/health`: debe mostrar una respuesta.
- En Google Chat, busca la app y escríbele "hola". La primera pregunta de verdad
  puede tardar 1 o 2 minutos mientras se cargan los modelos; las siguientes son
  más rápidas.

### Apagar

Cierra las ventanas del servidor y de ngrok (o pulsa `Ctrl + C` en cada una).
Si el PC se apaga o suspende, el bot deja de responder.

### Revisar las conversaciones

Las conversaciones quedan en la carpeta `logs\` (`chat_full_log.jsonl`). Tienen
datos de estudiantes: no las compartas ni las subas a GitHub.

---

## Problemas más comunes

| Pasa esto | Haz esto |
|---|---|
| El bot no responde nada | Revisa que las 3 ventanas sigan abiertas y que el PC no esté suspendido |
| Funcionaba ayer y hoy no | Las credenciales vencieron: cierra todo y vuelve a abrir el `.bat` (pedirá iniciar sesión) |
| Todos los mensajes fallan con error 403 | Sincroniza la hora de Windows (Configuración → Hora → *Sincronizar ahora*) |
| ngrok dice que el dominio no es tuyo | Revisa `NGROK_DOMINIO` en el `.bat` y el token del paso 6 |
| "Falta la variable de entorno OLLAMA_URL" | Estás ejecutando sin el `.bat`: usa el `.bat` o haz `set OLLAMA_URL=http://localhost:11434` |
| Todo va muy lento | Comprueba que Python use la tarjeta gráfica (Anexo B, fila de `torch`) |

Más casos en el [Anexo B](ANEXO_B_solucion_problemas.md).

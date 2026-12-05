# Anexo B — Solución de problemas

Errores que aparecieron durante el proyecto y cómo se resolvieron.

## Instalación y entorno

| Síntoma | Causa | Solución |
|---|---|---|
| `RuntimeError: Falta la variable de entorno OLLAMA_URL` | No se exportó la URL (no tiene valor por defecto a propósito) | `$env:OLLAMA_URL = "http://localhost:11434"` |
| `ModuleNotFoundError: langchain_community.chat_models.vertexai` al importar `ragas` | `ragas` importa un módulo que ya no existe en `langchain-community` | `python tools/fix_ragas_vertexai_shim.py` (repetir después de cada `pip install`) |
| `pip` no encuentra wheels de `ragas` o de sus dependencias | Python 3.12 o más reciente en Windows | Usar Python 3.10 |
| `torch` corre en CPU y todo va muy lento | Se instaló el `torch` sin CUDA | Reinstalar `torch` con la versión CUDA del sitio de PyTorch y comprobar con `python -c "import torch; print(torch.cuda.is_available())"` |
| Disco C: lleno | Caché de Hugging Face y modelos de Ollama | Mover con `HF_HOME` y `OLLAMA_MODELS` a otro disco |
| Ollama responde `{"models":[]}` aunque los modelos están en disco | Pasa después de reinstalar o actualizar Ollama | Reiniciar el proceso (`ollama serve`); no hace falta descargar de nuevo |
| La primera respuesta tarda minutos | Carga inicial de los modelos en la GPU | Es normal; las siguientes tardan segundos. En producción conviene un servidor que mantenga los modelos cargados |

## Base de conocimiento

| Síntoma | Causa | Solución |
|---|---|---|
| `data/vector_store/chroma_db/` crece después de cada ingesta | ChromaDB no borra las carpetas de colecciones anteriores | La carpeta viva es la del segmento que aparece en la tabla `segments` de `chroma.sqlite3`; las demás carpetas con nombre UUID se pueden borrar |
| El chatbot no encuentra la colección | Cambió `EMBED_MODEL` y la colección tiene otro nombre | Volver a ingestar: `python src/core/ingest.py` |
| Un cambio en la fuente no se ve en las respuestas | No se volvió a ingestar o el servidor sigue con el pipeline anterior | Ingestar y reiniciar el servidor |

## Google Chat

| Síntoma | Causa | Solución |
|---|---|---|
| No se puede compartir la app con otros usuarios | Se creó con una cuenta personal (Gmail) | Rehacer el proyecto con la cuenta `@unal.edu.co` |
| La app no aparece para otros usuarios | Faltan las páginas de condiciones del servicio, privacidad y soporte, o la visibilidad no está configurada | Publicar las tres páginas y configurar la visibilidad para el dominio |
| No se puede crear la clave JSON de la cuenta de servicio | Política `iam.disableServiceAccountKeyCreation` | No hace falta: el servidor usa *impersonation* con `gcloud auth application-default login` |
| El bot dejó de responder de un día para otro | Vencieron las credenciales de usuario (ADC) | `gcloud auth application-default login` y reiniciar el servidor |
| Error 403 al publicar respuestas | Se usó la cuenta de servicio administrada por Google o falta el rol de creador de tokens | Usar la cuenta del proyecto y darle a tu usuario *Service Account Token Creator* sobre ella |
| Todos los mensajes se rechazan con 403 | Reloj del PC desfasado (había unas 4 horas de diferencia); los tokens de Google parecen vencidos | Sincronizar la hora de Windows |
| La URL del túnel cambia en cada arranque | Túnel rápido sin dominio fijo | Usar el dominio fijo gratuito de ngrok o el modo Pub/Sub |
| Los eventos se rechazan después de cambiar el túnel | `GOOGLE_CHAT_WEBHOOK_URL` no coincide con la URL configurada en la app | Usar la misma URL en los dos lugares, sin barra final |
| El bot no responde | PC apagado, Ollama detenido o túnel caído | Revisar los tres; `http://localhost:8080/health` indica si el servidor está vivo |
| Los logs no aparecen en la consola | Salida de Python con búfer | `$env:PYTHONUNBUFFERED = "1"` |
| Una urgencia recibe "no tengo información" | El chequeo de teléfonos bloquea un número oficial que no venía en los fragmentos recuperados | Limitación conocida (informe final, sección 5); pendiente para quien continúe el proyecto |

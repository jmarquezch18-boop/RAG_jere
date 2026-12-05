@echo off
REM ==========================================================================
REM  Plantilla para arrancar el chatbot en Google Chat (modo webhook + ngrok)
REM
REM  1. Copia este archivo en la raiz del repositorio con el nombre
REM     lanzar_google_chat.bat (ese nombre esta en .gitignore: NO se sube).
REM  2. Llena los tres datos de abajo.
REM  3. Dale doble clic cada vez que quieras encender el chatbot.
REM
REM  Necesita ollama, gcloud y ngrok instalados y en el PATH.
REM  Guia completa: docs/despliegue/GUIA_PUESTA_EN_MARCHA.md
REM ==========================================================================
chcp 65001 >nul

REM ---- DATOS A LLENAR -------------------------------------------------------
set "REPO=D:\TDG-juan\RAG\RAG_jere"
set "GOOGLE_CHAT_SERVICE_ACCOUNT_EMAIL=CUENTA@PROYECTO.iam.gserviceaccount.com"
set "NGROK_DOMINIO=TU-DOMINIO.ngrok-free.app"
REM ---------------------------------------------------------------------------

set "OLLAMA_URL=http://localhost:11434"
set "GOOGLE_CHAT_WEBHOOK_URL=https://%NGROK_DOMINIO%"
set "PYTHONUNBUFFERED=1"
cd /d "%REPO%" || (echo No existe la carpeta %REPO% & pause & exit /b 1)

echo [1/4] Ollama...
tasklist | find /i "ollama.exe" >nul || start "Ollama" ollama serve

echo [2/4] Credenciales de Google...
call gcloud auth application-default print-access-token >nul 2>&1 || call gcloud auth application-default login

echo [3/4] Tunel ngrok...
start "ngrok" ngrok http --url=%NGROK_DOMINIO% 8080

echo [4/4] Servidor del chatbot (no cierres esta ventana)...
call .venv\Scripts\activate.bat
python -m uvicorn src.channels.google_chat.server:app --host 0.0.0.0 --port 8080
pause

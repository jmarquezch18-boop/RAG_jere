"""
app.py — Frontend Streamlit del chatbot del Área de Salud UNAL La Paz.

Características:
  - Chat conversacional con historial persistente en sesión.
  - Carga el pipeline RAG una sola vez (@st.cache_resource).
  - Botón para reiniciar la conversación.

Uso:
    streamlit run src/interfaces/app.py   (desde la carpeta Main)
    streamlit run app.py                  (si app.py está en Main directamente)
"""

import os
import sys

# ── Resolver path al raíz del proyecto (Main/) ────────────────────────────────
# Funciona sin importar desde dónde se ejecute streamlit.
_THIS_FILE = os.path.abspath(__file__)
_THIS_DIR  = os.path.dirname(_THIS_FILE)          # src/interfaces/ o Main/
_ROOT      = os.path.abspath(os.path.join(_THIS_DIR, "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
# También agrega el directorio del archivo por si app.py está en Main/
# Asegurar que podemos importar src desde el raíz del proyecto
_MAIN_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _MAIN_DIR not in sys.path:
    sys.path.insert(0, _MAIN_DIR)

import streamlit as st

try:
    from src.rag.baseline import rag_pipeline
    from src.rag.baseline.rag_pipeline import load_pipeline
except ModuleNotFoundError:
    # Fallback: app.py está en Main/ junto a rag_pipeline.py
    import rag_pipeline
    from rag_pipeline import load_pipeline

# ── Configuración (fuente única: src/config.py) ─────────────────────────────
from src import config as _cfg
OLLAMA_URL  = _cfg.OLLAMA_URL
LLM_MODEL   = _cfg.LLM_MODEL
EMBED_MODEL = _cfg.EMBED_MODEL

rag_pipeline.OLLAMA_URL = OLLAMA_URL

# ── Configuración de página ───────────────────────────────────────────────────
st.set_page_config(
    page_title="Asistente de Salud · UNAL La Paz",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── CSS mínimo ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
        .block-container { padding-top: 2rem; max-width: 780px; }
        .stChatMessage { border-radius: 12px; }
        section[data-testid="stSidebar"] { display: none; }
        .emergency-banner {
            background: rgba(255, 112, 67, 0.15);
            border-left: 4px solid #ff7043;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
            color: var(--text-color);
        }
        .emergency-banner strong {
            color: var(--text-color);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Encabezado ────────────────────────────────────────────────────────────────
st.title("Chatbot")
st.caption("Universidad Nacional de Colombia · Sede de La Paz")
st.markdown(
    '<div class="emergency-banner">'
    '<strong>Emergencias en campus:</strong> 320 524 11 08 (Área Protegida, 24/7)  ·  '
    '<strong>Línea Vital:</strong> 310 566 82 34'
    '</div>',
    unsafe_allow_html=True,
)
st.divider()

# ── Cargar pipeline (cacheado) ────────────────────────────────────────────────
@st.cache_resource(show_spinner="Cargando pipeline RAG...")
def get_rag():
    return load_pipeline(model=LLM_MODEL, embed_model=EMBED_MODEL)


# ── Estado de sesión ──────────────────────────────────────────────────────────
GREETING = (
    "¡Hola! Soy el asistente virtual del **Área de Salud** de la UNAL Sede La Paz. "
    "Puedo ayudarte con preguntas sobre:\n\n"
    "- Servicios médicos y citas\n"
    "- Póliza de accidentes y seguros estudiantiles\n"
    "- Excusas médicas e incapacidades\n"
    "- Portabilidad y traslado de EPS\n"
    "- Salud mental y bienestar\n\n"
    "¿En qué puedo ayudarte hoy?"
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": GREETING}
    ]

# ── Botón para reiniciar conversación ────────────────────────────────────────
if st.button("Nueva conversación", use_container_width=False):
    st.session_state.messages = [
        {"role": "assistant", "content": GREETING}
    ]
    st.rerun()

# ── Renderizar historial ──────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Input del usuario ─────────────────────────────────────────────────────────
if prompt := st.chat_input("Escribe tu pregunta aquí…"):

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            rag = get_rag()

            history = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[:-1]
                if m["role"] in ("user", "assistant")
            ]

            answer = st.write_stream(
                rag.forward_streaming(question=prompt, chat_history=history)
            )

        except Exception as exc:
            answer = (
                f"Lo siento, ocurrió un error al procesar tu consulta.\n\n"
                f"Por favor intenta de nuevo o escribe directamente a "
                f"**salud_delapaz@unal.edu.co**.\n\n"
                f"_(Error: {exc})_"
            )
            st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
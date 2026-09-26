"""Reaplica un parche de compatibilidad necesario para que `ragas` importe.

Contexto (ver steps_given_2.md, sesion 2026-09-24):

`ragas` (todas las versiones probadas: 0.3.9 y 0.4.3) hace, al importarse,
`from langchain_community.chat_models.vertexai import ChatVertexAI` sin
proteger ese import. Las versiones actuales de `langchain-community` (0.3.x
en adelante) ya no traen ese modulo: las integraciones de Google Cloud se
movieron a un paquete aparte (`langchain-google-vertexai`). El resultado es
que **cualquier** `import ragas` revienta con
`ModuleNotFoundError: No module named 'langchain_community.chat_models.vertexai'`,
aunque este proyecto no usa Vertex AI (usa Ollama local/remoto en toda la app).

No existe una combinacion de versiones de ragas + langchain-community que
evite esto (se probo bajar ragas a 0.3.9: mismo error), asi que fijar
versiones en requirements-lock.txt no alcanza por si solo para que el
entorno sea reproducible. Este script reinstala un modulo "stub" minimo en
el mismo path que ragas espera, para que el import no falle. La clase nunca
se usa de verdad (el proyecto no invoca Vertex AI), asi que no cambia el
comportamiento de nada mas.

Cuando correrlo: despues de cualquier `pip install -r requirements.txt`
sobre un `.venv` nuevo (el lock por si solo no incluye este archivo, porque
no es un paquete instalado por pip).
"""

import importlib.util
from pathlib import Path

SHIM_CONTENT = '''\
# Compatibility shim - ver tools/fix_ragas_vertexai_shim.py para el porque.


class ChatVertexAI:
    def __init__(self, *args, **kwargs):
        raise ImportError(
            "ChatVertexAI ya no viene con langchain-community. Instala "
            "`langchain-google-vertexai` si de verdad se necesita Vertex AI; "
            "este proyecto no lo usa."
        )
'''


def main() -> None:
    spec = importlib.util.find_spec("langchain_community.chat_models")
    if spec is None or not spec.submodule_search_locations:
        raise SystemExit(
            "No se encontro langchain_community.chat_models instalado. "
            "Corre esto DESPUES de `pip install -r requirements.txt`."
        )
    chat_models_dir = Path(list(spec.submodule_search_locations)[0])
    target = chat_models_dir / "vertexai.py"
    target.write_text(SHIM_CONTENT, encoding="utf-8")
    print(f"Shim escrito en: {target}")


if __name__ == "__main__":
    main()

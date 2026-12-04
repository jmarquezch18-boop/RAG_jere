# steps_given_2.md — Clonar el repo de GitHub y armar el entorno

> Sesión 2.
> Fecha: 2026-09-24.
> Objetivo de la sesión: **traer el repo `RAG_jere` de GitHub (creado en la otra
> computadora) a esta máquina, y dejar un entorno virtual funcional** para
> seguir trabajando desde aquí.

---

## Contexto rápido

- Esta carpeta (`D:\TDG-juan\RAG\`) no era un repositorio git; tenía archivos
  sueltos de trabajo local (`Main_jere/`, `main_juan/`, notas, etc.), sin
  relación de control de versiones con el repo de GitHub.
- El repo de GitHub es `github.com/jmarquezch18-boop/RAG_jere`, público, con
  dos ramas (`master`, `limpieza-juan`) y un tag (`baseline-herrera-original`).
- El usuario pidió explícitamente **reemplazar** el contenido de esta carpeta
  por el repo clonado (no fusionar), y luego armar el entorno virtual.

---

## Qué se hizo y por qué

### 1. Backup antes de reemplazar

**Qué:** se copiaron todos los archivos locales previos (menos `.venv/`, que
es descartable) a una carpeta de respaldo antes de borrar nada.
**Por qué:** aunque el usuario pidió reemplazar, "antes de borrar o
sobrescribir, revisar el destino" — nunca hay que perder trabajo local sin
tener una copia primero, incluso con permiso explícito.
**Resultado:** el backup terminó en `D:\TDG-juan\_backup_2026-09-24\` (no en
`RAG_backup_2026-09-24` como se pidió al inicio — ver nota de permisos abajo).
Se verificó archivo por archivo que no faltara ni se duplicara nada.

### 2. Descubrimiento: `D:\TDG-juan\` es de solo lectura para este usuario

**Qué:** varios intentos de crear una carpeta o mover archivos directamente
bajo `D:\TDG-juan\` (fuera de `RAG\`) fallaron con "Acceso denegado", incluso
usando modo sin sandbox. `Get-Acl` confirmó: el ACL de esa carpeta solo da
`FullControl` a `SYSTEM` y `Administradores`; el usuario actual
(el usuario de Windows de esta máquina) solo tiene `ReadAndExecute`.
**Por qué importa:** esto **no es una restricción de Claude Code** — es un
permiso real de Windows en esta máquina. Cualquier operación futura que
intente escribir directamente en `D:\TDG-juan\` (fuera de `RAG\`) va a fallar
igual, sin importar qué herramienta se use.
**Consecuencia práctica:** el pip cache global (`D:\TDG-juan\pip_cache`,
configurado en `pip.ini`) tampoco es escribible aquí — hubo que instalar
paquetes con `--no-cache-dir`.

### 3. Clonado del repo

**Qué:** se limpió el contenido de `RAG\` (ya respaldado) y se clonó
`RAG_jere` (rama `master`, commit `a63711a`) directamente ahí.
**Por qué esa rama:** es la rama por defecto del repo (`HEAD` apunta a
`master`); el usuario la confirmó explícitamente frente a `limpieza-juan`.

### 4. Entorno virtual: Python 3.14 → 3.10

**Qué:** el primer intento usó Python 3.14.7 (el único que aparecía en el
`py` launcher del sistema). Falló al instalar `scikit-network` (dependencia
de `ragas`): no hay wheel precompilado para Python 3.14 en Windows, y
compilarlo requiere Microsoft C++ Build Tools (no instalado).
**Por qué se cambió a 3.10:** `MANUAL_USUARIO.md` del propio repo especifica
"Python 3.10+" y sugiere `conda create -n bot python=3.10`. Además, ya existía
un entorno conda vacío llamado `AmMamIn` con exactamente Python 3.10.20 —
parece haber sido preparado antes para este propósito y nunca usado. Se
recreó `.venv` usando ese intérprete como base, en vez de crear un conda env
nuevo, para mantener el flujo de trabajo local con `.venv` que ya usa el
resto del proyecto (ver `README.md`).
**Resultado:** con Python 3.10.20, todas las dependencias de
`requirements.txt` instalaron sin errores de compilación.

### 5. Bug real: `ragas` no importa

**Qué:** después de instalar todo, `import ragas` (y por lo tanto cualquier
script que use RAGAS) revienta con:
`ModuleNotFoundError: No module named 'langchain_community.chat_models.vertexai'`

**Diagnóstico:** este mismo bug ya lo había encontrado una sesión anterior
(ver `steps_given_1.md` en el backup, sesión del 2026-09-09) con las mismas
versiones exactas (`ragas==0.4.3`, `langchain-community==0.4.2`). Se confirmó
de nuevo aquí:
- `ragas` (probado en 0.3.9 y 0.4.3 — todas las versiones recientes) hace
  `from langchain_community.chat_models.vertexai import ChatVertexAI` sin
  protección al importarse.
- Las versiones actuales de `langchain-community` (0.3.x en adelante) ya no
  traen ese módulo — las integraciones de Google Cloud se movieron a un
  paquete aparte (`langchain-google-vertexai`).
- Bajar `ragas` de versión **no alcanza**: se probó `ragas==0.3.9` y falla
  igual. El módulo faltante es un problema de `langchain-community`, no de
  `ragas`, y prácticamente ninguna versión moderna de `langchain-community`
  lo tiene — bajarla lo suficiente rompería el resto del stack (`langchain`,
  `langchain-core` modernos lo necesitan).
- Este proyecto **no usa Vertex AI en ningún lado** (todo corre sobre Ollama,
  local o remoto), así que el import roto es puro ruido: `ragas` lo carga
  igual aunque nadie lo vaya a usar.

**Decisión tomada (distinta a la opción (c) que sugería `steps_given_1.md`):**
la sesión anterior recomendaba "fijar un conjunto de versiones compatibles" y
regenerar el lock. Se intentó, pero no existe tal combinación (ver arriba).
En su lugar se creó un **shim de compatibilidad**: un archivo mínimo que
define una clase `ChatVertexAI` que solo lanza error si alguien de verdad
intenta usarla (nadie la usa). Para que esto sea reproducible — y no un
parche invisible que se pierda al rehacer el entorno — quedó como:
- `tools/fix_ragas_vertexai_shim.py`: script versionado en el repo que
  reinstala el shim en el lugar exacto donde `ragas` lo busca.
- Una nota al inicio de `requirements-lock.txt` recordando correr ese script
  después de instalar el lock en un `.venv` nuevo.

**Por qué así y no de otra forma:** un lock file por sí solo no puede capturar
esto (el shim no es un paquete de PyPI), así que sin el script, cualquiera
que reconstruya el entorno desde cero con solo `pip install -r
requirements-lock.txt` se topa con el mismo bug sin saber por qué. Dejarlo
como script + nota en el lock es lo más cercano a "reproducible" que se puede
lograr dado que el bug es real y está en las librerías de terceros, no en
algo que se pueda fijar con versiones.

### 6. Verificación final

**Qué:** se corrió `run_all.py` (el entry point documentado en `README.md`)
para confirmar que el entorno realmente sirve, no solo que los imports
sueltos funcionan.
**Resultado:** avanzó sin errores de importación y se detuvo exactamente
donde se espera — pidiendo la variable de entorno `OLLAMA_URL`, que es
configuración normal de la app (no un problema del entorno). Es decir: **el
entorno está listo**; lo que sigue es configuración de uso (a qué servidor
Ollama apuntar), no instalación.

---

## Estado final del entorno (resumen)

| Área | Estado | Nota |
|---|---|---|
| Repo clonado | ✅ OK | `RAG_jere`, rama `master`, commit `a63711a` |
| Backup de archivos previos | ✅ OK | en `D:\TDG-juan\_backup_2026-09-24\` |
| `.venv` | ✅ OK | Python 3.10.20 (no 3.14 — ver punto 4) |
| Dependencias (`requirements.txt`) | ✅ OK | instalan limpio con Python 3.10 |
| `ragas` | ✅ Arreglado | vía shim versionado, ver `tools/fix_ragas_vertexai_shim.py` |
| `requirements-lock.txt` | ✅ Regenerado | 217 paquetes, con nota sobre el shim |
| `run_all.py` | ✅ Corre | se detiene en config esperada (`OLLAMA_URL`) |

---

## Pendiente / decisiones a tomar (no ejecutado aún) — al cierre del 2026-09-24

1. ~~Configurar `OLLAMA_URL`~~ — resuelto el 2026-09-25 (ver abajo): esta
   máquina **es** el servidor GPU de la universidad, así que se usa
   `localhost`.
2. El backup (`D:\TDG-juan\_backup_2026-09-24\`) quedó fuera de `RAG\` pero
   sigue en un lugar de solo-lectura para operaciones automáticas futuras;
   si se necesita moverlo de nuevo, probablemente requiera hacerlo a mano
   desde el explorador de archivos (con los permisos del usuario ahí sí
   alcanzan, a diferencia de por script).
3. ~~Confirmar si esta máquina tiene GPU NVIDIA~~ — resuelto el 2026-09-25:
   sí, NVIDIA RTX A5000 (24 GB). Esta máquina **es** el servidor GPU de la
   universidad, confirmado directamente por el usuario.

---

## Sesión 2 (continuación) — 2026-09-25: instalar Ollama, correr el Paso 6,
## y el bug que costó 15 horas

> Mismo hilo de conversación que el 2026-09-24, cruzó medianoche.

### 1. Aclaración clave del usuario: esta máquina es el servidor de la universidad

El usuario aclaró directamente: "this computer im using right now is the
server for the university so here can be the local model". Esto cambia la
lectura de todo lo anterior: no hay que apuntar a una IP remota de GPU
universitaria — **esta máquina es esa GPU**. Confirmado con `nvidia-smi`:
NVIDIA RTX A5000, 24 GB VRAM, driver con CUDA 13.2.

Consecuencia práctica: `OLLAMA_URL=http://localhost:11434`.

### 2. Instalación de Ollama

**Qué:** Ollama no estaba instalado en la máquina (a pesar de que su
carpeta seguía en el PATH del sistema — instalación anterior removida sin
limpiar el PATH). Se instaló vía `winget install Ollama.Ollama`.
**Problema y fix:** el instalador falló la primera vez por
`Espacio en disco insuficiente` en C: (que tenía solo 1.7 GB libres). Se
reinstaló apuntando explícitamente a `D:\Ollama` con
`/DIR="D:\Ollama" /VERYSILENT`. También se redirigió `OLLAMA_MODELS` a
`D:\Ollama\models` (variable de entorno de usuario, persistente) para que
los modelos (varios GB cada uno) tampoco se guarden en C:.
**Modelos descargados:** `gemma3:4b`, `llama3.2:latest`,
`mxbai-embed-large:latest`, `qwen2.5:14b` (ya no se usa, ver más abajo),
`qwen3:14b` (nuevo juez).

### 3. Cambio de juez RAGAS por pedido explícito del usuario

El usuario pidió cambiar el juez de `qwen2.5:14b` a `qwen3` (cualquier
tamaño, no necesariamente 14B). Se aplicó como `qwen3:14b` en
`src/config.py`, documentado con fecha en `LIMPIEZA_DE_JUAN.md` §12 (ver
ese archivo para el detalle — es la bitácora de cambios de configuración
del propio proyecto, no de esta bitácora personal).
`qwen2.5:14b` quedó descargado pero sin uso activo (ni juez ni generador);
se dejó en disco porque ya estaba descargado, no porque haga falta.

### 4. Excel de validación de ground truth para Yency Cardoso

El usuario pidió generar y enviar al celular un Excel con las preguntas y
respuestas de referencia de los datasets de evaluación (v2: 15, v5: 78),
para que la tutora del Área de Salud las revise — esto es el punto 6 del
veredicto de `LIMPIEZA_DE_JUAN.md` §10 (ground truth sin validar). Se
generó con un script (`pandas` + `openpyxl`, ambos ya en el entorno) leyendo
directamente los `.py` de los datasets, con columnas en blanco para que
Yency marque correcto/incorrecto y deje comentarios. Enviado con la
herramienta de envío de archivos al usuario (llega también a su celular).
Se omitió a propósito el mecanismo de encuesta de satisfacción (punto 4 del
veredicto) — pedido explícito del usuario de dejarlo fuera por ahora.

### 5. GPU para el reranker: se prometió y casi se olvida

El usuario había pedido antes (en la sesión previa) instalar `torch` con
soporte CUDA para que el reranker (`BAAI/bge-reranker-v2-m3`) corra en GPU
en vez de CPU. Esto se **olvidó** hacer y solo salió a la luz porque el
usuario preguntó directamente "is all this running on cpu or gpu?" — un
subagente confirmó que los LLMs sí usaban GPU (vía Ollama) pero el reranker
seguía en CPU porque `torch` seguía siendo la build CPU-only. Lección para
mí: cuando el usuario aprueba una tarea ("sí, instala GPU"), no debe
quedar pendiente sin más que una nota interna — hay que hacerla o decir
explícitamente que se está posponiendo y por qué.

**Fix:** se instaló `torch==2.14.0+cu126` + `torchvision==0.29.0+cu126`
(mismas versiones que la build CPU, solo cambia el backend) desde
`https://download.pytorch.org/whl/cu126`. Verificado con
`torch.cuda.is_available() == True` y `torch.cuda.get_device_name(0)`.

### 6. El bug de las 15 horas: filtro dinámico + C: lleno + excepción silenciada

**Qué pasó:** se corrió el Paso 6 completo (3×v2 + 3×v5) la primera vez
antes del fix de GPU (CPU) y la segunda vez después (GPU). **Las dos
corridas completas (6 evaluaciones) fallaron, las 6 de la misma forma**:
el "filtro dinámico" de `evaluate_ragas.py` (línea ~147,
`_tiene_contexto()`) descartó el 100 % de las preguntas
("15 → 0", "78 → 0") en cada corrida, y luego RAGAS crasheaba con
`IndexError: list index out of range` al intentar evaluar un dataset vacío.
La corrida completa tardó **~15 horas** en fallar (de la tarde del 24 a la
mañana del 25).

**Diagnóstico (por qué no se veía el error real):**
`_tiene_contexto()` llama al pipeline RAG completo (a pesar de que su
comentario decía "retrieval rápido, sin LLM" — eso ya no era cierto) y
tiene un `except Exception: return False` que convierte *cualquier* error
real en un falso "sin contexto recuperable", sin imprimir nada. Para
encontrar el error real hubo que llamar al pipeline directamente fuera de
ese filtro.

**Causa raíz real:** `C:` se quedó **completamente sin espacio** (llegó a
tener solo 5.4 MB libres) porque el reranker `BAAI/bge-reranker-v2-m3`
(~2.3 GB) se descarga la primera vez que se usa, y la caché de Hugging Face
(`~/.cache/huggingface`) vive en `C:` por defecto — el mismo patrón de
"todo lo pesado cae en C: sin querer" que ya había pasado con el
instalador de Ollama, el pip cache y el instalador de `torch`. Con `C:`
lleno, la descarga fallaba (confirmado con el propio warning de
`huggingface_hub`: *"Not enough free disk space... expected file size is
2271.07 MB... only has 475.55 MB free"*), y como esto pasaba dentro del
`except` silencioso, cada intento se veía como "0 chunks" en vez de como
un error de descarga — y como el reranker se carga en cada llamada al
pipeline (no una sola vez), esto se repitió para cada una de las 279
preguntas evaluadas en total (15+78, ×3 corridas cada versión, ×2 corridas
completas), de ahí las ~15 horas.

**Fix aplicado (dos partes):**
1. **Infraestructura:** se limpió la caché parcial/corrupta de
   `C:\Users\<usuario>\.cache\huggingface` y se redirigió `HF_HOME` a
   `D:\TDG-juan\RAG\_hf_cache` (variable de entorno de usuario, persistente
   — mismo patrón que `OLLAMA_MODELS`). Verificado end-to-end: el reranker
   descarga a `D:`, carga, y el pipeline devuelve 6 chunks + una respuesta
   correcta para una pregunta de prueba.
2. **Código:** se cambió el `except Exception: return False` de
   `_tiene_contexto()` en `evaluation/evaluate_ragas.py` para que imprima
   el tipo y mensaje del error real antes de descartar la pregunta. No
   cambia el comportamiento del filtro (sigue descartando preguntas sin
   contexto), solo hace visible cuándo el descarte es en realidad un error
   de infraestructura y no un problema genuino de retrieval.

**Estado:** Paso 6 se relanzó por tercera vez con todo lo anterior
corregido (GPU + `HF_HOME` en D: + excepción visible). En progreso al
cierre de esta entrada.

**Nota sobre `qwen2.5:14b` vs `qwen3:14b`:** el cambio de juez (punto 3) no
resuelve del todo el punto 7 de `LIMPIEZA_DE_JUAN.md` §10 (riesgo de sesgo
del juez) — sigue siendo la misma familia Qwen, solo otra generación. Se
lo señalé explícitamente al usuario; queda como mejora futura si se quiere
una validación cruzada más fuerte.

## Pendiente al cierre de esta entrada (2026-09-25)

1. Esperar a que termine la corrida real del Paso 6 (3×v2 + 3×v5).
2. Con los CSV resultantes: calcular media ± rango de las 4 métricas RAGAS
   y de latencia por versión, y registrarlo en `LIMPIEZA_DE_JUAN.md` §9.
3. `git tag baseline-limpio-v1` — **no hacer sin que el usuario lo pida
   explícitamente** (instrucción del entorno: solo commitear/taguear
   cuando el usuario lo pide).
4. `C:` sigue muy justo de espacio (~0.9 GB libres tras la limpieza) — no
   es un problema que haya que resolver a fondo salvo que el usuario lo
   pida, pero cualquier instalación futura en esta máquina debe asumir que
   **nada pesado puede ir a C: sin antes redirigirlo a D:**.
5. Yency: pendiente que revise el Excel enviado y pendiente confirmar con
   ella el ground truth (punto 6 del veredicto, gestión humana).
6. Punto 7 del veredicto (sesgo del juez) solo parcialmente atendido, ver
   nota arriba.

### 7. Cierre: commit, tag y push (2026-09-25, pedido explícito del usuario)

Todo lo de esta sesión estaba sin commitear sobre `a63711a`. El usuario pidió
explícitamente "hacer las cosas para que el proyecto quede claro y
consistente", así que:

1. Se creó la rama `correcciones-paso6` (no se commiteó directo a `master`).
2. `.gitignore`: se agregaron `_hf_cache/`, `chroma_db_backup_*/`, los logs
   crudos de corridas (`_baseline_run_log.txt`, `_rejudge_log.txt`) y
   `.claude/scheduled_tasks.lock` — nada de esto debe vivir en git.
3. Se encontraron y limpiaron 2 carpetas UUID obsoletas dentro de
   `chroma_db/` (una de un `ingest.py` que falló a medias por el bug de
   Unicode, otra de la colección ya reemplazada) — se verificó primero, vía
   `sqlite3` sobre `chroma.sqlite3`, cuál UUID es el que la colección viva
   realmente usa, antes de borrar nada.
4. Commit único con los 33 archivos reales (código, config, resultados,
   docs, herramientas nuevas) — mensaje detallado explicando cada cambio.
5. Tag anotado `baseline-limpio-v1` sobre ese commit (no sobre `a63711a`,
   que no tiene ninguno de los fixes — taguear ahí habría sido un tag que
   no reproduce lo que dice reproducir).
6. Con confirmación explícita del usuario: merge (`fast-forward`) de
   `correcciones-paso6` a `master`, push de `master` y del tag a
   `origin` (GitHub), y borrado de la rama local ya fusionada.

**Nota importante para el TDG:** el usuario preguntó si se midió la latencia
de cada paso individual del pipeline (routing, HyDE, retrieval, reranking,
generación) por separado. **No** — solo se mide el tiempo total de
`rag(question=q)` de punta a punta (columna `latency_s` en los CSV,
confirmado que `src/core/rag_pipeline.py` no tiene ninguna instrumentación
interna de tiempo por paso). Si el TDG necesita ese desglose, hay que
agregar instrumentación nueva — no existe todavía.

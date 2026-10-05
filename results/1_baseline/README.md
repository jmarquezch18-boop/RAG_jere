# results/1_baseline/ — resultados reproducibles

Estado tras la limpieza del 2026-09-07 (ver `../../docs/bitacoras/LIMPIEZA_DE_JUAN.md`).

Todos los CSV de aqui usan el embedding **`mxbai-embed-large:latest`** 
(colección `salud_mxbai_embed_large_latest`, la única en disco).

- `n=15` → dataset `test_dataset_v2` (15 preguntas).
- `n=67` → dataset `test_dataset_v5` (78 preguntas − 11 que el filtro dinámico descarta).
- `ragas_latest_<tag>.csv` = copia de la corrida timestamped más reciente de ese tag.
- Los CSV que NO se pueden reproducir se movieron a `../historico/no_reproducible/`.

## Cómo regenerar

```bash
export OLLAMA_URL=http://localhost:11434   # o la IP de la GPU
python run_all.py --skip-ingest --test-version v2 --rag-llm <LLM>
python run_all.py --skip-ingest --test-version v5 --rag-llm <LLM>
```

El LLM de la **línea base** es `gemma3:4b` (Campo B). El resto son corridas de comparación.

## Corridas por LLM (promedios; F=faithfulness AR=answer_relevancy CP=context_precision CR=context_recall)

### `gemma2-latest`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.849 | 0.809 | 0.830 | 0.888 |
| official 20260514_101755 | 15 | 0.696 | 0.684 | 0.939 | 0.876 |
| official 20260530_101230 | 67 | 0.849 | 0.809 | 0.830 | 0.888 |

### `gemma3-4b`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.874 | 0.834 | 0.847 | 0.918 |
| official 20260513_221306 | 15 | 0.903 | 0.743 | 0.959 | 0.931 |
| official 20260520_213110 | 67 | 0.918 | 0.833 | 0.839 | 0.888 |
| official 20260524_173004 | 67 | 0.874 | 0.834 | 0.847 | 0.918 |

### `gemma4-E4B`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 15 | 0.450 | 0.675 | 0.926 | 0.909 |
| official 20260514_002408 | 15 | 0.450 | 0.675 | 0.926 | 0.909 |

### `llama3-latest`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 15 | 0.557 | 0.617 | 0.945 | 0.964 |
| official 20260522_160942 | 67 | 0.784 | 0.793 | 0.840 | 0.918 |
| official 20260530_174658 | 15 | 0.529 | 0.497 | 0.914 | 0.956 |
| official 20260531_032959 | 15 | 0.661 | 0.661 | 0.945 | 0.931 |
| official 20260601_154540 | 15 | 0.557 | 0.617 | 0.945 | 0.964 |

### `llama3.1-latest`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.860 | 0.860 | 0.834 | 0.888 |
| official 20260514_083627 | 15 | 0.892 | 0.744 | 0.929 | 0.853 |
| official 20260521_163133 | 67 | 0.883 | 0.850 | 0.831 | 0.903 |
| official 20260522_124850 | 67 | 0.860 | 0.860 | 0.834 | 0.888 |

### `neural-chat-latest`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.734 | 0.761 | 0.857 | 0.925 |
| official 20260513_232147 | 15 | 0.739 | 0.593 | 0.937 | 0.978 |
| official 20260523_003852 | 67 | 0.732 | 0.767 | 0.840 | 0.903 |
| official 20260530_024532 | 67 | 0.734 | 0.761 | 0.857 | 0.925 |

### `openhermes-v2.5`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 15 | 0.699 | 0.672 | 0.949 | 0.889 |
| official 20260522_205015 | 67 | 0.785 | 0.850 | 0.828 | 0.918 |
| official 20260601_114729 | 15 | 0.699 | 0.672 | 0.949 | 0.889 |

### `qwen2.5-7b`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.842 | 0.803 | 0.852 | 0.903 |
| official 20260514_114129 | 15 | 0.780 | 0.767 | 0.946 | 0.909 |
| official 20260521_134035 | 67 | 0.842 | 0.803 | 0.852 | 0.903 |

### `qwen3-8b`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.837 | 0.753 | 0.836 | 0.888 |
| official 20260514_192453 | 15 | 0.914 | 0.621 | 0.955 | 0.900 |
| official 20260514_204402 | 15 | 0.846 | 0.656 | 0.926 | 0.899 |
| official 20260520_160336 | 15 | 0.816 | 0.642 | 0.937 | 0.909 |
| official 20260521_003403 | 67 | 0.816 | 0.721 | 0.840 | 0.873 |
| official 20260521_093444 | 67 | 0.837 | 0.753 | 0.836 | 0.888 |

### `starling-lm-latest`

| corrida | n | F | AR | CP | CR |
|---|---|---|---|---|---|
| latest - | 67 | 0.697 | 0.843 | 0.839 | 0.888 |
| official 20260514_145626 | 15 | 0.608 | 0.666 | 0.931 | 0.964 |
| official 20260514_180748 | 15 | 0.621 | 0.704 | 0.932 | 0.909 |
| official 20260523_040026 | 67 | 0.697 | 0.843 | 0.839 | 0.888 |

## Nota sobre `../historico/informes_herrera/`

Los CSV dentro de `results/historico/informes_herrera/01..05/` son checkpoints históricos 
del desarrollo heredado. Los de los checkpoints 01–03 usan una versión de 
`test_dataset_v2` de **10 preguntas** (hoy tiene 15) y el checkpoint 04 usa el 
**Campo A** (`qwen3-embedding:4b`). No son reproducibles con el estado actual; 
se conservan por su valor de contexto (cada carpeta tiene su `INFORME.md`).

# results/2_agentic/

Resultados RAGAS y de latencia del Agentic RAG (variante **A1-rápida**,
Actividad 2.2), mismas métricas y datasets (v2, v5) que `../1_baseline/`.

**Para el análisis completo y la lectura honesta de estos números, ver
[`docs/A_arquitecturas_rag/2.3_comparacion_resultados.md`](../../docs/A_arquitecturas_rag/2.3_comparacion_resultados.md)
— esta tabla es solo para ubicar rápido qué CSV corresponde a qué corrida.**

## Cómo regenerar

```bash
export OLLAMA_URL=http://localhost:11434
python evaluation/evaluate_ragas.py --arch agentic --test-version v2
python evaluation/evaluate_ragas.py --arch agentic --test-version v5
```

## Corridas (F=faithfulness AR=answer_relevancy CP=context_precision CR=context_recall)

### Corrida 3 — tras robustecer el Agentic RAG (2026-10-13/14) — **la vigente**

Ver `docs/A_arquitecturas_rag/2.3_comparacion_resultados.md` §"Corrida 3"
para la lectura completa — incluye el desglose entre respuestas
bloqueadas por el nuevo chequeo de seguridad (31% en v2, 8% en v5) y el
resto, porque el promedio agregado solo no cuenta toda la historia.

| Dataset | Corrida | n | F | AR | CP | CR | Latencia |
|---|---|---|---|---|---|---|---|
| v2 | `20261013_154057` | 15 | 0.577 | 0.447 | 0.796 | 0.911 | 25.0s |
| v2 | `20261013_162614` | 15 | 0.688 | 0.507 | 0.832 | 0.890 | 25.2s |
| v2 | `20261013_171049` | 15 | 0.683 | 0.388 | 0.830 | 0.921 | 24.5s |
| v2 | **media** | 15 | **0.650** | **0.447** | **0.819** | **0.908** | **24.9s** |
| v5 | `20261013_175705` | 78 | 0.895 | 0.617 | 0.820 | 0.913 | 18.3s |
| v5 | `20261013_205631` | 78 | 0.850 | 0.596 | 0.810 | 0.913 | 17.9s |
| v5 | `20261013_235946` | 78 | 0.832 | 0.594 | 0.820 | 0.887 | 18.4s |
| v5 | **media** | 78 | **0.859** | **0.602** | **0.816** | **0.904** | **18.2s** |

### Corrida 2 — umbrales CRAG calibrados (2026-10-07) — histórico, superado por la Corrida 3

| Dataset | Corrida | n | F | AR | CP | CR | Latencia |
|---|---|---|---|---|---|---|---|
| v2 | `20261007_103740` | 15 | 0.847 | 0.587 | 0.826 | 0.933 | 13.1s |
| v2 | `20261007_111732` | 15 | 0.813 | 0.608 | 0.837 | 0.822 | 13.9s |
| v2 | `20261007_115510` | 15 | 0.659 | 0.606 | 0.859 | 0.800 | 13.6s |
| v2 | **media** | 15 | **0.773** | **0.600** | **0.841** | **0.852** | **13.5s** |
| v5 | `20261007_123426` | 78 | 0.853 | 0.670 | 0.814 | 0.875 | 8.1s |
| v5 | `20261007_145049` | 78 | 0.851 | 0.661 | 0.798 | 0.893 | 8.3s |
| v5 | `20261007_170329` | 78 | 0.866 | 0.648 | 0.796 | 0.866 | 8.3s |
| v5 | **media** | 78 | **0.857** | **0.660** | **0.803** | **0.878** | **8.2s** |

### Corrida 1 — umbrales con bug de escala (2026-10-06/07) — histórico, no usar

Tenía `AGENTIC_SCORE_HIGH=2.0` / `AGENTIC_SCORE_LOW=-3.0`, un rango
imposible de alcanzar dado que el score real va de 0 a 1 — ver
`docs/A_arquitecturas_rag/2.3_comparacion_resultados.md` para el detalle
completo del bug y por qué se dejan estos CSV como referencia histórica
en vez de borrarlos.

| Dataset | Corrida | n | F | AR | CP | CR | Latencia |
|---|---|---|---|---|---|---|---|
| v2 | `20261006_225304` | 15 | 0.786 | 0.619 | 0.797 | 0.783 | 8.5s |
| v2 | `20261006_232555` | 15 | 0.705 | 0.606 | 0.841 | 0.715 | 9.9s |
| v2 | `20261006_235852` | 15 | 0.678 | 0.619 | 0.795 | 0.795 | 9.8s |
| v5 | `20261007_003210` | 78 | 0.891 | 0.641 | 0.793 | 0.882 | 7.8s |
| v5 | `20261007_024029` | 78 | 0.816 | 0.661 | 0.801 | 0.877 | 7.9s |
| v5 | `20261007_044359` | 78 | 0.888 | 0.663 | 0.796 | 0.859 | 7.9s |

### Otros archivos en esta carpeta

- `calibracion_crag_scores_*.csv` — distribución del score del reranker
  sobre las 93 preguntas (una sola pasada, sin juez RAGAS), usada para
  elegir los umbrales de la Corrida 2. Ver `tools/calibrar_umbrales_crag.py`.
- `filtro_descartadas_*.txt` — preguntas descartadas por el filtro
  dinámico (sin contexto recuperable) en cada corrida.
- `ragas_latest_*.csv` — copia de la corrida más reciente, sin timestamp
  en el nombre (para scripts que necesiten "el último resultado").

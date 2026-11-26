# Prueba estadística — bootstrap pareado (20261126_014930)

Generado por `tools/prueba_estadistica_bootstrap.py` (B = 10000, semilla = 2026).
Diferencia = **B − A**, sobre las preguntas que calificaron ambos sistemas (promedio de las 3
repeticiones por pregunta). IC 95% por bootstrap percentil; p por permutación de signos;
p_holm corregido por Holm sobre las 120 pruebas de este archivo.

**Cómo leerlo:** si el IC 95% no incluye el 0, la diferencia es real (✓). Si lo incluye, no se
puede afirmar que un sistema sea mejor que el otro en esa métrica (—). En latencia, una
diferencia negativa es B más rápido. "No resiste Holm" = el IC no toca el 0 pero, al
corregir por hacer muchas pruebas a la vez, ya no es concluyente.

## Corrida 4 (tabla vigente de 2.3)

### B = Agentic anterior (Corrida 4)  vs.  A = Línea base (Corrida 4)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.787 | 0.846 | +0.059 | [+0.006, +0.118] | 1.000 | ✓ B mejor (no resiste Holm) |
| answer_relevancy | v2 | 15 | 0.639 | 0.628 | -0.011 | [-0.048, +0.030] | 1.000 | — no se puede afirmar |
| context_precision | v2 | 15 | 0.834 | 0.820 | -0.014 | [-0.120, +0.066] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.929 | 0.936 | +0.007 | [+0.000, +0.018] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 16.209 | 11.240 | -4.969 | [-7.533, -2.162] | 0.440 | ✓ B mejor (no resiste Holm) |
| faithfulness | v5 | 58 | 0.894 | 0.894 | -0.000 | [-0.030, +0.029] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.670 | 0.663 | -0.006 | [-0.019, +0.007] | 1.000 | — no se puede afirmar |
| context_precision | v5 | 58 | 0.875 | 0.834 | -0.041 | [-0.082, -0.002] | 1.000 | ✓ B peor (no resiste Holm) |
| context_recall | v5 | 58 | 0.950 | 0.921 | -0.029 | [-0.075, +0.006] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 15.612 | 8.045 | -7.568 | [-8.683, -6.382] | 0.012 | ✓ B mejor |
| faithfulness | v2+v5 | 73 | 0.872 | 0.884 | +0.012 | [-0.014, +0.040] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.663 | 0.656 | -0.007 | [-0.020, +0.006] | 1.000 | — no se puede afirmar |
| context_precision | v2+v5 | 73 | 0.867 | 0.831 | -0.035 | [-0.073, +0.002] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 73 | 0.946 | 0.924 | -0.021 | [-0.059, +0.007] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 73 | 15.735 | 8.701 | -7.034 | [-8.100, -5.932] | 0.012 | ✓ B mejor |

### B = Agentic robusto (Corrida 4)  vs.  A = Línea base (Corrida 4)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.787 | 0.718 | -0.069 | [-0.159, +0.009] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2 | 15 | 0.639 | 0.481 | -0.158 | [-0.243, -0.087] | 0.022 | ✓ B peor |
| context_precision | v2 | 15 | 0.834 | 0.843 | +0.009 | [-0.072, +0.092] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.929 | 0.909 | -0.020 | [-0.064, +0.007] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 16.209 | 24.910 | +8.701 | [+1.558, +19.926] | 1.000 | ✓ B peor (no resiste Holm) |
| faithfulness | v5 | 58 | 0.894 | 0.888 | -0.006 | [-0.052, +0.034] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.670 | 0.641 | -0.028 | [-0.062, -0.001] | 1.000 | ✓ B peor (no resiste Holm) |
| context_precision | v5 | 58 | 0.875 | 0.841 | -0.034 | [-0.073, +0.002] | 1.000 | — no se puede afirmar |
| context_recall | v5 | 58 | 0.950 | 0.941 | -0.009 | [-0.057, +0.029] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 15.612 | 16.835 | +1.222 | [-0.107, +2.568] | 1.000 | — no se puede afirmar |
| faithfulness | v2+v5 | 73 | 0.872 | 0.853 | -0.019 | [-0.059, +0.018] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.663 | 0.608 | -0.055 | [-0.088, -0.026] | 0.042 | ✓ B peor |
| context_precision | v2+v5 | 73 | 0.867 | 0.841 | -0.025 | [-0.061, +0.009] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 73 | 0.946 | 0.934 | -0.012 | [-0.051, +0.019] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 73 | 15.735 | 18.494 | +2.759 | [+0.764, +5.500] | 0.617 | ✓ B peor (no resiste Holm) |

### B = Agentic robusto (Corrida 4)  vs.  A = Agentic anterior (Corrida 4)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.846 | 0.718 | -0.128 | [-0.215, -0.044] | 1.000 | ✓ B peor (no resiste Holm) |
| answer_relevancy | v2 | 15 | 0.628 | 0.481 | -0.147 | [-0.243, -0.061] | 0.705 | ✓ B peor (no resiste Holm) |
| context_precision | v2 | 15 | 0.820 | 0.843 | +0.023 | [-0.029, +0.074] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.936 | 0.909 | -0.027 | [-0.066, +0.000] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 11.240 | 24.910 | +13.670 | [+5.995, +25.032] | 0.042 | ✓ B peor |
| faithfulness | v5 | 58 | 0.894 | 0.888 | -0.006 | [-0.052, +0.035] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.663 | 0.641 | -0.022 | [-0.054, +0.004] | 1.000 | — no se puede afirmar |
| context_precision | v5 | 58 | 0.834 | 0.841 | +0.006 | [-0.011, +0.027] | 1.000 | — no se puede afirmar |
| context_recall | v5 | 58 | 0.921 | 0.941 | +0.019 | [-0.021, +0.067] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 8.045 | 16.835 | +8.790 | [+7.177, +10.355] | 0.012 | ✓ B peor |
| faithfulness | v2+v5 | 73 | 0.884 | 0.853 | -0.031 | [-0.073, +0.007] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.656 | 0.608 | -0.048 | [-0.081, -0.018] | 0.414 | ✓ B peor (no resiste Holm) |
| context_precision | v2+v5 | 73 | 0.831 | 0.841 | +0.010 | [-0.008, +0.029] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 73 | 0.924 | 0.934 | +0.010 | [-0.024, +0.049] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 73 | 8.701 | 18.494 | +9.793 | [+7.701, +12.510] | 0.012 | ✓ B peor |

## Referencias vigentes (Corrida 6)

### B = Agentic anterior + fix demos (Corrida 6, referencia vigente)  vs.  A = Línea base (Corrida 4)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.787 | 0.871 | +0.084 | [+0.027, +0.142] | 1.000 | ✓ B mejor (no resiste Holm) |
| answer_relevancy | v2 | 15 | 0.639 | 0.607 | -0.033 | [-0.066, -0.002] | 1.000 | ✓ B peor (no resiste Holm) |
| context_precision | v2 | 15 | 0.834 | 0.815 | -0.019 | [-0.101, +0.050] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.929 | 0.945 | +0.016 | [-0.004, +0.040] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 16.209 | 11.205 | -5.004 | [-7.514, -2.222] | 0.500 | ✓ B mejor (no resiste Holm) |
| faithfulness | v5 | 58 | 0.894 | 0.914 | +0.020 | [-0.020, +0.058] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.670 | 0.665 | -0.005 | [-0.020, +0.009] | 1.000 | — no se puede afirmar |
| context_precision | v5 | 58 | 0.875 | 0.844 | -0.031 | [-0.072, +0.009] | 1.000 | — no se puede afirmar |
| context_recall | v5 | 58 | 0.950 | 0.925 | -0.025 | [-0.069, +0.003] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 15.612 | 7.765 | -7.847 | [-8.967, -6.602] | 0.012 | ✓ B mejor |
| faithfulness | v2+v5 | 73 | 0.872 | 0.905 | +0.033 | [-0.002, +0.066] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.663 | 0.653 | -0.011 | [-0.025, +0.003] | 1.000 | — no se puede afirmar |
| context_precision | v2+v5 | 73 | 0.867 | 0.838 | -0.028 | [-0.065, +0.007] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 73 | 0.946 | 0.929 | -0.017 | [-0.052, +0.008] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 73 | 15.735 | 8.472 | -7.263 | [-8.342, -6.145] | 0.012 | ✓ B mejor |

### B = Agentic robusto sin chequeo LLM (Corrida 6)  vs.  A = Línea base (Corrida 4)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.787 | 0.786 | -0.001 | [-0.089, +0.092] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2 | 15 | 0.639 | 0.534 | -0.106 | [-0.167, -0.053] | 0.052 | ✓ B peor (no resiste Holm) |
| context_precision | v2 | 15 | 0.834 | 0.837 | +0.003 | [-0.119, +0.105] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.929 | 0.900 | -0.029 | [-0.087, +0.030] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 16.209 | 25.404 | +9.194 | [+2.472, +20.143] | 0.465 | ✓ B peor (no resiste Holm) |
| faithfulness | v5 | 58 | 0.894 | 0.929 | +0.035 | [-0.002, +0.072] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.670 | 0.644 | -0.026 | [-0.052, -0.002] | 1.000 | ✓ B peor (no resiste Holm) |
| context_precision | v5 | 58 | 0.875 | 0.826 | -0.049 | [-0.086, -0.016] | 0.504 | ✓ B peor (no resiste Holm) |
| context_recall | v5 | 58 | 0.950 | 0.911 | -0.039 | [-0.089, +0.006] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 15.612 | 16.582 | +0.970 | [-0.377, +2.290] | 1.000 | — no se puede afirmar |
| faithfulness | v2+v5 | 73 | 0.872 | 0.900 | +0.028 | [-0.006, +0.063] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.663 | 0.621 | -0.042 | [-0.068, -0.019] | 0.093 | ✓ B peor (no resiste Holm) |
| context_precision | v2+v5 | 73 | 0.867 | 0.829 | -0.038 | [-0.077, -0.003] | 1.000 | ✓ B peor (no resiste Holm) |
| context_recall | v2+v5 | 73 | 0.946 | 0.909 | -0.037 | [-0.081, -0.000] | 1.000 | ✓ B peor (no resiste Holm) |
| latency_s | v2+v5 | 73 | 15.735 | 18.395 | +2.660 | [+0.706, +5.419] | 0.528 | ✓ B peor (no resiste Holm) |

### B = Agentic robusto sin chequeo LLM (Corrida 6)  vs.  A = Agentic anterior + fix demos (Corrida 6, referencia vigente)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.871 | 0.786 | -0.085 | [-0.144, -0.028] | 1.000 | ✓ B peor (no resiste Holm) |
| answer_relevancy | v2 | 15 | 0.607 | 0.534 | -0.073 | [-0.142, -0.012] | 1.000 | ✓ B peor (no resiste Holm) |
| context_precision | v2 | 15 | 0.815 | 0.837 | +0.022 | [-0.028, +0.080] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.945 | 0.900 | -0.045 | [-0.102, +0.004] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 11.205 | 25.404 | +14.198 | [+7.138, +25.287] | 0.012 | ✓ B peor |
| faithfulness | v5 | 58 | 0.914 | 0.929 | +0.015 | [-0.023, +0.055] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.665 | 0.644 | -0.021 | [-0.041, -0.004] | 1.000 | ✓ B peor (no resiste Holm) |
| context_precision | v5 | 58 | 0.844 | 0.826 | -0.018 | [-0.055, +0.015] | 1.000 | — no se puede afirmar |
| context_recall | v5 | 58 | 0.925 | 0.911 | -0.013 | [-0.059, +0.029] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 7.765 | 16.582 | +8.817 | [+7.165, +10.329] | 0.012 | ✓ B peor |
| faithfulness | v2+v5 | 73 | 0.905 | 0.900 | -0.005 | [-0.038, +0.030] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.653 | 0.621 | -0.032 | [-0.053, -0.012] | 0.245 | ✓ B peor (no resiste Holm) |
| context_precision | v2+v5 | 73 | 0.838 | 0.829 | -0.010 | [-0.042, +0.019] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 73 | 0.929 | 0.909 | -0.020 | [-0.057, +0.016] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 73 | 8.472 | 18.395 | +9.923 | [+7.853, +12.528] | 0.012 | ✓ B peor |

## E23: modelos nuevos vs. viejos

### B = Agentic anterior, modelos nuevos (E23)  vs.  A = Agentic anterior + fix demos (Corrida 6, referencia vigente)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.871 | 0.813 | -0.058 | [-0.144, +0.033] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2 | 15 | 0.607 | 0.599 | -0.008 | [-0.036, +0.023] | 1.000 | — no se puede afirmar |
| context_precision | v2 | 15 | 0.815 | 0.760 | -0.055 | [-0.131, +0.015] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.945 | 0.935 | -0.010 | [-0.073, +0.044] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 11.205 | 8.858 | -2.347 | [-5.157, -0.269] | 1.000 | ✓ B mejor (no resiste Holm) |
| faithfulness | v5 | 58 | 0.914 | 0.920 | +0.006 | [-0.033, +0.046] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 58 | 0.665 | 0.623 | -0.042 | [-0.063, -0.023] | 0.012 | ✓ B peor |
| context_precision | v5 | 58 | 0.844 | 0.833 | -0.011 | [-0.045, +0.018] | 1.000 | — no se puede afirmar |
| context_recall | v5 | 58 | 0.925 | 0.944 | +0.019 | [-0.018, +0.067] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 58 | 7.765 | 7.462 | -0.303 | [-0.936, +0.146] | 1.000 | — no se puede afirmar |
| faithfulness | v2+v5 | 73 | 0.905 | 0.898 | -0.007 | [-0.044, +0.030] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 73 | 0.653 | 0.618 | -0.035 | [-0.053, -0.018] | 0.012 | ✓ B peor |
| context_precision | v2+v5 | 73 | 0.838 | 0.818 | -0.020 | [-0.052, +0.008] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 73 | 0.929 | 0.942 | +0.013 | [-0.019, +0.052] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 73 | 8.472 | 7.749 | -0.723 | [-1.504, -0.107] | 1.000 | ✓ B mejor (no resiste Holm) |

### B = Agentic robusto, modelos nuevos (E23)  vs.  A = Agentic robusto (Corrida 4)

| Métrica | Dataset | n pares | A | B | B − A | IC 95% | p (Holm) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| faithfulness | v2 | 15 | 0.718 | 0.787 | +0.070 | [-0.081, +0.196] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2 | 15 | 0.481 | 0.497 | +0.016 | [-0.126, +0.149] | 1.000 | — no se puede afirmar |
| context_precision | v2 | 15 | 0.843 | 0.776 | -0.068 | [-0.186, +0.030] | 1.000 | — no se puede afirmar |
| context_recall | v2 | 15 | 0.909 | 0.883 | -0.025 | [-0.107, +0.050] | 1.000 | — no se puede afirmar |
| latency_s | v2 | 15 | 24.910 | 19.036 | -5.874 | [-9.445, -1.964] | 1.000 | ✓ B mejor (no resiste Holm) |
| faithfulness | v5 | 69 | 0.891 | 0.926 | +0.035 | [-0.005, +0.078] | 1.000 | — no se puede afirmar |
| answer_relevancy | v5 | 69 | 0.632 | 0.616 | -0.016 | [-0.044, +0.015] | 1.000 | — no se puede afirmar |
| context_precision | v5 | 69 | 0.834 | 0.818 | -0.016 | [-0.044, +0.010] | 1.000 | — no se puede afirmar |
| context_recall | v5 | 69 | 0.948 | 0.946 | -0.002 | [-0.035, +0.037] | 1.000 | — no se puede afirmar |
| latency_s | v5 | 69 | 18.266 | 16.194 | -2.072 | [-3.192, -1.067] | 0.032 | ✓ B mejor |
| faithfulness | v2+v5 | 84 | 0.860 | 0.901 | +0.041 | [-0.001, +0.084] | 1.000 | — no se puede afirmar |
| answer_relevancy | v2+v5 | 84 | 0.605 | 0.595 | -0.011 | [-0.046, +0.025] | 1.000 | — no se puede afirmar |
| context_precision | v2+v5 | 84 | 0.835 | 0.810 | -0.025 | [-0.056, +0.003] | 1.000 | — no se puede afirmar |
| context_recall | v2+v5 | 84 | 0.941 | 0.935 | -0.006 | [-0.037, +0.029] | 1.000 | — no se puede afirmar |
| latency_s | v2+v5 | 84 | 19.452 | 16.701 | -2.751 | [-3.945, -1.594] | 0.012 | ✓ B mejor |

## Preguntas calificadas por sistema

El filtro dinámico descarta en cada corrida las preguntas sin contexto recuperable, así que
no todos los sistemas se califican sobre las mismas preguntas. Las tablas de arriba solo
comparan las preguntas comunes; los promedios de 2.3 usan todas las de cada sistema.

| Sistema | Dataset | Preguntas distintas calificadas |
|---|---|---|
| Línea base (Corrida 4) | v2 | 15 |
| Línea base (Corrida 4) | v5 | 58 |
| Agentic anterior (Corrida 4) | v2 | 15 |
| Agentic anterior (Corrida 4) | v5 | 58 |
| Agentic robusto (Corrida 4) | v2 | 15 |
| Agentic robusto (Corrida 4) | v5 | 69 |
| Agentic anterior + fix demos (Corrida 6, referencia vigente) | v2 | 15 |
| Agentic anterior + fix demos (Corrida 6, referencia vigente) | v5 | 58 |
| Agentic robusto sin chequeo LLM (Corrida 6) | v2 | 15 |
| Agentic robusto sin chequeo LLM (Corrida 6) | v5 | 69 |
| Agentic anterior, modelos nuevos (E23) | v2 | 15 |
| Agentic anterior, modelos nuevos (E23) | v5 | 58 |
| Agentic robusto, modelos nuevos (E23) | v2 | 15 |
| Agentic robusto, modelos nuevos (E23) | v5 | 69 |

## CSV usados

- base_C4 · `20261019_164855` → v2 (15 preguntas calificadas) · `master:results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_164855.csv`
- base_C4 · `20261019_172957` → v2 (15 preguntas calificadas) · `master:results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_172957.csv`
- base_C4 · `20261019_180954` → v2 (15 preguntas calificadas) · `master:results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_180954.csv`
- base_C4 · `20261019_184925` → v5 (58 preguntas calificadas) · `master:results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_184925.csv`
- base_C4 · `20261019_211034` → v5 (58 preguntas calificadas) · `master:results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_211034.csv`
- base_C4 · `20261019_233005` → v5 (58 preguntas calificadas) · `master:results/1_baseline/ragas_official_mxbai-embed-large-latest___gemma3-4b_20261019_233005.csv`
- anterior_C4 · `20261020_121101` → v2 (15 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_121101.csv`
- anterior_C4 · `20261020_124704` → v2 (15 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_124704.csv`
- anterior_C4 · `20261020_132206` → v2 (15 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_132206.csv`
- anterior_C4 · `20261020_135830` → v5 (58 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_135830.csv`
- anterior_C4 · `20261020_155629` → v5 (58 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_155629.csv`
- anterior_C4 · `20261020_175411` → v5 (58 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_175411.csv`
- robusto_C4 · `20261020_014851` → v2 (15 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_014851.csv`
- robusto_C4 · `20261020_023100` → v2 (15 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_023100.csv`
- robusto_C4 · `20261020_031536` → v2 (15 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_031536.csv`
- robusto_C4 · `20261020_035747` → v5 (69 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_035747.csv`
- robusto_C4 · `20261020_064146` → v5 (69 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_064146.csv`
- robusto_C4 · `20261020_092754` → v5 (69 preguntas calificadas) · `master:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261020_092754.csv`
- anterior_C6 · `20261105_143403` → v2 (15 preguntas calificadas) · `agentic-v1-anterior-kb-nuevo:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261105_143403.csv`
- anterior_C6 · `20261105_152019` → v2 (15 preguntas calificadas) · `agentic-v1-anterior-kb-nuevo:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261105_152019.csv`
- anterior_C6 · `20261105_162542` → v2 (15 preguntas calificadas) · `agentic-v1-anterior-kb-nuevo:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261105_162542.csv`
- anterior_C6 · `20261105_172730` → v5 (58 preguntas calificadas) · `agentic-v1-anterior-kb-nuevo:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261105_172730.csv`
- anterior_C6 · `20261105_205404` → v5 (58 preguntas calificadas) · `agentic-v1-anterior-kb-nuevo:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261105_205404.csv`
- anterior_C6 · `20261106_002059` → v5 (58 preguntas calificadas) · `agentic-v1-anterior-kb-nuevo:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_002059.csv`
- robusto_C6 · `20261106_034411` → v2 (15 preguntas calificadas) · `corrida-6-a2-robusto-formal:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_034411.csv`
- robusto_C6 · `20261106_045413` → v2 (15 preguntas calificadas) · `corrida-6-a2-robusto-formal:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_045413.csv`
- robusto_C6 · `20261106_060140` → v2 (15 preguntas calificadas) · `corrida-6-a2-robusto-formal:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_060140.csv`
- robusto_C6 · `20261106_071218` → v5 (69 preguntas calificadas) · `corrida-6-a2-robusto-formal:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_071218.csv`
- robusto_C6 · `20261106_111602` → v5 (69 preguntas calificadas) · `corrida-6-a2-robusto-formal:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_111602.csv`
- robusto_C6 · `20261106_154055` → v5 (69 preguntas calificadas) · `corrida-6-a2-robusto-formal:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___gemma3-4b_20261106_154055.csv`
- anterior_nuevos · `20261110_060936` → v2 (15 preguntas calificadas) · `agentic-v1-anterior-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_060936.csv`
- anterior_nuevos · `20261110_064429` → v2 (15 preguntas calificadas) · `agentic-v1-anterior-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_064429.csv`
- anterior_nuevos · `20261110_071757` → v2 (15 preguntas calificadas) · `agentic-v1-anterior-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_071757.csv`
- anterior_nuevos · `20261110_075340` → v5 (58 preguntas calificadas) · `agentic-v1-anterior-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_075340.csv`
- anterior_nuevos · `20261110_095227` → v5 (58 preguntas calificadas) · `agentic-v1-anterior-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_095227.csv`
- anterior_nuevos · `20261110_115043` → v5 (58 preguntas calificadas) · `agentic-v1-anterior-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_115043.csv`
- robusto_nuevos · `20261110_134905` → v2 (15 preguntas calificadas) · `agentic-v2-robusto-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_134905.csv`
- robusto_nuevos · `20261110_143021` → v2 (15 preguntas calificadas) · `agentic-v2-robusto-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_143021.csv`
- robusto_nuevos · `20261110_151301` → v2 (15 preguntas calificadas) · `agentic-v2-robusto-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_151301.csv`
- robusto_nuevos · `20261110_155319` → v5 (69 preguntas calificadas) · `agentic-v2-robusto-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_155319.csv`
- robusto_nuevos · `20261110_183431` → v5 (69 preguntas calificadas) · `agentic-v2-robusto-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_183431.csv`
- robusto_nuevos · `20261110_211431` → v5 (69 preguntas calificadas) · `agentic-v2-robusto-modelos-nuevos:results/2_agentic/ragas_official_A1-rapida___mxbai-embed-large-latest___qwen3.5-4b_20261110_211431.csv`

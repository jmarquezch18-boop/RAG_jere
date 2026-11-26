# results/2_comparacion/

Tablas y gráficos que comparan la línea base (`../1_baseline/`) contra el Agentic
RAG (`../2_agentic/`) — Actividad 2.3. Aquí queda la evidencia para elegir la
configuración con mejor balance entre calidad de respuesta y latencia.

## Prueba estadística — bootstrap pareado (2026-11-25)

`tools/prueba_estadistica_bootstrap.py` responde, para cada comparación, si la diferencia
entre dos sistemas es real o puede ser casualidad. No vuelve a correr nada: lee los CSV que
ya existen (también los de otras ramas, con `git show`), tarda ~30 s y usa ~100 MB de RAM.
Resultado: `bootstrap_pareado_20261126_014930.md` (tablas) y el `.csv` con el mismo nombre.

Lectura (v2+v5 juntos, 73-84 preguntas emparejadas; "real" = el IC 95% no toca el 0):

- **Agentic anterior vs. línea base** (Corrida 4 y Corrida 6): la única diferencia real es
  la latencia (−7.0 s y −7.3 s, resiste la corrección de Holm). En calidad no se detecta
  diferencia en ninguna métrica: se puede decir "igual de bueno y más rápido", no "mejor".
- **Agentic robusto vs. línea base:** answer_relevancy baja (−0.055 en Corrida 4, resiste
  Holm; −0.042 en Corrida 6) y ninguna métrica sube. Su ventaja (0 datos inventados) no se
  puede probar con estadística: con 0, 1 o 2 casos no hay prueba que los distinga. Se
  defiende por el mecanismo (el chequeo de fundamentación), no por los números de RAGAS.
- **Robusto vs. anterior:** el robusto es ~10 s más lento (resiste Holm) y baja en
  answer_relevancy (−0.048 / −0.032).
- **Modelos nuevos (E23):** en "anterior" el costo real es answer_relevancy (−0.035, resiste
  Holm), no context_precision (−0.020, no se puede afirmar). La ganancia de latencia solo
  es clara en "robusto" (−2.8 s, resiste Holm). Esto corrige la lectura de E23 en 2.4.
- **v2 (15 preguntas) es muy chico:** casi ninguna diferencia de v2 sola es concluyente.
- **Ojo:** el filtro dinámico hace que en v5 la línea base y el anterior se califiquen
  sobre 58 preguntas y el robusto sobre 69; los promedios de 2.3 no son sobre las mismas
  preguntas. Estas tablas solo comparan las comunes.

## Prueba sin RAG (control) — script listo, falta correrlo

`tools/prueba_sin_rag.py` mide si hace falta el RAG: responde las mismas preguntas (a) sin
ningún documento y (b) con todo `Salud1_fuente.md` pegado en el mensaje (~41 mil
caracteres ≈ 10-12 mil tokens, cabe entero en gemma3:4b y qwen3.5:4b). Usa GPU y tarda:
empezar por v2 con 1 repetición. Instrucciones en el docstring del script.

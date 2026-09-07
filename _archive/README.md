# 📦 ARCHIVO HISTÓRICO

Esta carpeta contiene archivos históricos del proyecto que **NO se utilizan en producción** pero se mantienen para referencia.

---

## 📋 Contenido

### `ragas_v1_experiments/` — Experimentos Históricos RAGAS

Resultados de evaluaciones con **combinaciones antiguas de modelos** (v1):

- `ragas_results_{embed}___{llm}.csv` — Múltiples combinaciones testeadas
- Patrones antiguos de naming (antes de timestamps)
- Modelos y embeddings de versiones previas

**¿Cuándo consultar?**: 
- Comparar resultados con versiones antiguas del sistema
- Análisis histórico de rendimiento

**¿Cuándo IGNORAR?**:
- Decisiones de producción actuales → usar `results/evaluations/` (archivos recientes)

---

### `history_logs/` — Transcripciones de Ejecuciones

- `history.txt`, `history1.txt`, `history2.txt`, `history3.txt` — Logs de output de ejecuciones pasadas
- Capturan estado del sistema en momentos previos

**¿Cuándo consultar?**:
- Debugging de problemas históricos
- Auditoría de cambios

---

### `deprecated_scripts/` — Scripts Obsoletos

#### Datasets Intermedios
- `test_dataset_v3.py`, `test_dataset_v4.py`, `test_dataset_v5.py`
  - Versiones intermedias entre baseline (v2) y expansión actual (v6)
  - Diferente granularidad y cantidad de preguntas
  - **¿Usar?** NO — usar `evaluation/datasets/test_dataset_v2.py` o `v6.py`

#### Generador PDF Simplificado
- `generate_pdf_simple.py`
  - Versión anterior/simplificada de `src/utils/generate_pdf.py`
  - **¿Usar?** NO — usar `src/utils/generate_pdf.py` (versión completa)

#### PDFs de Referencia (Deprecados)
- `db_externos1/` — Carpeta con PDFs de prueba/referencia viejos

---

### `deprecated_scripts/comparacion_modelos_ragas_*.xlsx`

- `comparacion_modelos_ragas_Q15.xlsx` — Análisis con 15 preguntas
- `comparacion_modelos_ragas_Q67.xlsx` — Análisis con 67 preguntas

Estos son análisis puntuales previos. Para análisis actuales, revisar `results/evaluations/`.

---

## 🗑️ Política de Limpieza

- ✅ **Se mantiene por ahora**: Toda esta carpeta (referencia histórica)
- ⏰ **Considerar archivar a mediano plazo**: Si crece >100 MB
- 🚫 **NUNCA borrar sin backup**: Documentación histórica valiosa

---

## 📊 Migración desde `_archive/` a Producción

Si necesitas resurrectar algo de aquí:

1. **Copiar** desde `_archive/`
2. **Actualizar imports** a nuevas rutas (`src/`, `evaluation/`, etc.)
3. **Testar** antes de incluir en `run_all.py`
4. **Documentar** el cambio en commit

---

**Última actualización**: Mayo 29, 2026  
**Razón de creación**: Reorganización del proyecto v2.0

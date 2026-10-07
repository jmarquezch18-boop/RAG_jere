# CSVs de evaluacion NO reproducibles

Movidos aqui el 2026-09-07 durante la limpieza (ver `../../../docs/bitacoras/LIMPIEZA_DE_JUAN.md`).
No se pueden regenerar con el estado actual del repo. Se conservan como historial.

| Archivo | n filas | Motivo |
|---|---|---|
| `ragas_latest_nomic-embed-text-latest___gemma3-4b.csv` | 15 | coleccion de 'nomic-embed-text:latest' no esta en disco (solo existe salud_mxbai_embed_large_latest) |
| `ragas_latest_qwen3-embedding-4b___qwen2.5-14b.csv` | 88 | coleccion de 'qwen3-embedding:4b' no esta en disco (solo existe salud_mxbai_embed_large_latest) |
| `ragas_model_comparison.csv` | 21 | esquema token-overlap muerto (columnas distintas, ~75% celdas vacias) |
| `ragas_official_mxbai-embed-large-latest___gemma3-4b_20260516_184514.csv` | 46 | n=46: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_mxbai-embed-large-latest___gemma3-4b_20260517_104959.csv` | 46 | n=46: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_mxbai-embed-large-latest___gemma3-4b_20260520_174045.csv` | 38 | n=38: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_mxbai-embed-large-latest___qwen3-8b_20260517_151021.csv` | 46 | n=46: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_mxbai-embed-large-latest___qwen3-8b_20260518_190445.csv` | 38 | n=38: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_mxbai-embed-large-latest___qwen3-8b_20260520_013421.csv` | 38 | n=38: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_mxbai-embed-large-latest___qwen3-8b_20260520_145542.csv` | 38 | n=38: su dataset fue borrado (hoy solo existen v2=15 y v5=78->67 tras el filtro dinamico) |
| `ragas_official_nomic-embed-text-latest___gemma3-4b_20260513_211113.csv` | 15 | coleccion de 'nomic-embed-text:latest' no esta en disco (solo existe salud_mxbai_embed_large_latest) |
| `ragas_official_qwen3-embedding-4b___qwen2.5-14b.csv` | 15 | coleccion de 'qwen3-embedding:4b' no esta en disco (solo existe salud_mxbai_embed_large_latest) |
| `ragas_official_qwen3-embedding-4b___qwen2.5-14b_20260429_162100.csv` | 15 | coleccion de 'qwen3-embedding:4b' no esta en disco (solo existe salud_mxbai_embed_large_latest) |
| `ragas_official_qwen3-embedding-4b___qwen2.5-14b_20260429_183511.csv` | 15 | coleccion de 'qwen3-embedding:4b' no esta en disco (solo existe salud_mxbai_embed_large_latest) |
| `ragas_official_qwen3-embedding-4b___qwen2.5-14b_20260512_014854.csv` | 88 | coleccion de 'qwen3-embedding:4b' no esta en disco (solo existe salud_mxbai_embed_large_latest) |

## Si se adopta el "Campo A" (qwen2.5:14b + qwen3-embedding:4b)

Los CSV con tag `qwen3-embedding-4b` volverian a ser reproducibles tras
`python src/core/ingest.py --embed qwen3-embedding:4b`. En ese caso, moverlos
de vuelta a `../` y regenerar la copia `ragas_latest_*`.

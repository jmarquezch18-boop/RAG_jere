# Plan de Trabajo de Grado (versión pública resumida)

> Resumen del Plan General de Trabajo de Grado (formato LP.FT.05.007.001,
> Universidad Nacional de Colombia). Se omiten a propósito datos personales
> (documentos de identidad, teléfonos, correos, firmas): este repositorio es
> público. El documento firmado completo no vive aquí.

- **Modalidad:** práctica de extensión — pasantía, Área de Salud de la Dirección
  de Bienestar Universitario, Sede La Paz.
- **Periodo:** 2026-2S, del 2026-08-24 al 2026-12-12 (16 semanas).
- **Título:** Evaluación comparativa de arquitecturas RAG avanzadas y adelanto de
  procesos para la integración multicanal de un chatbot de salud universitaria
  en la Universidad Nacional de Colombia, Sede La Paz.
- **Continúa el trabajo de:** Herrera Acuña (2026-1s), que construyó el chatbot
  RAG clásico (línea base heredada).

## Los dos frentes

| Frente | Objetivos | Carpetas |
|---|---|---|
| **A. Comparación de arquitecturas RAG** | 1 y 2 | `docs/A_arquitecturas_rag/`, `src/rag/`, `results/` |
| **B. Integración multicanal (WhatsApp)** | 3 | `docs/B_mensajeria/`, `src/channels/` |
| Transversal | 4 (informe final) | `docs/informe_final/` |

## Objetivo general

Evaluar comparativamente arquitecturas RAG avanzadas aplicadas al chatbot de
salud universitaria y adelantar los procesos técnicos, normativos y de diseño
necesarios para su futura integración con canales de mensajería.

## Objetivos específicos y actividades

**Objetivo 1 — Caracterizar el sistema RAG base** (semanas 1–6)
- 1.1 Revisar y documentar código, arquitectura y base de conocimiento heredados (sem. 1–3).
- 1.2 Definir el conjunto de evaluación con respuestas de referencia validadas por la tutora de Bienestar (sem. 2–4).
- 1.3 Ejecutar el sistema base y registrar métricas: fidelidad, relevancia del contexto, latencia y satisfacción en prueba piloto controlada (sem. 4–6).

**Objetivo 2 — Validar nueva(s) arquitectura(s) RAG** (semanas 5–11)
- 2.1 Diseñar la arquitectura multi-agente (recuperación, verificación, síntesis) sobre la base vectorial existente (sem. 5–8).
- 2.2 Implementarla y ejecutar el conjunto de evaluación de la Fase 1 en condiciones equivalentes (sem. 8–10).
- 2.3 Comparar resultados, documentar hallazgos y elegir la configuración con mejor balance calidad/latencia (sem. 9–11).

**Objetivo 3 — Adelantar la integración con mensajería** (semanas 11–15)
- 3.1 Documentar requisitos técnicos, restricciones normativas y privacidad (WhatsApp Business API, alternativas como Telegram) (sem. 11–12).
- 3.2 Prototipo de conexión chatbot ↔ canal, en entorno local o de prueba (sem. 13–14).
- 3.3 Documentar la arquitectura del prototipo y la hoja de ruta de puesta en producción (sem. 12–15).

**Objetivo transversal**
- 4.1 Informe final de pasantía (sem. 1–16).

## Seguimiento

| Informe | Fecha |
|---|---|
| Avance Obj. 1: sistema heredado documentado y conjunto de evaluación definido | 2026-10-02 |
| Avance Obj. 2: implementación y evaluación comparativa | 2026-11-07 |
| Avance Obj. 3 y cierre: prototipo, hoja de ruta e informe final | 2026-12-04 |

## Entregables

1. Informe comparativo de arquitecturas RAG con métricas y análisis.
2. Chatbot con la arquitectura de mejor desempeño identificada.
3. Prototipo de conexión con canal de mensajería en entorno controlado.
4. Hoja de ruta técnica y normativa para la integración institucional.
5. Informe final de pasantía.

## Riesgos principales

- Mayor latencia del Agentic RAG por la coordinación entre agentes (probable) → pocos agentes, modelos ligeros para verificación, documentar el trade-off.
- Restricciones de la API de Meta para contextos de salud (posible) → evaluar Telegram u otros canales; limitar el alcance a un prototipo controlado.
- Dependencia de la documentación del trabajo previo (posible) → canal con el autor anterior e ingeniería inversa del código.

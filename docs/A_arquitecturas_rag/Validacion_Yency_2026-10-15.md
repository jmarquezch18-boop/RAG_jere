# Validación del Área de Salud — contenido y respuestas del chatbot

**Fecha:** 15 de octubre de 2026
**Para:** Yency (Área de Salud / Bienestar)
**De:** Juan (trabajo de grado — chatbot del Área de Salud)

## ¿Qué te pedimos?

Actualizamos el contenido del chatbot con la información que nos compartiste y las capturas
de los afiches (Área Protegida, Positivamente a tu Lado, póliza). Antes de activar estos
cambios, necesitamos tu confirmación de que la información quedó **correcta**.

**Cómo responder:** en cada punto, escribe **OK** si está bien, o la **corrección** si algo
está mal o incompleto. No necesitas saber nada técnico; solo confirmar si la información es
verídica y es la guía oficial que le darías a un estudiante.

---

## Parte 1 — Contenido que incorporamos (confirmar)

**1.1 · Ubicación del Área de Bienestar/Salud.**
Entendimos que el Área se trasladó temporalmente a **Fase 2, piso 3, oficina 531**
(antes estaba en el Bloque 20, oficinas 201/202/203). Actualizamos todas las menciones.
- [ ] OK / Corrección: ____________________
- **Pregunta clave:** ¿*todos* los servicios están en la 531 (medicina general, primera
  escucha, acompañamiento psicológico), o algunos quedaron en oficinas distintas?
  ____________________

**1.2 · Línea Vital.**
La dejamos como **servicio de la Gobernación del Cesar (territorio), no de la Sede**, al
número **310 566 82 34**, 24 horas.
- [ ] OK / Corrección: ____________________

**1.3 · Póliza — opción de salud mental.**
Agregamos que, además de la cobertura de accidentes, la póliza tiene una **opción de salud
mental: #533 Opción 4**.
- [ ] OK / Corrección: ____________________

**1.4 · Positivamente a tu Lado (pasos de acceso).**
Incorporamos el paso a paso de las capturas: ingresar a **positivamente.positiva.gov.co**,
usuario **"Generación Positiva"**, clave = **primeros 6 dígitos del documento**, módulo
**"Orientación y Acompañamiento Psicológico"**, permisos de cámara/micrófono/audio,
"Ir a mi consulta", aceptar consentimiento, y esperar turno en la fila virtual.
- [ ] OK / Corrección: ____________________

**1.5 · Área Protegida.**
Se activa al **320 524 11 08**, 24 horas, con el Hospital El Socorro E.S.E. San Diego.
- [ ] OK / Corrección: ____________________

---

## Parte 2 — Respuestas del chatbot que necesitan tu visto bueno

Estas son preguntas de prueba con la **respuesta correcta** que le enseñaremos al chatbot.
Confirma si la respuesta es la guía oficial adecuada.

### 2.1 · Accidente fuera del campus (Q13)

**Pregunta del estudiante:** "¿Qué pasa si tengo un accidente fuera del campus y necesito
ayuda médica?"

**Respuesta propuesta:** "La póliza de seguro de accidentes estudiantiles cubre accidentes
dentro o fuera de la universidad en todo el territorio nacional, 24 horas al día. Para
activarla, llama desde tu celular al **#533 Opción 5** (Tigo, Movistar, ETB o Claro) o a la
línea gratuita nacional **018000111170**. Para más información escribe a
salud_delapaz@unal.edu.co."

- [ ] OK / Corrección: ____________________
- **Pregunta clave:** ¿deberíamos añadir "acude a tu EPS o a urgencias para la atención
  médica inmediata"? ____________________

### 2.2 · Opción de salud mental de la póliza (Q79 — pregunta nueva)

**Pregunta del estudiante:** "Tengo la póliza estudiantil y estoy pasando por un momento
difícil emocionalmente, ¿la póliza tiene alguna opción para salud mental?"

**Respuesta propuesta:** "Sí. Además de la cobertura de accidentes, la póliza cuenta con una
opción de apoyo en salud mental: llama desde tu celular al **#533 y selecciona la Opción 4**.
Como alternativa gratuita en el territorio también está la Línea Vital al 310 566 82 34."

- [ ] OK / Corrección: ____________________

### 2.3 · Acceso a Positivamente a tu Lado (Q80 — pregunta nueva)

**Pregunta del estudiante:** "¿Cómo ingreso a Positivamente a tu Lado para recibir
orientación psicológica?"

**Respuesta propuesta:** "Ingresa a positivamente.positiva.gov.co y selecciona el tipo de
usuario 'Generación Positiva'. Escribe tu número de documento y, como clave, los primeros 6
dígitos de tu documento. Luego selecciona el módulo 'Orientación y Acompañamiento
Psicológico', activa los permisos de cámara, micrófono y audio, haz clic en 'Ir a mi
consulta', acepta el consentimiento informado y espera tu turno en la fila virtual."

- [ ] OK / Corrección: ____________________

---

## Parte 3 — Punto abierto sobre el documento base

**3.1 · Unificación de "Excusa médica" e "Incapacidad médica".**
En el documento fuente teníamos dos secciones casi idénticas (excusa médica e incapacidad
médica) que repetían lo mismo. Las unimos en una sola sección
("Convalidación de excusas e incapacidades médicas") para que el chatbot no se confunda.
El contenido (no expide sino convalida; soporte previo de EPS/urgencias/particular; 30 días
para presentar; 5 días hábiles para convalidar; requisitos a–g) se conservó íntegro.
- [ ] OK, se puede unir / Deben seguir separadas porque: ____________________

---

## Parte 4 — Respuestas aplicadas (registro interno, 2026-10-18)

Resumen de lo que respondió Yency y lo que se hizo con cada punto.

| Punto | Respuesta de Yency | Qué se aplicó |
|---|---|---|
| 1.1 Ubicación | Atención en salud en Fase 2, Bloque 3, piso 3. Primera Escucha es del Área de Acompañamiento Integral (no de Salud), en el salón de Bienestar; preguntar por la profesional a cargo. | Ubicación corregida a Fase 2, Bloque 3, piso 3 en el KB y 10 respuestas de evaluación. Primera Escucha reclasificada como Acompañamiento Integral. **El nombre de la profesional NO se incluyó** (repo público). |
| 1.2 Póliza Opción 4 (salud mental) | OK | Sin cambios (ya estaba). |
| 1.3 Positivamente a tu Lado | OK | Sin cambios. |
| 1.4 Área Protegida | OK + "solo funciona dentro del campus" | Agregada la nota de que solo aplica dentro del campus. |
| Línea Vital | No la marcó | Se dejó como estaba (ya coincidía con su feedback previo: servicio del territorio). |
| 2.1 Q13 (accidente fuera) | Escribió "Opción 4"; y: si es vital, ir a urgencias primero y luego reportar a la póliza. | Agregado el condicional de urgencias. **Se mantuvo Opción 5** para accidentes: el "Opción 4" contradecía el afiche original y su propia confirmación de que Opción 4 = salud mental (tratado como lapsus). |
| 2.2 Q79 (opción 4) | OK | Sin cambios. |
| 2.3 Q80 (Positivamente) | OK | Sin cambios. |
| 3.1 Unir Excusa+Incapacidad | No la marcó | Se mantuvo la unión (no objetó; no se perdió contenido). |

**Pendiente real:** nada bloqueante. Si se quiere, re-confirmar con Yency solo dos cosas:
el número de opción de la póliza de accidentes (5 vs 4) y la unión Excusa+Incapacidad.

---

_Al recibir tus respuestas, aplicamos las correcciones y actualizamos el chatbot._

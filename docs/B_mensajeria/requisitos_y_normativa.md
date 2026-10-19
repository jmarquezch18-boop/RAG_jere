# Actividad 3.1 — Requisitos técnicos, normativa y privacidad

_Borrador 2026-10-19. Entregable del Objetivo 3. Repo público: sin datos personales._

> **Aviso:** la sección normativa es un resumen de trabajo con fines del TDG, **no es un
> concepto jurídico**. Antes de cualquier puesta en producción debe revisarse con la oficina
> jurídica de la UNAL y la Dirección de Bienestar. Verificar siempre contra la documentación
> oficial vigente (Meta, Telegram, SIC), que cambia con frecuencia.

## 1. Alcance

Documentar qué se necesita —técnica y legalmente— para conectar el chatbot de salud a un
canal de mensajería, comparando **WhatsApp Business API**, **Telegram** y **Google Chat**
(este último es el que se prototipó, ver `../../src/channels/google_chat/`). El entregable es
un análisis para decidir con fundamento, no una integración en producción.

## 2. Requisitos técnicos por canal

### 2.1 WhatsApp Business Platform (Meta)

- **Cuenta y verificación:** cuenta de Meta Business + verificación del negocio (Business
  Verification). Implica una **entidad jurídica responsable** (aquí tendría que ser la UNAL,
  no una persona natural).
- **API:** *Cloud API* (alojada por Meta, recomendada hoy) vs *On-Premise* (en desaparición).
- **Número telefónico dedicado:** no puede tener una cuenta de WhatsApp normal activa; registro
  y aprobación del **nombre para mostrar** (display name).
- **Webhooks:** endpoint **HTTPS público** para recibir mensajes; tokens de acceso.
- **Plantillas de mensaje (HSM):** los mensajes **iniciados por el negocio** fuera de la ventana
  de servicio requieren plantillas **pre-aprobadas** por Meta.
- **Ventana de servicio de 24 h:** se puede responder libremente (mensajes de sesión) dentro de
  las 24 h desde el último mensaje del usuario; fuera de esa ventana, solo plantillas.
- **Límites y precios:** límites escalonados de mensajería y **cobro por conversación**.
- **Complejidad:** alta (verificación de negocio, número dedicado, plantillas, costos).

### 2.2 Telegram (Bot API)

- **Creación:** un bot vía **BotFather**, que entrega un **token**. Sin verificación de negocio.
- **Recepción:** webhook HTTPS **o** long-polling (más simple para pruebas).
- **Sin** plantillas pre-aprobadas ni ventana de 24 h; **gratis**.
- **Complejidad:** baja. Útil para prototipar rápido. Contra: menor adopción institucional y
  gobernanza que un canal del ecosistema de la universidad.

### 2.3 Google Chat (lo prototipado)

- **Requiere Google Workspace** (la UNAL lo tiene). App de Chat dentro del dominio institucional.
- **Autenticación:** por *impersonation* con credenciales ADC (la organización bloquea crear
  claves JSON de cuenta de servicio). **Hallazgo del prototipo:** la impersonation **solo
  funciona con una cuenta del dominio** de la organización (con cuenta personal externa, Google
  la bloquea). Proyecto usado: `chatbot-salud-prototipo-unal`.
- **Visibilidad/compartición:** con cuenta de Workspace se puede configurar la visibilidad; con
  cuenta personal, la app de Chat solo la usa el dueño.
- **Ventaja clave:** los datos quedan **dentro del ecosistema institucional** (dominio UNAL).

### 2.4 Comparativa

| Criterio | WhatsApp Business | Telegram | Google Chat (Workspace) |
|---|---|---|---|
| Fricción de montaje | Alta | Baja | Media |
| Costo | Por conversación | Gratis | Incluido en Workspace |
| Verificación/entidad | Sí (negocio) | No | Dominio institucional |
| Restricciones de envío | Plantillas + ventana 24 h | Ninguna | Dentro del dominio |
| **Ubicación de los datos** | Meta (exterior) | Telegram (exterior) | **Ecosistema UNAL** |
| Adopción entre estudiantes | Muy alta | Media | Media (institucional) |

## 3. Normativa y privacidad (Colombia)

### 3.1 Marco aplicable
- **Ley 1581 de 2012** (régimen general de protección de datos personales) y su reglamentación
  (**Decreto 1377 de 2013**, compilado en el **Decreto 1074 de 2015**).
- Autoridad de control: **Superintendencia de Industria y Comercio (SIC)**.
- Política institucional de tratamiento de datos de la **UNAL** (referenciar la vigente).

### 3.2 Dato de salud = dato sensible
Los datos de salud son **datos sensibles** (art. 5, Ley 1581). Su tratamiento está, por regla
general, **prohibido**, salvo excepciones —entre ellas la **autorización previa, expresa e
informada** del titular, con finalidad legítima—. Esto exige garantías reforzadas: minimizar
qué se recolecta, cifrar, restringir accesos y no conservar más de lo necesario.

### 3.3 Principios (deben cumplirse)
Finalidad, libertad, veracidad/calidad, transparencia, acceso y circulación restringida,
seguridad y confidencialidad.

### 3.4 Derechos del titular (habeas data)
Conocer, actualizar y rectificar sus datos; solicitar prueba de la autorización; ser informado
del uso; revocar la autorización y solicitar la supresión; acceder gratuitamente a sus datos.

### 3.5 Autorización / consentimiento informado
Antes de tratar datos debe obtenerse autorización **informada** (qué datos, para qué, quién
los trata, derechos y canal para ejercerlos). En un chatbot, esto implica un mensaje de
consentimiento al inicio de la conversación y un aviso de privacidad accesible.

### 3.6 Responsable vs Encargado, y transferencia internacional
- La **UNAL** sería el **Responsable** del tratamiento; el proveedor del canal (**Meta** o
  **Telegram**) actuaría como **Encargado**.
- Meta y Telegram **procesan datos en el exterior** → hay **transferencia/transmisión
  internacional de datos**, que la Ley 1581 condiciona (p. ej. país con nivel adecuado de
  protección, o autorización del titular / cláusulas). Es uno de los puntos más delicados para
  datos de salud.
- Google Chat en el Workspace institucional **mantiene los datos dentro del ecosistema de la
  UNAL**, reduciendo esa exposición.

### 3.7 Obligaciones operativas
- **Registro Nacional de Bases de Datos (RNBD)** ante la SIC si se constituye una base de datos.
- **Minimización:** definir explícitamente **qué se guarda y qué NO**. Recomendación: no
  almacenar contenido de salud identificable; logs **anonimizados**/agregados para depuración y
  métricas; retención mínima.
- Medidas de seguridad y gestión de incidentes.

## 4. Gobernanza institucional (a resolver)
- **Titular del número/cuenta:** debe ser **institucional** (UNAL / Bienestar), no una persona
  natural.
- **Quién autoriza** el canal: Dirección de Bienestar + aval jurídico UNAL.
- Responsable de operar, mantener y atender los derechos de los titulares.

## 5. Recomendación (y justificación del pivote de canal)

Dado que (a) se tratan **datos de salud = sensibles** y (b) WhatsApp/Telegram implican
**transferencia internacional** hacia un encargado externo, el canal que **minimiza la
superficie de riesgo** es **Google Chat dentro del Workspace institucional**: mantiene los
datos en el ecosistema de la UNAL y se apoya en la gobernanza ya existente del dominio. Por eso
el prototipo (3.2) se construyó sobre Google Chat.

WhatsApp y Telegram quedan **documentados como opciones evaluadas**, con sus requisitos y
riesgos, para fidelidad al plan original y por si en el futuro se decide un canal de mayor
alcance (WhatsApp tiene la mayor adopción entre estudiantes) asumiendo los controles legales
correspondientes.

## 6. Acciones pendientes
- [ ] Verificar la política de tratamiento de datos vigente de la UNAL y citarla.
- [ ] Confirmar con jurídica la viabilidad de la transferencia internacional para datos de salud.
- [ ] Definir el aviso de privacidad y el texto de consentimiento del chatbot.
- [ ] Definir la política de retención/minimización (qué se loguea y por cuánto tiempo).
- [ ] Decidir formalmente, con la Dirección, el canal institucional y su titular.

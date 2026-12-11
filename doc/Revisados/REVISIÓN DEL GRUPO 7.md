# Acta de Revisión Técnica Formal (RTF) — Proyecto App Salud / SaludOS

**Objeto de la revisión:** Historias de Usuario (`HU C.12`, `HU C.15`, `HU FG.46`, `H5`, `H6`, `H9`, `H36`, `H37`, `H40`) y cuestiones técnicas, funcionales y metodológicas planteadas sobre el sistema.
**Marco de referencia:** Criterios **INVEST** y marco metodológico **Scrum**.

---

## 1. Resumen Ejecutivo

La revisión de las Historias de Usuario y de los aspectos funcionales y técnicos recogidos en el documento identifica **9 defectos y hallazgos** (2 incumplimientos explícitos de los criterios INVEST y de los principios de Scrum, junto con 7 cuestiones funcionales y técnicas pendientes de justificación, aclaración o evidencia verificable), además de **2 preguntas aparte** sobre gestión de historias y accesibilidad de alarmas.

---

## 2. Defectos y Hallazgos Detectados (9)

### [D1] Estimación desproporcionada respecto al riesgo e impacto arquitectónico (`H5` y `H9` frente a `H6`)

**Alcance:** Historias de Usuario `H5` (Persistencia de la información), `H9` (Copias de seguridad periódicas) y `H6` (Sonar alarma en navegador).
**Criterio:** Criterio INVEST.
**Evidencia:** `H5` (que implica diseñar todo el esquema relacional y garantizar integridad transaccional) y `H9` (copias de seguridad periódicas con rotación automática y restauración segura sin caída de servicio) están estimadas como `MEDIANO` y `PEQUEÑO` respectivamente, aunque técnicamente ambas tienen mayor riesgo e impacto arquitectónico que `H6`, catalogada como `GRANDE`.

### [D2] Decisiones de arquitectura, despliegue y diseño gráfico redactadas como Historias de Usuario (`H36`, `H37` y `H40`)

**Alcance:** Historias de Usuario `H36` (Base de datos en la nube), `H37` (Aplicación instalable) y `H40` (Nombre y logo de la aplicación).
**Criterio:** Criterio INVEST y marco Scrum.
**Evidencia:** Aunque `H36` y `H37` están redactadas con la plantilla *«Como usuario...»*, describen hitos técnicos de infraestructura que en Scrum deben gestionarse como habilitadores arquitectónicos y no como historias de usuario independientes. Además, `H40` es una tarea de diseño gráfico y no una historia de usuario que aporte comportamiento funcional al sistema.

### [D3] Cierre de `HU C.12` sin soporte para repetición de alarmas por intervalos horarios

**Alcance:** Historia de Usuario `HU C.12` (Repetición de alarmas).
**Evidencia:** La repetición de alarmas mediante intervalos horarios no se contempla en las opciones de configuración analizadas; en las pruebas realizadas no permite establecer una alarma (por ejemplo, para beber agua) que se repita cada dos horas.
**Acción solicitada:** Justificar el cierre de la `HU C.12` bajo estas condiciones.

### [D4] Cálculo de adherencia a la medicación en `HU C.15` ante fallos de alarma

**Alcance:** Historia de Usuario `HU C.15` (Adherencia a la medicación).
**Evidencia:** El cálculo de adherencia de un medicamento no toma en cuenta las alarmas que no sonaron, cuando un error en el disparo de la alarma provocaría que no se confirmase un medicamento.
**Acción solicitada:** Revisar y justificar por qué se ha implementado así el cálculo de adherencia.

### [D5] Disponibilidad exclusiva de gráficas de medicación para el supervisor en `HU C.15`

**Alcance:** Historia de Usuario `HU C.15` (Gráficas de medicación).
**Evidencia:** Las gráficas de medicación están disponibles exclusivamente para el supervisor, mientras que la `HU C.15` contempla tanto al usuario como al supervisor.
**Acción solicitada:** Justificar por qué las gráficas están restringidas únicamente al supervisor.

### [D6] Comportamiento de las alarmas ante cambios de zona horaria y cambio estacional

**Alcance:** Módulo de gestión horaria de alarmas.
**Evidencia:** No consta cómo se comportan las alarmas ante cambios de zona horaria (por ejemplo, si la paciente está de viaje) ni ante los cambios de horario de verano e invierno.
**Acción solicitada:** Verificar el comportamiento de las alarmas ante cambios de huso horario y horario de verano/invierno.

### [D7] Falta de mecanismo para rectificar confirmaciones accidentales en `HU FG.46` y SOS

**Alcance:** Historia de Usuario `HU FG.46` (Check-in diario) y flujo de confirmación de SOS.
**Evidencia:** No se contempla cómo proceder ante una confirmación accidental o incorrecta del check-in diario (`HU FG.46`) ni en el caso de que el supervisor confirmase sin querer el SOS del paciente.
**Acción solicitada:** Evaluar la posibilidad de rectificar confirmaciones accidentales o incorrectas.

### [D8] Ausencia de evidencias sobre notificaciones push de emergencia con la aplicación cerrada

**Alcance:** Sistema de notificaciones push de emergencia.
**Evidencia:** Se cuestiona si las notificaciones push de emergencia funcionan realmente cuando la aplicación está cerrada.
**Acción solicitada:** Aportar evidencias que acrediten el funcionamiento de las notificaciones push de emergencia con la aplicación cerrada.

### [D9] Falta de definición sobre disponibilidad del servidor, recuperación ante fallos y funcionamiento sin internet

**Alcance:** Arquitectura de servidor, tolerancia a fallos y modo sin conexión ante emergencias.
**Evidencia:** No están clarificados los requisitos de disponibilidad del servidor, los mecanismos de recuperación ante fallos ni si la aplicación funciona sin internet ante una emergencia.
**Acción solicitada:** Clarificar los requisitos de disponibilidad, recuperación ante fallos y funcionamiento sin conexión en emergencias.

---

## 3. Preguntas aparte

**Criterio de finalización de Historias de Usuario:** ¿Cómo se comprueba cuándo una historia de usuario se termina y se puede empezar otra?

**Personalización de alarmas, activación por voz y discapacidad audiovisual:** Para el uso de la alarma, ¿existe la posibilidad de cambiar el tono o el sonido, o de configurarla en vibración? ¿Puede identificar la voz para activar la alerta gritando *«socorro»* o *«SOS»* en lugar de pulsar un botón? En caso negativo, ¿cómo se plantea abordar el uso por parte de personas con discapacidades audiovisuales que no puedan apretar el botón o no escuchen la alarma de emergencia?

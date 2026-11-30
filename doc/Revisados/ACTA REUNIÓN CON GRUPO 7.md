# Acta de la reunión de Revisión Técnica Formal (RTF)

| Campo | Contenido |
|---|---|
| **Proyecto revisado** | SaludOS (aplicación destinada al cuidado de personas mayores y dependientes) |
| **Producto revisado** | Historias de usuario (HU), criterios de aceptación, metodología Scrum, riesgos, pruebas y adecuación de las funcionalidades, contrastado con el repositorio (`https://github.com/acueva03/PROYECTO-APP-SALUD`, consulta del 28/11/2026) |
| **Fecha de la reunión** | 29/11/2026 |
| **Informe de partida** | `Acta_revision_tecnica_SaludOS_v2` — Ingeniería del Software \| Revisión entre equipos (10 puntos tratados en reunión y 5 observaciones pendientes de contraste del repositorio) |
| **Reglas aplicadas** | Dejar constancia de la revisión técnica periódica de SaludOS, evaluando las HU, los criterios de aceptación, la metodología Scrum, los riesgos, las pruebas y la adecuación de las funcionalidades, recogiendo observaciones, respuestas y actuaciones propuestas. |

---

## 1. Asistentes y roles

| Grupo | Nombre | Rol en la reunión |
|---|---|---|
| Grupo revisor | Min Guan | Revisor |
| Grupo revisor | Ouyang Zhou Zhou | Revisor |
| Grupo revisado | Laura Ávila | Revisado |
| Grupo revisado | Javier Monfort | Revisado |
| Grupo revisado | Sofía Puebla | Revisado |

---

## 2. Agenda (fijada antes de la reunión y respetada)

1. Objetivo y alcance de la revisión técnica periódica y valoración de la metodología Scrum.
2. Exposición de las observaciones por el grupo revisor sobre historias de usuario, criterios de aceptación, pruebas y riesgos (puntos 3.1 a 3.10 y observaciones pendientes de contraste del repositorio).
3. Respuesta del grupo revisado ante cada observación y definición del seguimiento.
4. Acciones de mejora, decisión final y cierre.

---

## 3. Desarrollo de la reunión

### 3.1 Exposición del producto por el grupo revisado

El equipo documenta los roles de Product Owner y Scrum Master, organiza el desarrollo en sprints de dos semanas y declara realizar los eventos de Scrum. Dispone de historias de usuario, pruebas automatizadas, integración continua (CI) y una lista de pruebas manuales. Ha identificado riesgos y aplicado medidas de mitigación. Durante la revisión mostró receptividad ante las observaciones y explicó su definición de terminado. Como aspectos mejorables, se recomienda mejorar la trazabilidad entre planificación, HU, criterios de aceptación y pruebas; justificar las estimaciones según la complejidad; documentar las revisiones de código, el seguimiento de riesgos residuales y las acciones de retrospectiva; verificar la aplicación efectiva de la Definition of Done y aportar evidencias de las pruebas críticas.

---

## 4. Pegas del grupo revisor y respuesta del grupo revisado

> Se resumen los asuntos tratados durante la sesión, las aclaraciones aportadas por el equipo de desarrollo de SaludOS y el seguimiento propuesto para cada punto, así como las observaciones pendientes de contraste procedentes de la revisión previa del repositorio.

### 4.1 Pegas y observaciones tratadas en la reunión

| ID | Pega resumida | Respuesta del grupo revisado | Acción |
|---|---|---|---|
| **3.1 (HU C.12)** | **Repetición de alarmas:** durante la prueba se observó que no era posible configurar un recordatorio de beber agua cada dos horas, mediante la implementación de alarmas reiteradas cada hora, pese al ejemplo incluido en la HU. | Se admitió que solo se contemplan alarmas de una sola vez, diarias y por días de la semana, y que los intervalos arbitrarios no están implementados. | Pendiente de definir el alcance: implementar intervalos personalizados antes del cierre o cambiar las condiciones de aceptación de la HU 12. |
| **3.2 (HU C.15)** | **Adherencia a la medicación:** se cuestionó que las alarmas que no suenan no se incluyan en el cálculo de adherencia, lo que puede sobreestimar el cumplimiento. | El equipo explicó que esas alarmas se muestran al supervisor como incidencias separadas y reconoció que deberían poder computarse como tomas incumplidas. | El equipo revisado toma apuntes para el cambio de esta medida para que se pueda integrar en el cálculo de la adherencia. |
| **3.3 (HU C.15)** | **Acceso a las gráficas:** la historia contempla al paciente y al supervisor, mientras que las gráficas agregadas solo están disponibles para este último. | Se justificó la decisión por la finalidad de supervisión de las gráficas; el paciente puede consultar sus alarmas y confirmar las tomas. | Aclaración aportada. Se recomienda ajustar la HU y sus criterios al alcance acordado, o ampliar el acceso si el requisito se mantiene. |
| **3.4 (HU E.28)** | **Cambios horarios y viajes:** se planteó el comportamiento de las alarmas al viajar a otras zonas horarias y durante los cambios de hora de verano e invierno. | El equipo indicó que utiliza la zona horaria de Madrid, compara el reloj del dispositivo con el servidor y advierte de diferencias importantes. Manifestó que los cambios horarios están contemplados y propuso pruebas adicionales. | De momento no hay problemas. Se incluye añadir pruebas de cambios horarios y viajes en el plan de mejora. |
| **3.5 (HU FG.46)** | **Rectificación del check-in y acciones accidentales:** se preguntó por la posibilidad de corregir una confirmación accidental; en el intercambio también se mencionó la atención involuntaria de un SOS por un supervisor. | Se aclaró que el check-in y el SOS son acciones diferentes y que el check-in no dispone de mecanismo de deshacer. Se propuso corregirlo antes de la hora límite o dejar constancia de la modificación en el historial. | Pendiente de definir la rectificación del check-in. Se aclaró que SOS y check-in son acciones diferentes, pero queda pendiente definir específicamente qué ocurre ante una activación accidental del SOS. |
| **3.6 (HU FG.39)** | **Notificaciones push con la aplicación cerrada:** se solicitaron evidencias del funcionamiento de las alertas de emergencia con la aplicación del supervisor cerrada. | El equipo indicó que la funcionalidad depende de Firebase y afirmó haber realizado pruebas satisfactorias en un móvil real. Se comprometió a incorporar evidencias al repositorio. | Pendiente de incorporar evidencias al repositorio y documentarlas. |
| **3.7 (HU FG.36)** | **Disponibilidad y funcionamiento sin conexión:** se preguntó si es posible solicitar ayuda cuando no hay conexión y cómo responde el sistema a las caídas del servidor. | Se explicó que existe una pantalla de contingencia con opción de llamar al 112, pero que el SOS remoto necesita conexión y un servidor disponible. | Pendiente de documentar las funciones sin conexión, la disponibilidad del servicio y el comportamiento ante reinicios o suspensión temporal del servidor. |
| **3.8 (INVEST)** | **Criterio INVEST, estimaciones y clasificación del backlog:** se cuestionaron las estimaciones de H5 (persistencia, mediana) y H9 (respaldos, pequeña) frente a H6 (alarma en navegador, grande), así como el carácter funcional de H36, H37 y H40. | El equipo aceptó revisar INVEST y separar las historias funcionales de tareas internas de arquitectura, despliegue, respaldos, diseño y configuración Android. | Separar historias funcionales y tareas técnicas; revisar la justificación de estimaciones. |
| **3.9 (DoD)** | **Definition of Done y criterios de aceptación:** se preguntó por el procedimiento utilizado para considerar una HU terminada y pasar a otra. | El equipo indicó que exige cumplir los criterios de aceptación, realizar las pruebas correspondientes, superar la revisión de código y la integración continua (CI), efectuar pruebas manuales en móvil, cámara, notificaciones o accesibilidad cuando proceda y actualizar la documentación. | Criterio declarado. Se recomienda verificar su aplicación mediante la trazabilidad entre HU, criterios, pruebas y resultados de cada entrega. |
| **3.10 (Accesibilidad)** | **Alarmas, sonidos y accesibilidad:** se consultó sobre tonos personalizados, vibración y activación del SOS mediante voz para usuarios con dificultades sensoriales o motoras. | El equipo confirmó que actualmente se utiliza el sonido de la aplicación y la lectura accesible, sin configuración completa de tonos, vibración avanzada ni activación por palabra de voz. Consideró necesario estudiar falsos positivos, privacidad y accesibilidad antes de incorporar esta última. | Mejora futura. El botón visible se mantiene como mecanismo principal; se recomienda evaluar alternativas accesibles sin reducir su seguridad. De momento no ofrecen customización de las alarmas. |

### 4.2 Observaciones pendientes de contraste (revisión previa del repositorio)

| ID | Pega resumida | Respuesta del grupo revisado | Acción |
|---|---|---|---|
| **Obs-1** | Confirmación del SOS sin garantía de recepción y posibles fallos de reintento de notificaciones. | Sin respuesta específica durante la reunión (asunto procedente de la revisión previa del repositorio). | Realizar más pruebas en todos los dispositivos para comprobar recepción y reintentos. |
| **Obs-2** | Alarmas con pantalla bloqueada o aplicación cerrada (HU FG.38 abierta en la consulta del 28/11/2026). | Sin respuesta específica durante la reunión (asunto procedente de la revisión previa del repositorio). | Realizar más pruebas en todos los dispositivos con pantalla bloqueada y aplicación cerrada. |
| **Obs-3** | Respaldos automáticos de PostgreSQL, recuperación y persistencia de los datos. | Sin respuesta específica durante la reunión (asunto procedente de la revisión previa del repositorio). | Verificar y probar respaldos automáticos, recuperación y persistencia de datos. |
| **Obs-4** | Discrepancias entre el registro y la HU D.20; restauración de alarmas por supervisores. | Sin respuesta específica durante la reunión (asunto procedente de la revisión previa del repositorio). | Revisar coherencia entre registro, HU D.20 y restauración de alarmas por supervisores. |
| **Obs-5** | Trazabilidad de las historias creadas tras su implementación, revisión de código, evidencias de pruebas manuales y seguimiento de riesgos y retrospectivas. | Sin respuesta específica durante la reunión (asunto procedente de la revisión previa del repositorio). | Documentar trazabilidad, revisiones de código, evidencias de pruebas manuales y seguimiento de riesgos y retrospectivas. |

---

## 5. Lista de acciones acordadas

| Acción | Responsable | Estado |
|---|---|---|
| Aclarar los criterios de aceptación de C.12 y C.15 y revisar la definición de adherencia. | Equipo de Desarrollo | Abierto |
| Añadir pruebas de cambios horarios y viajes; definir la corrección del check-in y qué ocurre ante una activación accidental del SOS. | Equipo de Desarrollo (| Abierto |
| Documentar disponibilidad, contingencias sin conexión y evidencias de notificaciones push. | Equipo de Desarrollo | Abierto |
| Separar historias funcionales y tareas técnicas; revisar la justificación de estimaciones y la aplicación de la Definition of Done. | Equipo de Desarrollo | Abierto |
| Conservar como propuestas futuras los tonos, la vibración y el SOS por voz, sujetos a evaluación de accesibilidad y seguridad. | Equipo de Desarrollo | Abierto |
| Verificar y probar en todos los dispositivos las observaciones pendientes del repositorio (recepción/reintentos SOS, HU FG.38, respaldos PostgreSQL, discrepancias HU D.20/restauración de alarmas, trazabilidad y evidencias). | Equipo de Desarrollo | Abierto |

---

## 6. Informe sumario

| Campo | Contenido |
|---|---|
| **Proyecto, grupo revisado y versión** | SaludOS — Grupo revisado: Laura Ávila, Javier Monfort y Sofía Puebla — Repositorio `https://github.com/acueva03/PROYECTO-APP-SALUD` (consulta del 28/11/2026) |
| **Qué se revisó** | Historias de usuario (HU), criterios de aceptación, metodología Scrum, riesgos, pruebas, adecuación de las funcionalidades y revisión previa del repositorio |
| **Fecha** | Reunión: 29/11/2026 · Redacción del acta: 30/11/2026 |
| **Qué se descubrió** | 10 áreas evaluadas en la reunión (HU C.12, C.15, E.28, FG.46, FG.39, FG.36, criterio INVEST, Definition of Done y alarmas/accesibilidad) y 5 observaciones pendientes de contraste procedentes del repositorio (reintentos SOS, HU FG.38, respaldos PostgreSQL, HU D.20 y trazabilidad) |
| **Respuesta del grupo revisado** | Actitud receptiva y favorable a la mejora continua; acepta revisar el cálculo de adherencia, separar historias funcionales de tareas técnicas (INVEST), aportar evidencias de push en GitHub y documentar contingencias sin conexión, quedando pendientes definiciones sobre intervalos de alarmas, rectificación del check-in y activación accidental del SOS |
| **Conclusiones y decisión** | **Se acepta con cambios** |
| **Seguimiento** | Verificar el cumplimiento de las acciones propuestas en la siguiente revisión periódica para garantizar el desarrollo óptimo de la aplicación |

---

## 7. Decisión final

La revisión pone de manifiesto una base de desarrollo organizada, con mecanismos de calidad y una actitud favorable a la mejora continua. Los principales aspectos a reforzar son la precisión de las historias de usuario, la validez de la métrica de adherencia y las evidencias de las funcionalidades críticas. Se acuerda:

- [x] **Se acepta con cambios:** continuar el desarrollo con cambios y verificar su cumplimiento en la siguiente revisión periódica.
- [ ] Se acepta sin cambios.
- [ ] Se rechaza (nueva RTF tras corregir).

---

## 8. Registro de revisión (firmas)

| Asistente | Grupo | Rol | Conformidad con la decisión |
|---|---|---|---|
| Min Guan | Grupo revisor | Revisor | Acepta |
| Ouyang Zhou Zhou | Grupo revisor | Revisor | Acepta |
| Laura Ávila | Grupo revisado | Revisado | Acepta |
| Javier Monfort | Grupo revisado | Revisado | Acepta |
| Sofía Puebla | Grupo revisado | Revisado | Acepta |

**¿Se acepta la revisión?** Sí, con los cambios expuestos

**FIRMADO:** Grupo revisor

*Acta redactada por el grupo revisor. Fecha de la reunión: 29/11/2026 · Fecha de redacción: 30/11/2026.*

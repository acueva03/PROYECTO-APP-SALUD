# Acta de la reunión de Revisión Técnica Formal (RTF)
 
| Campo | Contenido |
|---|---|
| **Proyecto revisado** | App Salud / SaludOS |
| **Producto revisado** | Documentación de la Wiki (Historias de Usuario, Plan RSGR, Análisis de Riesgos, Sprints 0–4, DoD, Pruebas), contrastada con el repositorio (último commit revisado: 26/11/2026) |
| **Fecha de la reunión** | 27/11/2026 |
| **Informe de partida** | `ACTA_RTF_APP_SALUD.md` (enviado por el grupo revisor con 2 días de antelación): 5 defectos críticos, 10 mayores y 1 menor |
| **Reglas aplicadas** | Se revisa el producto, no al productor. Los problemas se enuncian y se justifican brevemente, pero no se resuelven en la reunión.|
 
---
 
## 1. Asistentes y roles
 
| Grupo | Nombre | Rol en la reunión |
|---|---|---|
| Grupo revisor | Naoufal Kebli | Revisor |
| Grupo revisor | Pablo Palacios | Revisor |
| Grupo revisado (App Salud) | Andrés Cuevas | Revisado |
| Grupo revisado (App Salud) | Alberto Vilches | Revisado |
 
---
 
## 2. Agenda (fijada antes de la reunión y respetada)
 
1. Exposición breve del producto revisado por el grupo revisado.
2. Exposición de las pegas por el grupo revisor, por orden (críticos → mayores → menor).
3. Posición del grupo revisado ante cada pega: **aceptada**, **aceptada con matiz** o **justificada**.
4. Decisión final y firmas.
---
 
## 3. Desarrollo de la reunión
 
### 3.1 Exposición del producto por el grupo revisado
 
Se resume en 5 minutos el estado del proyecto. El equipo trabaja con Scrum en sprints de 2 semanas. La Wiki recoge las Historias de Usuario, el Análisis de Riesgos (matriz SQAS-SEI), el Plan RSGR (Reducción, Supervisión, Gestión), la Definición de Terminado, los documentos de cada sprint y la documentación de pruebas. El **Sprint 4 sigue en curso** en la fecha de la reunión. El grupo revisado recuerda que la Wiki refleja el estado en el momento de la última actualización y no el de cada commit.
 
---
 
## 4. Pegas del grupo revisor y posición del grupo revisado
 
Leyenda de severidad: **G** = grave (10 puntos) · **M** = moderado (3) · **L** = leve (1).

Leyenda de posición: ✅ Aceptada · 🟡 Aceptada con matiz (se justifica parte) · 🔵 Justificada (se explica, con mejora igualmente anotada).
 
> Esta reunión se centra en la **gestión del proyecto y la documentación de la Wiki**. Los hallazgos que dependen sobre todo del código (C1, C3, M1) se aceptan y se derivan al backlog técnico sin debatirlos aquí.
 
### 4.1 Defectos críticos (G)
 
| ID | Pega resumida | Posición | Respuesta del grupo revisado | Acción |
|---|---|---|---|---|
| **C1** | Mensaje de SOS «Tu supervisor ha sido notificado» sin acuse real; contingencias RSGR 3.30 y 3.42 dependen del panel web abierto; correo 3.4.3 sin implementar. | ✅ | Se acepta. El mensaje es más optimista de lo que el sistema puede garantizar. Matiz de diseño: devolver `200` sin renotificar cuando ya hay una alerta activa (HU 24) evita avisos duplicados, pero se acepta que debe existir un escalado. En la Wiki, la contingencia de RSGR 3.30.3 y 3.42.3 no puede apoyarse solo en el panel abierto. | **A-02:** reformular RSGR 3.30.3 y 3.42.3 y HU 3/24/39 distinguiendo *registrado en servidor / notificación entregada / atendido*. **A-03 (código, backlog):** cambiar el texto de la interfaz. |
| **C2** | Sprint 4 sin Review ni Retrospectiva; DoD «Versión 4» inexistente; HU 38 pendiente pero citada como entregada; HU 45 `[COMPLETADA]` sin implementar. | 🔵 / ✅ | **Justificado en parte:** el Sprint 4 está en curso, por lo que Review, Retrospectiva y DoD v4 aún no pueden existir (se redactan al cierre). **Aceptado:** la Wiki no debe afirmar como entregado lo que solo está planificado (alarmas nativas con pantalla bloqueada, HU 38) y el estado `[COMPLETADA]` de HU 45 no estaba verificado. Es un fallo de veracidad del incremento. | **A-04:** reescribir `Sprint-4.md` distinguiendo *planificado / en curso / entregado*. **A-05:** verificar HU 45 y retirar `[COMPLETADA]` si no hay evidencia. **A-06:** completar Review, Retrospectiva y DoD v4 antes de cerrar el sprint. **A-07:** prueba en móvil Android real para HU 38 (si no se logra, queda `[PENDIENTE]` y se documenta). |
| **C3** | Avisos de tomas y check-in marcados como enviados con 0 dispositivos. | ✅ | Se acepta íntegramente (es un defecto de código). La causa es que `marcar_avisado` se ejecuta sin comprobar el resultado del envío. | **A-08 (código, backlog):** marcar como avisado solo si el envío > 0 y añadir test. |
| **C4** | Ambigüedad «sin confirmar» frente a «medicación olvidada» en HU 14, 15, 29, 30, 32, 44. | ✅ | Se acepta. La UI y el panel ya usan «Sin confirmar»; el lenguaje de «olvido» es herencia de la redacción del Sprint 0. El riesgo clínico de inducir a una doble toma es real. | **A-09:** unificar el vocabulario en todas las HU y criterios de aceptación. Definir en HU 15 la fórmula y el denominador de adherencia. |
| **C5** | HU 26 reserva al paciente sus alarmas, pero RSGR 3.14.3 y `restaurar_alarma` permiten al supervisor restaurar una alarma borrada. | 🟡 | **Matiz:** la restauración por el supervisor nace del riesgo 3.14 (borrado accidental, sobre todo en personas mayores), no de un descuido. **Se acepta la contradicción:** la HU 26 dice «nadie más» y la excepción no está escrita. Ambas piezas deben decir lo mismo. | **A-10:** el equipo de desarrollo decide la política (excepción explícita en HU 26 con aviso al paciente, o restauración solo con confirmación del paciente) y se actualizan HU 26, HU 42 y RSGR 3.14.3. |
 
### 4.2 Defectos mayores (M)
 
| ID | Pega resumida | Posición | Respuesta del grupo revisado | Acción |
|---|---|---|---|---|
| **M1** | El cuerpo del push incluye el título (medicamento o dosis), contra RSGR 3.33.1. | ✅ | Se acepta. El propio plan de trabajo del sprint indica evitar información médica en notificaciones. | **A-11 (código, backlog):** texto genérico y test. |
| **M2** | `Pruebas-Automáticas.md` documenta 131 tests y el repo tiene 229; referencia `3.26` errónea; mezcla caja blanca y negra; faltan tests de rendimiento, concurrencia y JS; checklist manual fuera de la Wiki. | 🟡 | **Aceptado:** la página está desfasada por el ritmo de tests del Sprint 4 y hay errores de referencia y clasificación. **Matiz:** la checklist manual vive en `doc/PRUEBAS_MANUALES.md`; se enlazará desde la Wiki. | **A-12:** sincronizar la página al cierre del Sprint 4, corregir `3.26`→`3.27` y la clasificación, y enlazar la checklist manual. **A-13:** registrar tests de latencia, concurrencia y JS. |
| **M3** | HU 9 `[COMPLETADA]` y PostgreSQL en producción, pero `backup_bd.py` solo copia SQLite y RSGR 3.44 sigue pendiente. | ✅ | Se acepta. HU 9 está completada en cuanto a base de datos en la nube, pero la copia de seguridad de PostgreSQL es una tarea planificada que aún no está cerrada. | **A-14:** marcar HU 9 como «parcial» hasta tener `backup_pg.py` y una restauración ensayada. Se refleja en RSGR 3.44. |
| **M4** | Los IDs de HU de `Sprint-1..3.md` no coinciden con `Historias-de-Usuario.md`; Sprint 4 ejecuta HU fuera de su backlog y abandona 33–35 sin justificar. | ✅ | Se acepta. Hubo una renumeración de historias que no se propagó a los documentos de sprint. | **A-15:** tabla de equivalencia de IDs en la Wiki y justificación del aplazamiento de HU 33–35 en `Sprint-4.md`. |
| **M5** | 45 de 65 riesgos en el Plan RSGR (69,2 %) invocando Pareto; 4 cruces SQAS-SEI erróneos (R03, R08, R22, R35); falta escala objetiva; duplicados; R10 subestimado. | 🟡 | **Matiz:** en una aplicación de salud el equipo decidió tratar todo riesgo H o IN, y la propia guía de revisión exige que no quede ningún IN/H sin tratar. Por eso el 20 % no se cumple de forma literal. **Se aceptan:** los cruces erróneos, los duplicados, la escala objetiva y el aviso de que el Pareto estaba mal invocado. | **A-16:** corregir los 4 cruces (contrastando con la tabla de la asignatura) y reevaluar R10. **A-17:** agrupar duplicados (R03/R24/R47, R12/R23, R15/R28, R04/R37, R18/R31). **A-18:** añadir una escala objetiva de probabilidad y destacar el top 10 de exposición, justificando que el resto de H/IN se mantiene por criterio sanitario. |
| **M6** | Medidas mal ubicadas entre Reducción/Supervisión/Gestión; supervisión sin métricas; contingencias erróneas (3.2, 3.5, 3.22, 3.10); errata `3.2.3`. | ✅ | Se acepta. Varias entradas se redactaron deprisa para cumplir la plantilla. | **A-19:** revisar punto por punto el Plan RSGR: cada medida en su fase, con señal observable, umbral y responsable en Supervisión. |
| **M7** | RGPD: faltan bases jurídicas (art. 6 y 9.2), retención y derechos; la 3.5.3 y 3.23.3 confunden aviso a la AEPD (72 h) con aviso a los afectados. | ✅ | Se acepta. El RGPD no se trató con la profundidad que merecen los datos de salud. | **A-21:** ampliar R39/R61 y RSGR 3.33/3.43 con bases jurídicas, retención y procedimiento de derechos; separar en el protocolo de brechas la comunicación a la autoridad y a los afectados. |
| **M8** | RSGR 3.24 aplaza fallos graves de accesibilidad; sesiones con usuarios mayores (3.10) pendientes. | 🟡 | **Matiz:** el aplazamiento pretendía cubrir fallos no bloqueantes. **Se acepta** que un fallo que impida usar el SOS no puede aplazarse. Las sesiones con usuarios mayores estaban planificadas y siguen pendientes. | **A-22:** reescribir 3.24 (fallo que bloquee el SOS = se corrige en el mismo sprint). **A-23:** fijar fecha de las sesiones con mayores y medir éxito sin ayuda, tiempo y errores. |
| **M9** | HU con dependencias, épicas no pequeñas, detalles de implementación en criterios, roles genéricos, criterios ambiguos, prioridad de HU 44 y falta de MVP. | 🟡 | **Matiz:** las historias son de Sprint 0, anteriores a la revisión INVEST, que está asignada a este sprint (`doc/historias_usuario.md`). Algunas dependencias son inherentes (el SOS depende de la vinculación) y se prefiere **documentarlas** a eliminarlas. **Se acepta** el resto: roles específicos, partir épicas, quitar `localStorage`, `Chart.js`, `Firebase/FCM` y `Cronjob` de los criterios, y definir el MVP. | **A-24:** reescribir HU 15, 23, 27, 34, 36, 37 y las de rol genérico (5, 11, 17, 20, 45). **A-25:** tabla de dependencias entre HU y definición del MVP. **A-26:** el Product Owner reconsidera la prioridad de HU 44 frente a 46/47. |
| **M10** | Sprint-1 dice «cuatro» y enumera cinco y devuelve HU 11 y 17 sin estar en Planning; Sprints 3/4 prohíben ramas frente a RSGR 3.39.1 (PRs); Review duplica Retrospectiva; la Wiki dice APP SALUD y el código SaludOS. | ✅ | Se acepta. **Ramas:** en el Sprint 3 se usaron ramas, causaron problemas y se pasó a prohibirlas, pero el Plan RSGR 3.39.1 quedó con el flujo anterior. **Nombre:** el cambio a SaludOS se decidió en este sprint y la Wiki aún no se ha actualizado. | **A-27:** corregir Sprint-1. **A-28:** fijar una política única de ramas y alinear Sprints 3/4 con RSGR 3.39.1. **A-29:** separar Review de Retrospectiva en los sprints. **A-30:** renombrar a SaludOS en toda la Wiki. |
 
### 4.3 Defecto menor (L)
 
| ID | Pega resumida | Posición | Respuesta del grupo revisado | Acción |
|---|---|---|---|---|
| **m1** | Enlaces rotos en la Wiki (`Definicion-de-Terminado` sin tilde; enlaces `Plan-RSGR-(...)` con paréntesis sin escapar). | ✅ | Se acepta. Es una corrección inmediata. | **A-31:** corregir los 7 enlaces. |
 
---
 
## 5. Lista de acciones acordadas
 
> Las fechas son propuestas del grupo revisado para la verificación posterior. Cada punto lo comprobará el jefe de revisión.
 
| Acción | Responsable | Estado |
|---|---|---|
| A-04, A-05, A-06, A-07 (cierre y veracidad del Sprint 4) | Equipo de Desarrollo | Abierto |
| A-02, A-03, A-08, A-11 (SOS, avisos y push) | Equipo de Desarrollo | Abierto |
| A-09, A-10, A-15, A-24, A-25, A-26 (Historias de Usuario) | Equipo de Desarrollo | Abierto |
| A-12, A-13 (Pruebas-Automáticas) | Equipo de Desarrollo | Abierto |
| A-14 (backup PostgreSQL) | Equipo de Desarrollo | Abierto |
| A-16 a A-21, A-22, A-23 (riesgos y RGPD) | Equipo de Desarrollo | Abierto |
| A-27 a A-31 (coherencia de sprints, nombre y enlaces) | Equipo de Desarrollo | Abierto |
 
---
 
## 6. Informe sumario
 
| Campo | Contenido |
|---|---|
| **Proyecto, grupo revisado y versión** | App Salud / SaludOS — Grupo revisado: 2 — Wiki y commit 26/11 |
| **Qué se revisó** | Documentación de la Wiki contrastada con el repositorio |
| **Fecha** | 27/11/2026 |
| **Qué se descubrió** | 16 problemas: 5 graves, 10 moderados y 1 leve. Índice de errores ponderado: 5×10 + 10×3 + 1×1 = **81**. Áreas problemáticas: veracidad del Sprint 4, gestión de riesgos (Pareto, RSGR, RGPD), trazabilidad e INVEST de las historias |
| **Posición del grupo revisado** | 10 aceptadas íntegramente y 6 aceptadas con matiz o justificadas en parte (C2, C5, M2, M5, M8, M9); ninguna rechazada |
| **Conclusiones y decisión** | **Se acepta con cambios**|
| **Seguimiento** | Se realizará un seguimiento por parte de los revisores para evaluar la evolución de las medidas propuestas|
 
---
 
## 7. Decisión final
 
Los hallazgos son corregibles sin rehacer el producto y se fija una lista de acciones. Se acuerda:
 
- [x] **Se acepta con cambios:** se corrige sin nueva RTF y los revisores comprueban cada punto.
- [ ] Se acepta sin cambios.
- [ ] Se rechaza (nueva RTF tras corregir).

---
 
## 8. Registro de revisión (firmas)
 
| Asistente | Grupo | Rol | Conformidad con la decisión |
|---|---|---|---|
| Naoufal Kebli | Grupo 8 | Revisor | Acepta |
| Pablo Palacios | Grupo 8 | Revisor | Acepta |
| Andrés Cuevas | Grupo 2 (App Salud) | Revisado | Acepta |
| Alberto Vilches | Grupo 2 (App Salud) | Revisado | Acepta |
 
**¿Se acepta la revisión?** Sí, con los cambios expuestos
 
*Acta redactada durante la reunión por el grupo revisor. Fecha: 27/11/2026.*
 
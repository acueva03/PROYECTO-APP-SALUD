> **INGENIERÍA DEL SOFTWARE I (UCM) · REVISIÓN TÉCNICA FORMAL**

# Acta de Revisión Técnica Formal (RTF)
**Proyecto MotorFlow — Grupo Taller**

---

## 1. Datos generales de la sesión

| Campo | Detalle |
| :--- | :--- |
| **Proyecto / Repositorio** | MotorFlow — https://github.com/Alvaro1331/Proyecto-IS1 (wiki revisada a 24/11/2026) |
| **Asignatura** | Ingeniería del Software I — Universidad Complutense de Madrid (UCM) |
| **Fecha y hora de la sesión** | 27/11/2026; 10:00 am |
| **Dictamen** | Aceptado con cambios (informe técnico de referencia: 33 problemas — 7 graves, 24 moderados y 2 leves) |
| **Equipo revisor** | Sofía Puebla, Laura Avila y Javier Monfort |
| **Equipo revisado** | Grupo Taller: Marta Barbero Fuentes, Marcos Arévalo Garrido, Nicolás Rodríguez Torrevejano, Marcos Martín Clemente y Álvaro Sánchez Camacho |

## 2. Índice

1. Datos generales de la sesión
2. Índice
3. Introducción y objeto de la revisión
4. Aspectos positivos detectados
5. Problemas comentados y respuesta del equipo revisado
6. Dictamen y compromisos de mejora
7. Conclusión y conformidad

## 3. Introducción y objeto de la revisión

En esta acta recogemos lo que se habló en la reunión de la Revisión Técnica Formal (RTF) del proyecto MotorFlow. La idea era comentar con el equipo los fallos más graves que encontramos en nuestra revisión, que nos explicaran por qué habían pasado y ponernos de acuerdo en qué tienen que corregir antes de la entrega final.

Para la revisión nos centramos en la Wiki del repositorio: historias de usuario, gestión de riesgos, estimación y métricas, y planificación. Lo comparamos todo con el Checklist, la página de Pruebas Unitarias y la documentación de los Sprints 1 a 4. No hemos revisado el código ni el tablero de GitHub Projects.

## 4. Aspectos positivos detectados

Antes de entrar con los fallos, les comentamos las cosas que nos parecieron que estaban bien hechas:

- **La aplicación funciona y está desplegada:** la tienen subida en Azure y tienen 58 pruebas unitarias pasando, así que se nota que hay bastante trabajo detrás.
- **Historias de usuario bien trabajadas:** justifican INVEST en cada historia y tienen muchos criterios de aceptación (201 en total), casi todos en formato «Si…, entonces…».
- **Plan de riesgos completo:** tienen 34 riesgos valorados con probabilidad × consecuencia, y para los más importantes explican cómo reducirlos, supervisarlos y gestionarlos.
- **Retrospectivas sinceras:** en las retrospectivas reconocen sus propios fallos (la planificación del Sprint 4, el TDD, el uso de Git) y se ve que han ido mejorando de un sprint a otro.

## 5. Problemas comentados y respuesta del equipo revisado

1. **Estado de las historias contradictorio (HU-01, grave):** Les dijimos que en la página de Historias de Usuario aparecían como «Sin iniciar» historias (#58–#61, #67) que ya tenían pruebas (de la 54 a la 58), y que el Checklist daba una lista distinta de historias pendientes. Al mirarlo juntos en la reunión vimos que el estado estaba bien y que el fallo había sido nuestro al revisarlo, así que este punto se quita.
2. **Contadores distintos entre HU y Checklist; épica #14 contada como Done (HU-03):** Les enseñamos que el número de historias no cuadraba (41 en una página y 40 en la otra), y lo mismo con el reparto por prioridad y tamaño. Nos explicaron que era porque les faltaba añadir la épica #14 al Checklist y que lo van a corregir.
3. **Historias duplicadas en el Product Backlog (HU-11, grave):** Les comentamos que las HU #2 y #30 hacen lo mismo, y que pasa algo parecido con la #4 y la #36. Con la #2 y la #30 reconocieron que es un error y que no tienen excusa, así que lo van a cambiar. Con la #4 y la #36 nos explicaron que sí hay una pequeña diferencia porque se usan en contextos distintos, y al final estuvimos de acuerdo en que son válidas.
4. **Riesgo de seguridad infravalorado (RG-01, grave):** Les dijimos que el riesgo R24 está puesto como improbable cuando la aplicación ya está desplegada en Azure y la propia HU #65 dice que no hay control de acceso en el servidor. Se defendieron diciendo que la aplicación todavía no está funcionando como tal, pero Laura les explicó que aun así un cliente podría entrar como administrador y cambiar datos privados. Nos dijeron que en un solo sprint no les daba tiempo a montar el servidor y además arreglar la seguridad, y que lo van a solucionar en este sprint. Quedamos en que ahora mismo está mal, pero que cuando implementen esa historia el riesgo quedará cubierto.
5. **Sin estimación en horas o puntos ni velocidad (EM-01, grave):** Les comentamos que las tallas están en días aproximados, sin horas, puntos ni velocidad, y que las estimaciones no se parecían a lo que luego pasaba. Nos dijeron que fue porque acababan de empezar con Scrum y todavía no sabían calcular bien los tiempos. También nos aclararon que cuando ponen «días» se refieren a tardes de trabajo, porque les resultaba más cómodo calcularlo así.
6. **Pruebas de RBAC que dan falsa seguridad y sin tests de integración (EM-08, grave):** Les explicamos que las pruebas del control de acceso por roles llaman a los servicios con repositorios simulados y no prueban los controladores REST. Como esto ya es tema de código y el código no entraba en la revisión, decidimos no tratarlo en la reunión.
7. **Sprint 4 sin Sprint Backlog trazable ni objetivo medible (PL-01, grave):** Les comentamos que el plan del Sprint 4 solo enlaza una historia (#3) y que el objetivo no se puede medir. Nos dijeron que ya se habían dado cuenta ellos mismos y que lo tienen en cuenta para corregirlo.
8. **Carga imposible en el Sprint 2 y ruptura de la cadencia de Scrum (PL-07, grave):** Les dijimos que, según su propia escala, las 16 historias que hicieron en el Sprint 2 equivalen a entre 36 y 48 días-persona, cuando el sprint era de dos semanas. Nos dieron la misma explicación que en el punto 5: al principio no sabían estimar con Scrum y los «días» en realidad son tardes.

## 6. Dictamen y compromisos de mejora

**Dictamen de la RTF:** Aceptado con cambios. De los siete fallos graves del informe, quitamos el HU-01 porque el error fue nuestro, y el EM-08 no lo tratamos porque es de código. Para darlo por aprobado del todo tienen que hacer los cambios de esta tabla:

| Área | Compromiso acordado |
| :--- | :--- |
| **Historias de Usuario** | Juntar las HU #2 y #30 en una sola (o quitar una) y cambiarlo también en el Product Backlog, el Checklist y la documentación del Sprint 2. Explicar en la Wiki qué diferencia hay entre la #4 y la #36 para que se entienda por qué son historias distintas. |
| **Identificadores y contadores** | Añadir la épica #14 al Checklist y hacer que los totales (historias, estados, prioridades y tamaños) coincidan con la página de Historias de Usuario, dejando claro que la épica no cuenta como historia Done. |
| **Gestión de riesgos** | Meter la HU #65 (control de acceso en el servidor) en este sprint, con una persona responsable y una fecha. Volver a valorar el R24 teniendo en cuenta que la aplicación ya está desplegada, ponerlo entre los riesgos importantes hasta que la #65 esté hecha y añadir un riesgo sobre los datos personales guardados en la nube. |
| **Estimación y métricas** | Poner en la escala de tallas que un «día» es una tarde de trabajo y cuántas horas son más o menos. Ajustar las tallas con lo que ya han aprendido y apuntar en cada sprint lo que planificaron y lo que les costó de verdad, para poder sacar una velocidad. |
| **Planificación** | Rehacer el plan del Sprint 4 con un Sprint Backlog donde se vean las historias e issues enlazados y un objetivo que se pueda medir. Revisar la carga del Sprint 2 con la nueva unidad de estimación y hacer que todos los sprints duren lo mismo. |

## 7. Conclusión y conformidad

La reunión fue bien y nos sirvió para entender de dónde venían los fallos que encontramos, e incluso para quitar uno que al final no lo era. El proyecto MotorFlow tiene una buena base, tanto técnica como de documentación, pero les falta quitar las historias duplicadas, cuadrar los contadores, gestionar bien el riesgo de seguridad y ajustar mejor las estimaciones. Cuando hagan estos cambios, el repositorio debería estar listo para aprobarse.

**Conformidad:** Los dos equipos, el revisado (Grupo Taller) y el revisor, estamos de acuerdo con esta acta a 27/11/2026.

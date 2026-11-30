# Acta de la reunión de Revisión Técnica Formal (RTF)

## Proyecto Shelfie — Grupo 2

## 1. Ficha de la reunión

| Campo | Detalle |
|---|---|
| **Proyecto revisado** | Shelfie (documentación de la Wiki del repositorio del grupo) |
| **Asignatura** | Ingeniería del Software I, Universidad Complutense de Madrid |
| **Fecha** | 30/11/2026 |
| **Documento de partida** | `REVISIÓN_GRUPO_2.md`, informe de revisión del 22/11/2026 |
| **Resultado** | Se acepta con cambios. El informe recogía 32 problemas: 5 graves, 25 moderados y 2 leves (índice de errores ponderado: 5×10 + 25×3 + 2×1 = 127) |
| **Grupo revisor (Grupo 1)** | Andrés Cuevas y Alberto Vilches |
| **Grupo revisado (Grupo 2, Shelfie)** | Paula Martínez, Beatriz de Arriba e Iyán Díaz|

## 2. Contenido

1. Ficha de la reunión
2. Contenido
3. Motivo y alcance de la reunión
4. Lo que está bien resuelto
5. Pegas planteadas y postura del grupo revisado
6. Decisión y acuerdos de corrección
7. Valoración final y conformidad
8. Registro de revisión (firmas)

## 3. Motivo y alcance de la reunión

Esta acta deja constancia de la sesión de revisión técnica formal celebrada entre el Grupo 1 (revisor) y el Grupo 2 (revisado) sobre el proyecto Shelfie. El Grupo 1 había enviado antes su informe. En la sesión se expusieron las pegas por orden de gravedad, el grupo revisado dio su opinión sobre cada una y se fijaron las correcciones que se exigen antes de continuar con el Sprint 4.

El producto revisado fue la documentación de la Wiki, en cuatro bloques: historias de usuario, gestión de riesgos, estimación y métricas, y planificación. Para valorarla se cruzó con el backlog, con los planes, reviews y retrospectivas de los sprints 1 a 3, con el plan del Sprint 4 y con los daily registrados. Las pegas se enunciaron y se justificaron, pero no se resolvieron durante la reunión. Se evaluó el documento y no a las personas que lo escribieron.

**Resumen del informe de partida:**

| Bloque | Graves | Moderados | Leves | Total |
|---|---|---|---|---|
| A. Historias de usuario (HU) | 2 | 12 | 1 | 15 |
| B. Gestión de riesgos (RG) | 1 | 4 | 1 | 6 |
| C. Estimación y métricas (EM) | 1 | 4 | 0 | 5 |
| D. Planificación (PL) | 1 | 5 | 0 | 6 |
| **Total** | **5** | **25** | **2** | **32** |

*(El informe original mencionaba 33 problemas en un apartado y 16 historias en el bloque A. Las tablas suman 32 y 15, que son las cifras usadas aquí.)*

## 4. Lo que está bien resuelto

Siguiendo la recomendación de equilibrar las críticas, el grupo revisor empezó señalando los puntos fuertes del trabajo:

- **Proyecto sólido en lo esencial.** Existen entregas reales y pruebas. Los fallos detectados afectan a la documentación, a la estimación y a la planificación, y se pueden corregir sin rehacer nada del producto.
- **Capacidad de autocrítica.** Las retrospectivas admiten errores propios. La del Sprint 3 afirma que un problema que se repite exige un plan concreto y no solo anotarlo.
- **Seguimiento continuo.** Los 16 daily registrados permiten reconstruir qué se hizo y cuándo. También se han realizado pruebas de rendimiento con Lighthouse.
- **Backlog extenso.** La tabla final reúne 59 historias organizadas por épicas, con tamaño, prioridad y criterios de aceptación.
- **Riesgos con estructura.** Cada riesgo tiene valoración numérica y medidas de supervisión y gestión, y los más importantes se vigilan en los daily.
- **Mejoras reales en el buscador.** Se redujeron las consultas, se limitó a 50 el número de resultados y se añadió una espera de 250 ms.

## 5. Pegas planteadas y postura del grupo revisado

### 5.1 Problemas graves (5)

1. **Tamaño y prioridad incoherentes entre las historias y la tabla final (HU-01).** En `Backlog.md`, 35 de las 59 historias de la tabla no coinciden con su propio texto (23 en tamaño y 25 en prioridad). Por ejemplo, la 8.1 es «alta» en el texto y «Baja» en la tabla, la 11.1 es «grande» y figura como «Pequeño», y las 4.6 y 4.7 faltan en la tabla y tienen una prioridad «media-alta» que la escala no contempla. Además, H8.2 y H8.3 son «alta» y no se planifican, mientras que H1.10, H1.11 y H3.3 son «baja» en la tabla y entran en el Sprint 4. El grupo revisado lo acepta. Explica que el backlog fue cambiando durante el proyecto, que solo actualizó el tamaño en el criterio INVEST y que se olvidó de la tabla.
2. **Un mismo ID para historias distintas (HU-02).** El backlog y los sprint planning usan el mismo identificador para historias diferentes: H3.2 es «Perfil de usuario» en el Sprint 2 y «Filmografía/Bibliografía» en el Sprint 3, y H2.4 es «Obras similares» en unos sitios y «Autocompletado» en otros. Además, H1.12 y H1.13 son una sola historia en el Sprint 2, y H6.2, H11.1, H2.9, H4.2, H4.4 y H4.5 tienen criterios distintos según el documento. El grupo revisado reconoce que pueden existir esas discrepancias, porque durante el proyecto añadió y eliminó criterios en el backlog y los planning quedaron sin actualizar.
3. **Riesgos críticos materializados sin medidas efectivas (RG-01).** R1, R4 y R7 se valoran como críticos y los dos primeros ya se habían materializado. En R7, un miembro estuvo sin portátil en los sprints 2 y 3 y la retrospectiva admite que seguían sin plan de contingencia. Aun así, el Sprint 4 le asigna H1.3, H8.1 y el diseño sin alternativa. En R1, la medida «ajustar la carga a la capacidad real» no se refleja en ese sprint. El grupo revisado acepta ambos puntos y comenta que no imaginaba que el problema de R7 se alargaría tanto.
4. **Ausencia de estimación cuantitativa del esfuerzo (EM-01).** La Wiki solo usa tallas cualitativas, de muy pequeño a muy grande. No hay horas, personas-día ni puntos, ni valor esperado (optimista, probable y pesimista), ni productividad, de modo que no se pueden calcular el esfuerzo, la duración ni la capacidad de cada sprint. El grupo revisado lo acepta.
5. **Sprint 4 sobredimensionado (PL-01).** Se planifican 14 historias (11 listadas más H2.4, H3.3 y H1.3) y la mejora visual, y se declaran 12 como terminadas. El Sprint 3 cerró 7 de 10 con una persona sin poder programar. Además, la Persona 1 recibe H1.8, H1.10 y H1.11, la Persona 3 solo H2.4 y H3.3, y el plan no indica capacidad por persona ni colchón. El grupo revisado lo acepta.

### 5.2 Problemas moderados: historias de usuario

6. **Historias solapadas (HU-03).** Se repasaron los siete casos uno por uno.
   - **1.6 y 5.4.** El grupo revisado explica que la 5.4 amplía la 1.6: la primera trata de crear listas y la segunda de configurarlas como públicas o privadas. Los revisores aceptan la explicación y recomiendan dejarla escrita en cada historia.
   - **2.5 y 10.1.** La 2.5 recomienda obras según los gustos en la página principal, sin preguntar. La 10.1 permite pedir recomendaciones consultando. Se acepta la explicación.
   - **9.1 y 9.3.** El grupo revisado coincide con la pega. Las separó para distinguir insignias por defecto, con objetivos predeterminados, de logros personales, con objetivos definidos por el usuario.
   - **1.2, 11.1 y 11.2.** Según el grupo revisado, la 1.2 pertenece al producto mínimo viable, la 11.1 describe la interfaz general y la 11.2 concreta cómo se muestran los datos de la ficha. La 11.2 tenía menos prioridad y encajaba en la épica de aspecto. Se acepta la explicación.
   - **3.1 y 3.2.** El grupo revisado coincide con la pega. La 3.2 se añadió más tarde y no se advirtió el solapamiento.
   - **5.2, 7.3 y 7.4.** No son iguales: en la 5.2 el usuario recibe avisos cuando alguien interactúa con su perfil y, en las historias del bloque 7, uno de los criterios es que el otro perfil sea notificado. Se acepta la explicación.
   - **1.10, 10.5 y 10.8.** La 1.10 y la 10.5 pueden fusionarse. La 10.8 se mantiene aparte porque es un resumen mensual de la actividad y no un análisis completo de las últimas acciones. Se acepta este último punto.
7. **Estados, ficha técnica, progreso y estadísticas (HU-04, HU-05, HU-06 y HU-07).** Los estados de una obra no están definidos (faltan «en curso» y «abandonado»). La ficha de la 1.2 no concreta campos por tipo de obra. El progreso no muestra cuánto falta y sus criterios han ido cambiando. Las estadísticas (1.10) solo cubren libros y películas y la exportación (1.11) no fija formato ni contenido. El grupo revisado acepta los cuatro puntos. Sobre los estados, cuenta que cambió el criterio al implementar y no actualizó el backlog. Sobre el progreso, admite que el problema nace de no tener definidos los campos de la ficha.
8. **Criterios de búsqueda y recomendación no verificables (HU-08).** Expresiones como «resultados relevantes» (2.2), «criterios de similitud» (2.4), «se consideran mis valoraciones» (2.5) y «tendencias del momento» (2.7) no permiten diseñar una prueba. El grupo revisado acepta la pega en la 2.2, la 2.5 y la 2.7. En la 2.4 reconoce que la similitud no se define, pero sostiene que el catálogo es lo bastante amplio para que «al menos 5» resultados sea alcanzable. Los revisores aceptan este argumento y recomiendan indicar qué ocurre si hay menos de cinco.
9. **Criterios contradictorios entre historias relacionadas (HU-09).** El grupo revisado discrepa en los dos puntos. Respecto a la 2.6 y la 1.6, explica que la 1.6 se hizo primero y que el criterio de mostrar una descripción en las listas se incorporó después en la 2.6, por lo que no ve contradicción. Respecto a la 3.2, aclara que, además de todas las obras del creador ordenadas por año, existe un apartado con las tres más relevantes. Sí acepta que hay que definir qué significa «más relevantes». Los revisores aceptan la explicación y recomiendan reflejar el campo descripción también en la 1.6.
10. **Gestión de cuenta incompleta (HU-10).** La 6.1 no define contraseña ni nombre de usuario, el criterio 4 de la 6.2 remite a una «configuración elegida» inexistente, la 6.3 menciona una caducidad sin valor, el cierre de sesión no tiene historia (aunque el daily del 25/10 muestra que se implementó) y la 4.7 no aclara qué ocurre con reseñas, comentarios y listas públicas al borrar la cuenta. El grupo revisado acepta lo relativo a sesión, caducidad, cierre de sesión y borrado. En la 6.1 considera innecesario explicar qué es un nombre de usuario o una contraseña. Los revisores precisan que lo que se pedía eran reglas verificables, como una longitud mínima y la unicidad del usuario, y no definir los conceptos.
11. **Modelo social y de privacidad confuso (HU-11).** La 5.3 depende de la 7.2, la 7.1 introduce «seguir» sin explicar cómo conviven ambas relaciones, la 7.2 habla de «contenido restringido» sin concretarlo y la 7.5 comparte «listas públicas» pero menciona «usuarios autorizados». El grupo revisado acepta la necesidad de un modelo único y la pega de la 7.2. Para la 5.4 explica que es el usuario quien decide si comparte sus listas (perfil público o solo amigos) o las mantiene privadas. Para la 7.5 defiende que se puede preservar la privacidad sin limitar la libertad de compartir, porque cada lista solo es accesible a quienes el usuario autoriza. Los revisores aceptan estos argumentos siempre que quede escrito que la visibilidad se decide lista por lista.
12. **Roles, moderación y asistente inteligente (HU-12 y HU-13).** Existen los roles de autor, moderador y administrador sin historias de asignación de roles ni de gestión de reportes. Los criterios del asistente (10.3, 10.6 y 10.7) no son medibles y no contemplan consultas ambiguas ni sin resultados. El grupo revisado acepta ambos puntos.
13. **Historias demasiado grandes (HU-14).** La tabla marca como «muy grandes» las historias 2.1, 2.5, 10.1, 10.3, 10.4, 10.6 y 10.9. En 1.2, 1.3, 1.8 y 1.10 el criterio S de INVEST afirma que son pequeñas aunque su tamaño es «grande». Las tres historias grandes del Sprint 3 quedaron sin terminar. El grupo revisado no está del todo de acuerdo: explica que la magnitud real se fue viendo al programar y que muchas historias llevan tareas que las hacen más largas y complejas de lo que parece. Admite, aun así, que algunas podrían dividirse.

### 5.3 Problemas moderados: gestión de riesgos

14. **Sin responsable, fechas ni historial (RG-02).** Ningún riesgo tiene responsable, fecha de revisión ni registro de cambios. El grupo revisado lo acepta.
15. **Sin decisión por riesgo (RG-03).** No se indica si cada riesgo se evita, se controla, se asume o se transfiere. El grupo revisado lo acepta y añade que existe una copia manual del código en un equipo local para no depender solo de GitHub, pero que no está recogida como medida de gestión de riesgos.
16. **Supervisión y gestión sin disparadores (RG-04).** Las medidas de R1, R8, R4 y R7 no tienen umbral y ningún daily recoge impedimentos. El grupo revisado acepta los casos de R1, R8 y R7. En R4 sostiene que comprobar que la aplicación arranca ya implica que el código compila y produce un resultado en la web local. Los revisores aceptan la comprobación y piden anotar quién la hace y cuándo.
17. **Escala sin definir y valoraciones sin justificar (RG-05).** La escala de 1 a 3 no tiene niveles definidos, falta una línea de corte y las valoraciones de R12 y R3 no se corresponden con la evidencia. El grupo revisado lo acepta.

### 5.4 Problemas moderados: estimación y métricas

18. **Tallas, datos históricos, ámbito, recursos y métricas (EM-02, EM-03, EM-04 y EM-05).** Las tallas no equivalen a ninguna unidad de esfuerzo ni están calibradas: H1.2 era «grande» y se entregó en el Sprint 1, mientras que las tres grandes del Sprint 3 quedaron incompletas. Tras tres sprints no hay velocidad registrada. No existe un documento con el alcance del MVP ni una descripción de los recursos (horas por persona, herramientas, servicios externos y fecha de entrega). Los datos de calidad son cualitativos, sin cobertura, defectos por sprint, tiempos de carga ni velocidad. El grupo revisado acepta los cuatro puntos.

### 5.5 Problemas moderados: planificación

19. **Retrospectiva del Sprint 3 no aplicada (PL-02).** El Sprint 4 no incorpora el plan de contingencia, la división de historias grandes, las dependencias ni el ajuste del compromiso. El grupo revisado lo acepta por completo.
20. **Objetivos poco medibles y definición de hecho ausente (PL-03).** El objetivo del Sprint 4 («plataforma prácticamente terminada») no es evaluable, y los sprints 3 y 4 han perdido los apartados «Definición de hecho» y «Resultado esperado» que sí tenían los sprints 1 y 2. El grupo revisado lo acepta.
21. **Sprint 4 inconsistente con el backlog y con las reviews (PL-04).** Se revisaron ocho puntos.
    - **H1.1.** Aparece como resultado esperado sin estar asignada y la Persona 2 tiene un bloque «Estados» huérfano. El grupo revisado discrepa: los estados que se muestran en el perfil dependen de cómo el usuario etiquete cada obra según su progreso. Los revisores aceptan la explicación y piden reflejarla en la asignación.
    - **H1.8, H1.10, H4.5, H1.3, la tarea suelta «Conectar la API», la importación automática del catálogo y las mejoras ya hechas.** El grupo revisado acepta los siete puntos.
22. **Reviews que no concilian lo planificado con lo entregado (PL-05).**
    - **Sprints 1 y 3.** El grupo revisado lo acepta.
    - **Sprint 2.** Acepta solo en parte: muchas historias se desarrollaron antes de lo previsto para poder usar la aplicación, pero otras no se hicieron como se indica, sino aparte o más tarde.
    - **Retrospectiva 2.** El grupo revisado discrepa: afirma que se cumplieron la mayoría de los objetivos de código, salvo la mejora de la interfaz, y que el resto del trabajo se hizo. Los revisores toman nota y recomiendan sustituir «la mayor parte» por una cifra.
23. **Acciones de retrospectiva sin responsable, fecha ni indicador (PL-06).** Las acciones de mejora no tienen persona asignada, fecha ni forma de comprobar su cumplimiento, y las del Sprint 2 reaparecen como fallos en el Sprint 3. El grupo revisado lo acepta.

### 5.6 Problemas leves (2)

24. **Criterios ambiguos (HU-15).** Se señalaron «entre 0 y 5 estrellas» (1.4), «los enlaces funcionan correctamente» (3.3), «se muestra correctamente» (4.2 y 4.4), un límite de caracteres sin valor (4.3), «cuando corresponda» (4.5) y «categorías configurables» (5.1). El grupo revisado acepta todos menos el de la 3.3, donde entiende por enlaces los puntos en los que el usuario pulsa para ir a las obras de un autor o de una saga. Los revisores sugieren escribirlo como un criterio comprobable que indique el destino de cada enlace.
25. **Inconsistencias menores con otros documentos (RG-06).** R10 y R8 no cuadran con la retrospectiva ni con los daily. El grupo revisado lo acepta.

## 6. Decisión y acuerdos de corrección

**Decisión: se acepta con cambios.** Se mantienen los cinco problemas graves del informe, porque el grupo revisado los aceptó. De los 32 problemas, 22 se aceptan sin reservas, 9 con matices (HU-03, HU-08, HU-10, HU-11, HU-14, HU-15, RG-04, PL-04 y PL-05) y 1 queda justificada (HU-09). Ninguno se rechaza en bloque. La documentación se dará por aprobada cuando se cumplan los acuerdos de esta tabla:

| Área | Acuerdo |
|---|---|
| Backlog único e IDs (HU-01, HU-02, HU-03, HU-09, HU-11) | Mantener una sola fuente de verdad con IDs inmutables e historial de cambios. Revisar las 35 historias discordantes y añadir 4.6 y 4.7 a la tabla. Corregir H3.2 y H2.4. Fusionar 9.1/9.3, 3.1/3.2 y 1.10/10.5 y dejar escrito el alcance de las demás historias solapadas. Definir «más relevantes» en la 3.2 y un modelo único de relación y de visibilidad. |
| Historias completas y verificables (HU-04 a HU-08, HU-10, HU-12, HU-13, HU-15) | Tabla de estados por tipo de obra (con «en curso» y «abandonado»). Campos de la ficha por tipo de obra. Criterio de «cuánto falta». Estadísticas para los 5 tipos de obra, y formato y contenido de la exportación. Definir relevancia, similitud, efecto de las valoraciones y tendencia. Concretar sesión, caducidad, cierre de sesión, borrado de cuenta y reglas de contraseña y usuario. Historias de roles y de reportes. Criterios medibles para el asistente. Sustituir las expresiones ambiguas por valores concretos. |
| Tamaño de las historias (HU-14) | Dividir las historias grandes en entregables que quepan en un sprint, empezando por las del Sprint 4, y corregir las justificaciones del criterio S. |
| Gestión de riesgos (RG-01 a RG-06) | Convertir las medidas de R1 y R7 en tareas concretas del Sprint 4, con responsable, fecha y alternativa si falta una persona. Asignar a cada riesgo un responsable, una fecha de revisión y un historial. Indicar la estrategia por riesgo (evitar, controlar, asumir o transferir) y documentar la copia local del código. Definir umbrales y registrar la supervisión en los daily. Definir los niveles de la escala, fijar una línea de corte y revisar R12, R8 y R10. Alinear R10 y R8 con la retrospectiva y los daily. |
| Estimación y métricas (EM-01 a EM-05) | Estimar en horas, personas-día o puntos, con productividad explícita. Definir cada talla en horas y recalibrarla con los sprints hechos. Registrar lo planificado y lo real de cada sprint para obtener la velocidad. Definir el alcance del MVP y los recursos. Fijar un conjunto mínimo de métricas con valores objetivo. |
| Planificación (PL-01 a PL-06) | Recortar el compromiso del Sprint 4 según la velocidad real y dejar un colchón. Incorporar contingencia, división de historias y dependencias. Fijar un objetivo evaluable y recuperar la definición de hecho y el resultado esperado. Alinear el Sprint 4 con el backlog y con las reviews. Hacer una tabla por sprint con historias planificadas, hechas y parciales. Asignar responsable, fecha e indicador a cada acción de retrospectiva. |

**Seguimiento:** los revisores verificarán cada acuerdo, empezando por los 5 graves (HU-01, HU-02, RG-01, EM-01 y PL-01) y la actualización del backlog. No se convocará una nueva RTF.

- [x] **Se acepta con cambios:** se corrige sin nueva RTF y los revisores comprueban cada punto.
- [ ] Se acepta sin cambios.
- [ ] Se rechaza (nueva RTF tras corregir).

## 7. Valoración final y conformidad

La sesión permitió entender el origen de los fallos y matizar varios de ellos. Shelfie parte de un trabajo sólido y de un equipo que sabe analizar sus errores. Lo que queda pendiente es documentar un backlog único y coherente, estimar el esfuerzo con datos reales, atacar con medidas concretas los riesgos que ya se han materializado y ajustar la carga de cada sprint a la capacidad real. Con esas correcciones, la documentación quedaría en condiciones de aprobarse.

**Conformidad:** el Grupo 1 (revisor) y el Grupo 2 (revisado, Shelfie) manifiestan su acuerdo con el contenido de esta acta, fechada el 30/11/2026.

## 8. Registro de revisión (firmas)

| Asistente | Grupo | Rol | Conformidad con la decisión | Firma |
|---|---|---|---|---|
| Andrés Cuevas | Grupo 1 | Revisor | Acepta | |
| Alberto Vilches | Grupo 1 | Revisor | Acepta | |
| Paula Martínez | Grupo 2 (Shelfie) | Revisado | Acepta | |
| Beatriz de Arriba | Grupo 2 (Shelfie) | Revisado | Acepta | |
| Iyán Díaz | Grupo 2 (Shelfie) | Revisado | Acepta | |

**¿Se acepta la revisión?** Sí, con los cambios expuestos

*Acta redactada durante la reunión por el grupo revisor. Fecha: 30/11/2026.*

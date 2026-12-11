# Acta de Revisión Técnica Formal (RTF) — Proyecto App Salud / SaludOS

- **Objeto de la revisión:** Documentación de la Wiki ([`wiki-salud/`](./wiki-salud/)) contrastada con el repositorio de código ([`PROYECTO-APP-SALUD/`](./PROYECTO-APP-SALUD/), último commit revisado `cfbc5dc`, 26/11/2026).
- **Marco de referencia:** Apuntes oficiales de la asignatura (`01-Proceso.pdf`, `02c-Técnicas de estimación en modelos ágiles.pdf`, `03-Scrum.pdf`, `03-Pruebas orientadas a objetos.pdf`, `05-AnalisisGestionRiesgo.pdf`) y criterios **3C's** e **INVEST** para Historias de Usuario.
- **Dictamen definitivo:** **Requiere correcciones mayores.**

> **Cuestión previa para abrir la reunión de RTF:**
> La copia revisada de la Wiki refleja el estado previo a los últimos cambios del repositorio (p. ej. el repo ya renombra el producto a **SaludOS** en `README.md` y `capacitor.config.ts`, y cuenta con **229 tests Python** en `backend/tests/`, frente a los **131** documentados en la Wiki). Antes de aceptar las entregas de Sprint 4, el equipo debe identificar **qué commit exacto y qué APK compilado** constituyen la entrega oficial de Sprint 4.

---

## 1. Resumen Ejecutivo

La documentación muestra una evolución metodológica apreciable (DoD progresiva en 3 versiones, adopción explícita de SQAS-SEI y Plan RSGR, y un núcleo real de 229 pruebas backend con CI y ESLint). Sin embargo, la revisión conjunta de la Wiki y del código revela **5 defectos críticos** que impiden aprobar el estado actual sin correcciones mayores:

1. **Confirmación engañosa de SOS sin acuse real (`C1`):** La interfaz muestra *«Aviso enviado. Tu supervisor ha sido notificado»* apenas responde el backend, aunque el envío Push falle o haya 0 dispositivos; además, si ya hay una alerta `ACTIVA`, `POST /api/sos` devuelve `200` sin volver a notificar, y las contingencias de fallo de Push (`RSGR 3.30`, `3.42`) dependen de que el supervisor tenga el panel web abierto.
2. **Sprint 4 sin cierre formal y contradicción grave sobre notificaciones nativas / móviles (`C2`):** `Sprint-4.md` carece de `Review` y `Retrospectiva`, exige una `Versión 4` de DoD inexistente y da por entregadas alarmas con pantalla bloqueada (`HU 38`, que sigue `[PENDIENTE]` en el Backlog) y preferencias de notificación (`HU 45`, marcada `[COMPLETADA]`). Al contrastar con el código, `mobile/package.json` no incluye ningún plugin de notificaciones locales ni push nativas, `README.md` sigue indicando que las alarmas solo suenan con la app abierta, `doc/PRUEBAS_MANUALES.md` confirma que la alarma web solo suena al desbloquear (`visibilitychange`), y `HU 45` no existe implementada.
3. **Avisos de medicación y check-in marcados como enviados con 0 dispositivos (`C3`):** En `backend/notificaciones_bp.py` y `backend/checkin_bp.py`, las tareas periódicas ignoran el valor de retorno de `enviar_a_supervisores_de(...)` y llaman inmediatamente a `marcar_avisado(...)`, omitiendo el aviso en ciclos posteriores aunque el supervisor registre su móvil minutos después.
4. **Ambigüedad clínica entre «sin confirmar» y «medicación olvidada» (`C4`):** Varias Historias de Usuario (`HU 14, 15, 29, 30, 32, 44`) hablan de «medicación que se me pasó» u «olvido», cuando el sistema solo sabe que falta confirmación (un paciente que ya tomó la dosis sin pulsar en la app podría repetir la toma).
5. **Conflicto de autoridad al restaurar alarmas eliminadas (`C5`):** `HU 26` reserva al paciente la modificación de sus alarmas, pero `RSGR 3.14.3` y `backend/app.py` (`restaurar_alarma`) permiten que un supervisor vinculado restaure y reprograme al futuro una alarma que el paciente eliminó deliberadamente.

---

## 2. Puntos fuertes reales observados

1. **Portada, estructura Scrum y DoD evolutiva (`Home.md`, `_Sidebar.md`, `Definición-de-Terminado.md`):** Presentación clara del producto y evolución progresiva de la DoD (Versiones 1, 2 y 3) conforme a `03-Scrum.pdf` (diap. 51).
2. **Núcleo sólido de pruebas backend y CI real (`PROYECTO-APP-SALUD/backend/tests/` y `.github/workflows/ci.yml`):** 229 métodos de prueba con aislamiento `sqlite:///:memory:` (`BaseTest`), validación de límites, casos negativos (`401/403/404/405/409/429`), prueba de regresión (`test_mi_salud_sigue_igual_tras_refactorizar`) y ejecución automática con cobertura y ESLint en CI.
3. **Criterios de aceptación concretos en historias clave (`Historias-de-Usuario.md`):** Destacan `HU 2` (panel < 10 s sin recargar), `HU 25` (matriz de 3 rechazos al atender SOS) y `HU 28` (límites de fin de semana y cambio horario).
4. **Riesgos relevantes bien aterrizados en código (`Plan-RSGR`):** Sobresalen `R32 / 3.16` (confirmación individualizada con botón «Deshacer» durante 1 min) y `3.27` (migración SQLite→PostgreSQL con copia previa, comprobación de filas y *rollback*), además de la tabla de `3.21` (código seguro de 8 caracteres y bloqueo tras 5 fallos).
5. **Priorización coherente entre urgencia clínica y estética:** La escala distingue claramente funciones vitales (`HU 1`, `HU 38` *muy alta*) de elementos de imagen (`HU 40` *baja*).

---

## 3. Defectos Críticos (5)

### [C1] Confirmación engañosa de SOS sin acuse real, bloqueo de reenvío y contingencia circular
- **Alcance:** `Historias-de-Usuario.md` (`HU 3`, `HU 24`, `HU 39`), `Plan-RSGR` (`3.4`, `3.8`, `3.30`, `3.42`), `backend/app.py` (L353–369) y `frontend/static/sos.js` (L65).
- **Criterio:** 3C's (*Confirmation*) y Gestión de Riesgos en Salud (`05-AnalisisGestionRiesgo.pdf` diap. 11).
- **Evidencia:**
  - `sos.js` L65 muestra `Aviso enviado. Tu supervisor ha sido notificado.` al recibir respuesta HTTP, mientras `app.py` L362–369 ignora el retorno de `enviar_a_supervisores_de(...)` (puede devolver `0`) y devuelve `201`.
  - Si ya existe una alerta `ACTIVA`, `app.py` L353–355 devuelve `200` antes de intentar cualquier notificación adicional (`HU 24`).
  - `RSGR 3.30.3` y `3.42.3` confían la contingencia a que el supervisor mantenga el panel web abierto, mientras el aviso por correo (`3.4.3`) sigue sin implementar.
- **Prueba de cierre:** Distinguir en la UI *registrado en servidor*, *notificación entregada* y *atendido*; definir plazo de escalado sin acuse con un canal operativo real; probar un SOS con servidor activo y móvil del supervisor desconectado o sin dispositivos registrados.

### [C2] Sprint 4 sin cierre Scrum, contradicción en alarmas nativas (`HU 38`) y `HU 45` ausente en código
- **Alcance:** `Sprint-4.md`, `Definición-de-Terminado.md`, `Home.md`, `Historias-de-Usuario.md` (`HU 38`, `HU 45`), `mobile/package.json`, `frontend/static/*.js`, `README.md` (L71) y `doc/PRUEBAS_MANUALES.md` (L32).
- **Criterio:** `03-Scrum.pdf` (diap. 34–39, 48–51) y veracidad del Incremento.
- **Evidencia:**
  - `Sprint-4.md` carece de `3. Retrospectiva` y `4. Review`; cita una «Versión 4 de la DoD» inexistente en `Definición-de-Terminado.md`; `Home.md` L29 deja vacío el enfoque del Sprint 4.
  - `Sprint-4.md` L50 y L57 declaran entregadas las alarmas nativas con pantalla bloqueada y app cerrada, pero `HU 38` sigue `[PENDIENTE]` en `Historias-de-Usuario.md` L576. En el repo real, `mobile/package.json` solo instala `@capacitor/android`, `@capacitor/camera` y `@capacitor/core` (sin plugin de notificaciones locales ni push nativas), `doc/PRUEBAS_MANUALES.md` L32 registra que la alarma web suena *al desbloquear* (`visibilitychange`), y `README.md` L71 indica aún que *«solo suenan con la pantalla de la app abierta»*.
  - `HU 45` (preferencias de notificación) figura `[COMPLETADA]` en `Historias-de-Usuario.md` L682, pero no existe ni endpoint ni filtro ni interfaz en el código.
- **Prueba de cierre:** Completar `Review` y `Retrospectiva` de `Sprint-4.md` y la DoD v4; identificar el commit y el APK entregado; aportar prueba en dispositivo Android real bloqueado y con la app cerrada demostrando el disparo de alarma local antes de desbloquear; retirar `[COMPLETADA]` de `HU 45` o implementar y probar la funcionalidad.

### [C3] Avisos de medicación y check-in marcados como enviados con 0 dispositivos destinatarios
- **Alcance:** `backend/notificaciones_bp.py` (L118–142) y `backend/checkin_bp.py` (L241–249).
- **Criterio:** Fiabilidad y gestión proactiva del riesgo clínico (`05-AnalisisGestionRiesgo.pdf` diap. 11).
- **Evidencia:** En `procesar_tomas_sin_confirmar()` (`notificaciones_bp.py` L119–127 y L134–142) y `procesar_checkins_perdidos()` (`checkin_bp.py` L241–249), el servidor llama a `enviar_a_supervisores_de(...)` sin comprobar cuántos dispositivos recibieron el envío (devuelve `0` si el supervisor aún no registró su dispositivo o borró su token) y ejecuta inmediatamente `marcar_avisado(...)`, bloqueando futuros envíos para esa ocurrencia o día.
- **Prueba de cierre:** Ejecutar el cron `/interno/tick` con el supervisor sin token registrado, registrar un dispositivo minutos después, volver a ejecutar `/interno/tick` y verificar que recibe el aviso pendiente.

### [C4] Ambigüedad clínica entre «sin confirmar» y «medicación olvidada»
- **Alcance:** `Historias-de-Usuario.md` (`HU 14`, `15`, `29`, `30`, `32`, `44`), `Análisis-y-Valoración-de-Riesgos.md` (`R32`, `R33`) y `Plan-RSGR` (`3.16`).
- **Criterio:** 3C's (*Card*, *Confirmation*) y seguridad clínica del paciente.
- **Evidencia:** `HU 29` dice *«para poder tomar o confirmar una medicación que se me pasó»*, `HU 32` promete saber *«qué he tomado y qué no»* y `HU 44` habla de *«informando del olvido»*, mientras `notificaciones_bp.py` L122 y la UI del panel ya utilizan correctamente *«Sin confirmar»*. Presentar la ausencia de confirmación como «olvidada» puede inducir a un paciente que ya tomó la dosis a duplicar la medicación.
- **Prueba de cierre:** Unificar toda la documentación y criterios de aceptación usando **«sin confirmar»** (nunca «olvidada/no tomada» sin evidencia) y definir explícitamente la fórmula y denominador de adherencia en `HU 15`.

### [C5] Conflicto de autoridad entre paciente y supervisor al restaurar alarmas eliminadas
- **Alcance:** `Historias-de-Usuario.md` (`HU 26`, `HU 42`), `Plan-RSGR` (`3.14.3`), `backend/app.py` (L478–494) y `frontend/static/supervisor_pacientes.js` (L177).
- **Criterio:** INVEST (*Consistent / Independent*) y control de acceso en salud.
- **Evidencia:** `HU 26` establece que *«nadie más pueda desactivar ni borrar mis alarmas […] para que mis recordatorios solo cambien cuando yo lo decida»*. Sin embargo, `RSGR 3.14.3` y `restaurar_alarma()` (`app.py` L480, L486) permiten a cualquier supervisor vinculado restaurar una alarma eliminada por el paciente y `reprogramar_si_ya_paso(alarma)` la reactiva hacia el futuro.
- **Prueba de cierre:** Acordar la política única (p. ej., el supervisor solicita restauración y el paciente confirma, o acotar explícitamente la excepción en `HU 26`) y verificar con test que una alarma borrada intencionadamente no reaparece sin la autorización acordada.

---

## 4. Defectos Mayores (10)

| ID | Alcance | Criterio | Evidencia verificada | Recomendación y prueba de cierre |
| :--- | :--- | :--- | :--- | :--- |
| **M1** | `backend/notificaciones_bp.py` (L123, L138) vs. `Plan-RSGR` (`3.33`) | Seguridad / Privacidad | `cuerpo=f"La toma '{toma.titulo}'..."` y `f"La alarma '{alarma.titulo}'..."` insertan el título (p. ej. medicamento/dosis) en el cuerpo del Push, violando `RSGR 3.33.1` (*«ninguna notificación incluirá datos médicos»*). | Sustituir el cuerpo por texto genérico (`"Tienes una toma sin confirmar"` / `"Alarma pendiente de revisar"`) y verificar mediante test y captura en pantalla bloqueada. |
| **M2** | `Pruebas-Automáticas.md` vs. `PROYECTO-APP-SALUD/backend/tests/` y `03-Pruebas` | `03-Pruebas orientadas a objetos.pdf` | La Wiki documenta **131** tests en 12 archivos cuando el repo tiene **229** en 15 archivos (faltan `test_checkin.py` [56], `test_config_bd.py` [20], `test_notificaciones.py` [19] y 3 tests nuevos en `test_vinculos.py`). Además: cita `Riesgo 3.27` por `3.26` (L15), mezcla *caja blanca* con *valores límite* de caja negra (L61), carece de tests de **rendimiento** (< 10 s), **concurrencia** (`3.2.2`) y **JavaScript** (L574), y remite a `doc/PRUEBAS_MANUALES.md` fuera de la Wiki (donde aún quedan ítems `[ ]` sin marcar). | Sincronizar `Pruebas-Automáticas.md` con los 229 tests reales, corregir la referencia `3.26` y la clasificación caja blanca/negra, añadir tests de latencia/concurrencia y completar la checklist manual del repo. |
| **M3** | `HU 9`, `backend/backup_bd.py`, `Plan-RSGR` (`3.44`), `Pruebas-Automáticas.md` (L572) | Consistencia / Resiliencia | `HU 9` figura `[COMPLETADA]` y `Sprint-4.md` declara PostgreSQL en producción, pero `backup_bd.py` solo copia/restaura `app_salud.db` (SQLite) y `RSGR 3.44` (copias PostgreSQL) sigue `Pendiente`. | Implementar `backup_pg.py` (`pg_dump`/`pg_restore`) y aportar una restauración ensayada de PostgreSQL comprobando vínculos, alarmas y tomas. |
| **M4** | `Historias-de-Usuario.md` ↔ `Sprint-1..4.md` | Trazabilidad Scrum (`03-Scrum.pdf`) | Los IDs **9–22 y 34–35** en `Sprint-1..3.md` no coinciden con `Historias-de-Usuario.md` (solo se menciona renumeración 33–47 en L493); `Sprint-4.md` ejecuta `36, 37, 39, 40` fuera de su Sprint Backlog y abandona `33–35` sin justificación. | Publicar tabla de equivalencia de IDs o renumerar los Sprints; conciliar el alcance real de Sprint 4 y documentar el aplazamiento de `33–35`. |
| **M5** | `Análisis-y-Valoración-de-Riesgos.md` & `Plan-RSGR` | Pareto 80-20 y SQAS-SEI (`05-AnalisisGestionRiesgo.pdf`) | Se incluyen **45 de 65 riesgos (69,2 %)** en el Plan RSGR invocando Pareto 80-20; 4 cruces SQAS-SEI son erróneos (`R03` O×Cat=**IN**, ponen H; `R08` P×Men=**M**, ponen L; `R22` P×Ins=**L**, ponen T; `R35` P×Men=**M**, ponen L); falta escala objetiva para F/P/O/R/I y `R10` (lentitud) subestima el impacto en SOS. | Corregir los 4 cruces, agrupar riesgos duplicados (`R03/R24/R47`, `R12/R23`, `R15/R28`, `R04/R37`, `R18/R31`) y reducir el Plan RSGR al ~20 % de exposición crítica real. |
| **M6** | `Plan-RSGR` (`3.1–3.45` y §4) | Estructura RSGR (`05-AnalisisGestionRiesgo.pdf` diap. 37–38) | Confusión recurrente entre fases: medidas preventivas metidas en Supervisión (`3.20`, `3.26`, `3.36`, `3.40`), detección en Gestión (`3.12`, `3.13`), rediseño en Gestión (`3.37`), supervisión limitada a pruebas puntuales sin métricas operativas (`3.1`, `3.3`, `3.8`, `3.11`, `3.28`), contingencias erróneas (`3.2` HTTP 500→SOS, `3.5` restaurar BD tras lectura, `3.22` revocar vínculo inexistente, `3.10` asume sesiones hechas), errata `"3.2.3"` (L65) y §4 sin fechas ni responsables. | Reubicar cada medida en Reducción/Supervisión/Gestión, añadir señal observable + umbral + responsable en Supervisión y concretar la §4. |
| **M7** | `Análisis-y-Valoración-de-Riesgos.md` (`R39, R61`) & `Plan-RSGR` (`3.5.3, 3.23, 3.33, 3.43`) | RGPD / Dominio Salud | Se omiten base jurídica (art. 6), condición de datos de salud (art. 9.2), plazos de retención y procedimiento ordinario de derechos; `3.5.3` y `3.23.3` confunden el plazo de 72 h a la AEPD con la comunicación a afectados por alto riesgo y ordenan restaurar copia tras cualquier fuga. | Documentar responsables, bases art. 6/9.2, retención y procedimiento de derechos; corregir el protocolo de brechas separando autoridad y afectados. |
| **M8** | `Historias-de-Usuario.md` (`HU 19, 23`) & `Plan-RSGR` (`3.10, 3.24`) | Accesibilidad / Salud | `RSGR 3.24` aplaza fallos graves de accesibilidad «al siguiente Sprint» pese a afectar al SOS de mayores, y las sesiones reales con usuarios (`3.10`) siguen pendientes. | Valorar aparte el bloqueo crítico del SOS y completar pruebas con usuarios mayores midiendo éxito sin ayuda, tiempo y errores. |
| **M9** | `Historias-de-Usuario.md` (Bloques A–G) | 3C's, INVEST, `03-Scrum` y `02c-Estimación` | Dependencias cruzadas que niegan *Independent* (`HU 1–4, 7–8, 13, 16, 18, 25, 31, 33, 37, 39–43`); épicas no *Small* (`HU 15, 23, 34, 36, 37`); implementación fija en *Negotiable* (`localStorage`, `Chart.js`, `Firebase/FCM`, `Cronjob`); `HU 27` sin `para [objetivo]`; `Como usuario` genérico (`HU 5, 11, 17, 20, 45`); criterios ambiguos (`5 min` en `HU 10`, `IMC` en `HU 31`, doble check-in `HU 46`); prioridad de `HU 44` (MEDIA) por debajo de `HU 46/47` (ALTA) y ausencia de MVP. | Reescribir historias afectadas con rol específico y `para`, partir épicas, eliminar detalles de implementación de los criterios, fijar casos borde/negativos y delimitar el MVP. |
| **M10** | `Sprint-1..4.md` vs. `Plan-RSGR`, `README.md`, `Home.md` | Consistencia Scrum / GCS | `Sprint-1.md` L34 dice «cuatro historias» cuando enumera cinco (`1, 2, 3, 4, 24`) y devuelve `11` y `17` en Review sin estar en Planning; `Sprint-3/4` prohíben crear ramas contradiciendo `RSGR 3.39.1` (*PRs revisados*); `Reviews` de Sprints 1–3 duplican la Retrospectiva; la Wiki llama al producto **APP SALUD** cuando el código ya lo renombró a **SaludOS**. | Corregir las inconsistencias de Sprint 1, alinear el flujo de ramas/PRs entre Sprints y RSGR, separar Review de Retrospectiva y actualizar el nombre a SaludOS. |

---

## 5. Defecto Menor (1)

- **[m1] Enlaces internos rotos en la Wiki (`Home.md`, `_Sidebar.md`, `Sprint-0..3.md`):** 5 enlaces apuntan a `Definicion-de-Terminado` (sin tilde) frente al archivo real `Definición-de-Terminado.md`, y los 2 enlaces a `Plan-RSGR-(...)` rompen el parser Markdown estándar por contener paréntesis sin escapar.

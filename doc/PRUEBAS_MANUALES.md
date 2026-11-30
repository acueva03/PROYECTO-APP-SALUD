# Pruebas manuales antes de cada entrega

Lista que pide el riesgo 3.18.2. Se hace con `python3 backend/seed.py` (usuarios `maria` y `alberto`, contraseña `1234`),
la pantalla del paciente en un móvil (o el navegador en modo móvil) y el panel del supervisor en otra ventana.
Marca cada punto; si alguno falla, no se entrega.

## 1. Botón SOS (sos.js)

- [ ] Pulsar SOS con conexión: «Aviso enviado. Tu supervisor ha sido notificado.» y el panel del supervisor suena.
- [ ] Apagar el Wi-Fi / activar modo avión y pulsar SOS: mensaje en rojo «Error de conexión… LLAME AL 112» y botón «📞 Llamar al 112» que abre el marcador telefónico sin conexión.
- [ ] Cerrar sesión en otra pestaña y pulsar SOS: dice que la sesión ha caducado (no «sin conexión»).

## 2. Alarmas

- [ ] Crear una alarma «Solo una vez», otra «Todos los días» y otra «Elegir los días…»: aparecen en «Alarmas activas».
- [ ] Crear dos alarmas con dosis a la misma hora: salen **dos** avisos, cada uno con su dosis y sus botones (3.16).
- [ ] Pulsar «Ya lo hice» en una: la otra sigue en pantalla y el supervisor la sigue viendo sin confirmar.
- [ ] Pulsar «Deshacer» antes de 1 minuto: el aviso vuelve (3.16.3).
- [ ] «Posponer 10 minutos»: el aviso vuelve a los 10 minutos.

## 3. Eliminar y recuperar (3.14)

- [x] «Eliminar» en una alarma con dosis: el diálogo dice el nombre y la dosis, y el botón grande es «Desactivar».
- [x] Eliminarla: aparece «Deshacer»; pulsarlo la recupera.
- [x] Eliminarla otra vez y recuperarla desde «Alarmas eliminadas».
- [x] Pulsar Esc o «Cancelar» en el diálogo: no se borra nada.
- [x] En el panel del supervisor (pestaña Medicación): aparecen las alarmas eliminadas por el paciente y el botón «Restaurar alarma» las devuelve a las activas (3.14.3).

## 4. Pantalla abierta (3.12, prueba 3.12.2 en móvil real)

- [x] Se ve el aviso «Mantén esta pantalla abierta y con el volumen subido» y el estado de la pantalla.
- [x] Con una alarma a 2 minutos: bloquear la pantalla, minimizar el navegador y cambiar de aplicación. Anotar si suena, cuándo y qué se ve al volver (comprobado: suena al recuperar el foco/desbloquear gracias a `visibilitychange`).
- [x] Cerrar la página con una alarma pendiente: a los 15 minutos el supervisor la ve «(no ha sonado en su móvil)».

## 5. Accesibilidad (3.25)

- [x] «Ajustes de letra, contraste y voz»: letra muy grande, alto contraste y voz. Recargar: se mantienen.
- [x] Con voz activada, el aviso de alarma se lee en voz alta y «🔊 Leer en voz alta» lo repite.
- [x] Navegar con el teclado (Tab): el foco siempre se ve y el aviso de alarma recibe el foco al aparecer.
- [x] Con letra muy grande, en el móvil no hay que desplazarse a los lados (sin scroll horizontal).

## 6. PWA instalable y modo sin conexión (2.6)

- [ ] **Detección del Service Worker:** En DevTools (`F12` > *Application* > *Service Workers*), `/sw.js` aparece activo y en ejecución (`activated and is running`) con ámbito `/`.
- [ ] **Manifiesto Web:** En DevTools (*Application* > *Manifest*), reconoce el nombre «SaludOS», `start_url: /`, visualización `standalone`, `theme-color: #0F2C59` y la galería de iconos (incluyendo el icono adaptable *maskable*).
- [ ] **Instalación como App:** Aparece el botón «Instalar SaludOS» en la barra de URL o en el menú del navegador. Al instalarse, se abre en ventana independiente sin interfaz de navegador (*standalone*).
- [ ] **Comprobación en móvil (Android / iOS):**
  - En Android (Chrome): opción «Instalar aplicación» / «Añadir a pantalla de inicio» con su icono y nombre propios.
  - En iOS (Safari): botón «Compartir» > «Añadir a pantalla de inicio», abre en pantalla completa.
- [ ] **Modo sin conexión (Offline):** Activar modo avión o marcar *Offline* en DevTools y recargar la página:
  - Aparece la pantalla de contingencia `/offline` («Sin conexión a internet»).
  - El botón «Reintentar conexión» funciona al restablecer la red.
  - El botón «Llamar al 112» (`tel:112`) está visible y abre el marcador del teléfono para emergencias inmediatas.
- [ ] **Seguridad médica (crítico):** Comprobar en DevTools (*Network*) que las peticiones a `/api/*` y peticiones no-GET jamás se leen de la caché; siempre van directas a la red.
- [ ] **Auditoría Lighthouse:** Ejecutar Lighthouse (*Progressive Web App*) en Chrome DevTools y validar que la app cumple los requisitos de «Installable».

## 7. Errores y Calidad (3.18)

- [x] Consola del navegador (F12) sin errores en rojo durante el uso normal (incluidos registros de `pwa.js` y `sw.js`).
- [x] `npx eslint frontend/static` sin errores (sin bloques `catch` vacíos, regla 3.18.2).
- [x] Todos los tests de `backend` en verde, sin tocar la base de datos real.

## 8. App móvil Android (P3)

- [ ] Con el servidor accesible desde el móvil, instalar el APK y comprobar registro, login y cierre de sesión.
- [ ] En dos móviles Android, crear un paciente y un supervisor y comprobar que el QR vincula ambas cuentas.
- [ ] Denegar y volver a conceder el permiso de cámara: el mensaje debe ser claro y el código manual debe seguir funcionando.
- [ ] Pulsar atrás dentro de la app: navega por el historial; desde la pantalla inicial minimiza la app.
- [ ] En la pantalla del paciente, bloquear el móvil y comprobar que la pantalla permanece activa mientras está abierta.
- [ ] Activar modo avión: aparece `/offline`, el botón SOS muestra el plan alternativo para llamar al 112.
- [ ] Abrir `saludos://vincular?c=...` desde Android y comprobar que la app entra en la pantalla de vinculación.
- [ ] Compilar `assembleDebug` y `assembleRelease`; no debe aparecer ningún secreto en Git.
- [ ] Alarma de recordatorios: suena y vibra con la pantalla bloqueada, la aplicación cerrada del todo o en segundo plano.
- [ ] Tras reiniciar el móvil, las alarmas siguen programadas y suenan.
- [ ] Tocar la notificación abre el aviso, crea el registro de toma y el supervisor ve la toma sin confirmar.
- [ ] «Ya lo hice» y «Posponer 10 min» desde la notificación funcionan.
- [ ] Al crear la primera alarma, la app pide el permiso de notificaciones (no nada más abrirla).
- [ ] Con la app abierta, la alarma no suena dos veces (notificación y sonido web).

## 9. Servidor en la nube (P1)

Se hace contra `https://app-salud.onrender.com`, **no** con `seed.py` (crearía usuarios con contraseña `1234` en una web pública). Las cuentas se crean desde «Crear una cuenta». Guía completa: [`Despliegue.md`](Despliegue.md).

- [ ] `https://app-salud.onrender.com/salud` responde `{"ok": true}` (la base de datos contesta).
- [ ] **Dos dispositivos distintos:** registrar un paciente desde un móvil (o un ordenador) y un supervisor desde otro, cada uno con su propia conexión. Vincularlos con el código o el QR: el supervisor ve al paciente en su panel aunque estén en ordenadores diferentes.
- [ ] El paciente crea una alarma y pulsa «Ya lo hice»: el supervisor, desde su otro dispositivo, la ve (y ve la toma confirmada).
- [ ] **Reinicio sin perder nada:** en Render (servicio `app-salud` > *Manual Deploy* > *Deploy latest commit*), esperar a que termine y recargar la página con la sesión ya iniciada: la sesión sigue abierta (`SECRET_KEY` fija) y los datos siguen ahí (base de datos en Neon).
- [ ] En DevTools (*Application* > *Cookies*), la cookie de sesión es `Secure` y `HttpOnly` (`PRODUCCION=1`).
- [ ] En Render > *Logs*, el arranque escribe `Base de datos: postgresql+psycopg2://...` sin la contraseña a la vista.
- [ ] En cron-job.org > *Historial*, las ejecuciones de `app-salud tick` dan 200.
- [ ] En GitHub > *Actions*, el último push tiene en verde `tests-python`, `tests-postgres`, `eslint` y `deploy`.
- [ ] **Copia de seguridad y restauración** (con una PostgreSQL local de pruebas, nunca sobre la de internet): `python backend/backup_pg.py` crea la copia; `python backend/backup_pg.py --restaurar <archivo>` la restaura en la base de `RESTORE_DATABASE_URL`, y todas las tablas salen `OK` (comprobar sobre todo usuarios, vínculos, alarmas y tomas). Pasos en `Despliegue.md`, apartado 7.

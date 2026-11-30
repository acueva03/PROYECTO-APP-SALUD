# Despliegue en la nube (SaludOS)

La aplicación está publicada en **https://app-salud.onrender.com**. Esta guía explica de qué piezas se compone, cómo se actualiza, qué variables necesita, cómo cambiar la base de datos, cómo hacer y restaurar copias de seguridad y cómo comprobar que funciona. **No contiene ninguna contraseña ni clave**: esos valores solo están en los paneles de cada servicio.

## 1. Piezas

| Pieza | Para qué sirve | Dónde está |
|---|---|---|
| **Render** | Ejecuta el servidor Flask con gunicorn (plan gratuito, región de Frankfurt) | Servicio `app-salud`, definido en `render.yaml` |
| **Neon** | Base de datos PostgreSQL común, en Frankfurt (datos de salud: UE) | Proyecto `app-salud` |
| **Migraciones (Alembic / Flask-Migrate)** | Historial de los cambios de la base de datos: cada cambio es un archivo numerado que se aplica una sola vez | Carpeta `backend/migrations/` |
| **Firebase** | Envía las notificaciones push a los móviles | Proyecto de Firebase de la app |
| **cron-job.org** | Llama a `/interno/tick` cada minuto (avisos periódicos) y evita que el servidor gratuito se duerma | Cronjob `app-salud tick` |
| **GitHub Actions** | Ejecuta los tests (con SQLite y con PostgreSQL) y, si pasan, ordena el despliegue | `.github/workflows/ci.yml` |

En local no hace falta nada de esto: sin `DATABASE_URL` la app usa el archivo SQLite `backend/app_salud.db`, que se crea solo al arrancar.

## 2. Cómo se actualiza el servidor

**Automático.** Cada vez que se sube algo a `main`:

1. GitHub Actions ejecuta `tests-python` (con SQLite), `tests-postgres` (con PostgreSQL) y `eslint`.
2. Solo si **los tres pasan**, el trabajo `deploy` llama a la *Deploy Hook* de Render.
3. Render construye la nueva versión y la publica. Tarda unos 3 a 5 minutos.
4. Al arrancar, la app **aplica sola las migraciones** que falten en la base de datos (ver el apartado 7). Render gratis no tiene *Pre-Deploy Command*, por eso se hace al arrancar y no antes.

Si algún trabajo falla, **no se despliega nada** y el servidor sigue con la versión anterior. Lo que se actualiza es siempre el último commit de `main`.

**Manual** (si el automático no funciona): en Render, servicio `app-salud` > **Manual Deploy** > **Deploy latest commit**.

## 3. Variables de entorno

Se configuran en Render (servicio `app-salud` > **Environment**). En local se pueden poner en `backend/.env`, que no se sube a GitHub.

| Variable | Para qué sirve | Obligatoria |
|---|---|---|
| `DATABASE_URL` | Cadena de conexión de PostgreSQL (Neon). Sin ella se usa SQLite local | Sí, en producción |
| `SECRET_KEY` | Firma las sesiones. Render la genera sola la primera vez | Sí |
| `PRODUCCION` | Con valor `1`, las cookies de sesión solo viajan por HTTPS (ya está en `render.yaml`) | Sí |
| `FIREBASE_CREDENTIALS` | Contenido del JSON de la cuenta de servicio de Firebase. Sin ella el push queda desactivado | Para el push |
| `CRON_TOKEN` | Contraseña que debe enviar el cron en la cabecera `X-Cron-Token`. Sin ella `/interno/tick` responde siempre 403 | Para los avisos periódicos |
| `ANDROID_SHA256_CERT_FINGERPRINT` | Huella de la firma de la app Android, para `/.well-known/assetlinks.json` (enlaces de la app). Sin ella devuelve una lista vacía | No |
| `PYTHON_VERSION` | Versión de Python en Render (ya está en `render.yaml`) | Sí |

**Solo para desarrollo** (no se ponen en Render):

| Variable | Para qué sirve |
|---|---|
| `TEST_DATABASE_URL` | Ejecutar los tests contra una PostgreSQL local en vez de SQLite en memoria. Solo se admite una base **de este ordenador** y con `test` en el nombre (p. ej. `saludos_test`): los tests borran las tablas, y así nunca pueden tocar Neon |
| `PG_BIN` | Carpeta con `pg_dump` y `pg_restore` (también se puede pasar con `--pg-bin`) |
| `CARPETA_COPIAS` | Dónde guarda `backup_pg.py` las copias (por defecto, `saludos_copias` en tu carpeta personal) |
| `RESTORE_DATABASE_URL` | Base de datos de destino al restaurar una copia con `backup_pg.py --restaurar` |

## 4. Dónde está cada secreto

Ninguno está en el repositorio ni debe estarlo (`.gitignore` bloquea los archivos `*firebase-adminsdk*.json`, `.env` y las copias `*.dump`).

- **Render > Environment:** `DATABASE_URL`, `SECRET_KEY`, `FIREBASE_CREDENTIALS`, `CRON_TOKEN`.
- **GitHub > Settings > Secrets and variables > Actions:** `RENDER_DEPLOY_HOOK` (la *Deploy Hook URL* de Render).
- **cron-job.org:** la cabecera `X-Cron-Token` del cronjob, con el mismo valor que `CRON_TOKEN` de Render.

Los secretos no se mandan por chat, ni en capturas de pantalla, ni en commits.

## 5. Comprobar que funciona

- `https://app-salud.onrender.com/salud` debe responder `{"ok": true}` (esto también comprueba que la base de datos contesta).
- En Render > **Logs**, el arranque escribe `Base de datos: postgresql+psycopg2://...` con la contraseña oculta. Si el despliegue trae una migración nueva, también aparece `Running upgrade ... -> ...`.
- En cron-job.org > **Historial**, las ejecuciones de `app-salud tick` deben dar **200**.
- En GitHub > **Actions**, el último trabajo `deploy` debe estar en verde.

## 6. Qué no hacer

- **No ejecutar `seed.py` contra el servidor**: crea usuarios con contraseña `1234` y la web es pública.
- **No usar la base de datos de producción desde el ordenador local.** Para desarrollar, dejar `DATABASE_URL` sin definir.
- **No ejecutar `migrar_sqlite_a_postgres.py` contra Neon sin haber hecho antes una copia** con `backup_pg.py` (apartado 7).
- **No guardar las copias dentro del repositorio ni subirlas a ningún sitio público** (el repositorio es público; las copias son datos de salud).
- **No poner `DATABASE_URL`, claves ni tokens en el repositorio.**

## 7. Mantenimiento

### Cambiar la estructura de la base de datos (migraciones)

Una **migración** es un archivo numerado en `backend/migrations/versions/` que describe un cambio (una columna nueva, una tabla nueva...). La app mira al arrancar qué migraciones faltan en su base de datos y aplica solo esas, en orden. Así Neon se actualiza sin borrar datos.

Cuando cambies `models.py`, en el **mismo commit**, desde la carpeta `backend/`:

1. `flask --app app db migrate -m "qué cambia"` crea el archivo de la migración.
2. **Léelo a mano**: lo genera una herramienta y no siempre acierta.
3. `flask --app app db upgrade` lo aplica a tu base local. Ejecuta los tests.
4. Sube `models.py` y la migración juntos.

Si te olvidas, el CI falla en el paso *migraciones contra PostgreSQL* (`flask db check`).

La primera migración (`0001_inicial`) es el esquema completo a fecha 30/11/2026. Las bases que ya existían antes (la de Neon, un `app_salud.db` antiguo) se marcan solas con esa versión, sin tocar sus datos.

### Copias de seguridad de PostgreSQL

`backend/backup_pg.py` hace la copia con `pg_dump` y la guarda **fuera del repositorio**. Hace falta tener las herramientas de PostgreSQL (`pg_dump` y `pg_restore`) con la **misma versión que el servidor o más nueva** (la versión de Neon se ve en el panel del proyecto).

```powershell
$env:DATABASE_URL = 'la URL de la base (solo en esta terminal; no se escribe en archivos)'
python backend/backup_pg.py --pg-bin "C:\ruta\a\PostgreSQL\bin"
```

Crea `saludos_AAAAMMDD_HHMMSS.dump` y, al lado, `.recuentos.json` con el número de filas de cada tabla. Comprueba que la copia se puede leer y conserva las últimas 20 (`--conservar N`).

**Cuándo hacerla:** antes de cualquier cambio delicado (una migración, pasar datos con `migrar_sqlite_a_postgres.py`) y de vez en cuando.

**Retención de Neon.** El plan gratuito de Neon solo conserva unas pocas horas de historial para su *restauración instantánea* (6 horas, según su documentación a 30/11/2026; comprobarlo en el panel > Backup & restore). Para conservar datos más tiempo hay que hacer estas copias con `backup_pg.py`.

### Restaurar una copia

**Ensayar siempre primero en una base local de pruebas**, no en la de internet:

```powershell
$env:RESTORE_DATABASE_URL = 'postgresql://postgres@127.0.0.1:5432/saludos_restore'
python backend/backup_pg.py --pg-bin "C:\ruta\a\PostgreSQL\bin" --restaurar "C:\Users\tu_usuario\saludos_copias\saludos_AAAAMMDD_HHMMSS.dump"
```

Restaura en una sola transacción (si falla, el destino queda como estaba) y compara las filas de cada tabla con las de la copia: deben salir todas `OK`. Para recuperar la base real tras un desastre se necesita `--forzar` y escribir `SI`: **sustituye** todos sus datos.

### Pasar los datos de un SQLite a PostgreSQL

`backend/migrar_sqlite_a_postgres.py` copia un `app_salud.db` a una PostgreSQL **vacía** que ya tenga las tablas (basta con arrancar la app una vez contra ella). Abre el SQLite en solo lectura, no mezcla con datos existentes, ajusta los contadores de `id` y comprueba los recuentos; si algo no cuadra, lo deshace todo. Empezar siempre con `--simulacro` (ensayo que no guarda nada). Las instrucciones completas están al principio del propio archivo.

### Otras tareas

**Cambiar la clave de Firebase.** En la consola de Google Cloud, crear una clave nueva para la cuenta de servicio; ponerla en Render (`FIREBASE_CREDENTIALS`, JSON en una sola línea); comprobar que el push sigue funcionando; y solo entonces borrar la clave antigua. Borrar después los archivos JSON descargados.

**Cambiar `CRON_TOKEN`.** Hay que cambiarlo a la vez en Render y en la cabecera del cronjob; si solo se cambia uno, el cron recibirá 403.

**Cambiar la contraseña de la base de datos.** En Neon, *Reset password*, y actualizar `DATABASE_URL` en Render con la cadena nueva.

## 8. Problemas conocidos

- **Primera petición lenta.** Con el plan gratuito, Render duerme el servidor tras un rato sin tráfico y despertarlo tarda hasta ~50 segundos. El cronjob de cada minuto lo evita.
- **Horas de Neon.** El plan gratuito de Neon da 100 horas de cómputo al mes. Mientras Render y el cron consulten la base de datos sin parar (`/salud` hace un `SELECT 1` y el tick va cada minuto), Neon no se duerme y gasta unas 6 horas al día: se agotarían a mitad de mes, y hasta el siguiente periodo la base queda suspendida. Se puede vigilar en el panel de Neon (*Overview > Usage*).
- **`No module named 'psycopg'`.** Las versiones nuevas de SQLAlchemy buscan por defecto otro driver. `backend/config_bd.py` fija `psycopg2` para evitarlo.
- **El CI falla en «migraciones contra PostgreSQL».** Se ha cambiado `models.py` sin crear la migración (ver el apartado 7).
- **Mi `app_salud.db` antiguo da error al arrancar** («La base de datos no coincide con models.py»). Es un SQLite de antes de alguna columna nueva: bórralo y ejecuta `python backend/seed.py`, o restaura una copia con `backup_bd.py`. Ya no existe `actualizar_columnas()`.
- **`pg_dump` dice «server version mismatch».** Su versión es más antigua que la del servidor. Instalar las herramientas de PostgreSQL de la versión del servidor (o más nueva) y pasarlas con `--pg-bin`.
- **`pg_restore` dice «unrecognized configuration parameter "transaction_timeout"».** Su versión es más nueva que la del servidor donde se restaura. Restaurar con las herramientas de la **misma** versión que el servidor de destino.
- **Copias del archivo SQLite.** `backup_bd.py` sigue sirviendo para el archivo `app_salud.db` local; para PostgreSQL se usa `backup_pg.py`.

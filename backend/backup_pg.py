"""Copias de seguridad y restauración de la base PostgreSQL (la de Neon, o una local). Usa pg_dump y pg_restore.

(backup_bd.py sigue sirviendo para el archivo SQLite local; este script es para PostgreSQL.)

Hacer una copia, en PowerShell y desde la raíz del proyecto:

    $env:DATABASE_URL = 'postgresql://usuario:clave@servidor/basededatos'     # la base de la que se hace la copia
    python backend/backup_pg.py --pg-bin "C:\\ruta\\a\\PostgreSQL\\bin"         # --pg-bin: carpeta con pg_dump.exe

  - La copia se guarda FUERA del repositorio: en la carpeta  saludos_copias  de tu usuario (o la de --carpeta, o la de
    la variable CARPETA_COPIAS). Son datos de salud: nunca al repositorio, a una captura ni al chat.
  - Se guarda con fecha (saludos_AAAAMMDD_HHMMSS.dump) junto a un archivo .recuentos.json con las filas de cada tabla.
  - Se conservan las últimas 20 copias (--conservar N); las más antiguas se borran.
  - La versión de pg_dump tiene que ser IGUAL O MÁS NUEVA que la del servidor (Neon): si es más vieja, pg_dump se
    niega ("server version mismatch") y este script lo explica.

Restaurar una copia (ensayo recomendado en una base LOCAL de pruebas, nunca primero sobre la de internet):

    $env:RESTORE_DATABASE_URL = 'postgresql://postgres@127.0.0.1:5432/saludos_restore'     # el DESTINO
    python backend/backup_pg.py --pg-bin "C:\\ruta\\a\\PostgreSQL\\bin" --restaurar C:\\Users\\tu\\saludos_copias\\saludos_X.dump

  - Se restaura en una sola transacción: si algo falla, el destino queda como estaba.
  - Después se cuentan las filas de cada tabla y se comparan con las de la copia (.recuentos.json).
  - Se niega a restaurar sobre un destino que no esté en este ordenador, o que sea la misma base que DATABASE_URL,
    salvo que añadas --forzar (por ejemplo, para recuperar Neon tras un desastre). Entonces pide escribir SI.

Copias automáticas de Neon (plan gratuito): su "restauración instantánea" solo conserva unas pocas horas de historial
(6 h según su documentación actual; compruébalo en el panel, pestaña Backup & restore). Para conservar datos más
tiempo hay que hacer estas copias con pg_dump.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, func, inspect, select
from sqlalchemy.engine import make_url

from config_bd import describir_url, es_sqlite, opciones_motor, url_base_de_datos
from models import db

PREFIJO = 'saludos_'
EXTENSION = '.dump'
SUFIJO_RECUENTOS = '.recuentos.json'
CONSERVAR = 20
HOSTS_LOCALES = ('localhost', '127.0.0.1', '::1')


class ErrorCopia(RuntimeError):
    """Algo impide o ha estropeado la copia o la restauración. El mensaje se escribe tal cual al usuario."""


def carpeta_por_defecto(entorno):
    """Fuera del repositorio: CARPETA_COPIAS, o  saludos_copias  dentro de la carpeta personal."""
    return Path(entorno.get('CARPETA_COPIAS') or (Path.home() / 'saludos_copias'))


def nombre_copia(momento):
    return f'{PREFIJO}{momento:%Y%m%d_%H%M%S}{EXTENSION}'


def datos_de_conexion(url):
    """(argumentos, variables de entorno) para pg_dump / pg_restore.

    La contraseña va en la variable PGPASSWORD y NO en la línea de comandos (así no se ve en la lista de procesos).
    """
    partes = make_url(url)
    if partes.get_backend_name() not in ('postgresql', 'postgres'):
        raise ErrorCopia('Esta base de datos no es PostgreSQL (para el archivo SQLite usa backup_bd.py).')
    argumentos = ['--host', partes.host or 'localhost', '--port', str(partes.port or 5432),
                  '--username', partes.username or 'postgres', '--dbname', partes.database or 'postgres']
    entorno = {}
    if partes.password:
        entorno['PGPASSWORD'] = partes.password
    if partes.query.get('sslmode'):                 # Neon exige sslmode=require
        entorno['PGSSLMODE'] = partes.query['sslmode']
    if partes.query.get('channel_binding'):
        entorno['PGCHANNELBINDING'] = partes.query['channel_binding']
    return argumentos, entorno


def comando_dump(pg_dump, url, archivo):
    argumentos, entorno = datos_de_conexion(url)
    # formato "custom": comprimido y restaurable con pg_restore (también tabla a tabla)
    return [str(pg_dump), '--format=custom', '--no-owner', '--no-privileges', '--file', str(archivo)] + argumentos, entorno


def comando_restore(pg_restore, url, archivo):
    argumentos, entorno = datos_de_conexion(url)
    # --single-transaction: todo o nada. --clean --if-exists: borra antes lo que vaya a recrear (por si ya hay tablas)
    return ([str(pg_restore), '--clean', '--if-exists', '--no-owner', '--no-privileges', '--single-transaction']
            + argumentos + [str(archivo)]), entorno


def buscar_herramienta(nombre, pg_bin=None, entorno=None):
    """Ruta de pg_dump / pg_restore: la carpeta indicada (--pg-bin o PG_BIN) o, si no, el PATH."""
    entorno = os.environ if entorno is None else entorno
    carpeta = pg_bin or entorno.get('PG_BIN')
    ruta = shutil.which(nombre, path=str(carpeta)) if carpeta else shutil.which(nombre)
    if not ruta:
        raise ErrorCopia(f'No encuentro {nombre}. Instala las herramientas de PostgreSQL (la misma versión que el servidor '
                         f'o más nueva) e indica su carpeta con --pg-bin o con la variable PG_BIN.')
    return ruta


def _explicar(stderr, secreto):
    texto = (stderr or '').strip()
    if secreto:
        texto = texto.replace(secreto, '***')
    if 'server version mismatch' in texto:
        return ('La versión de pg_dump es MÁS ANTIGUA que la del servidor, y pg_dump se niega. Instala las herramientas '
                'de una versión igual o más nueva y pásalas con --pg-bin.\n' + ' '.join(texto.splitlines()[:2]))
    if 'transaction_timeout' in texto:      # pg_restore 17 o más nuevo contra un servidor 16 o más antiguo
        return ('La versión de pg_restore es MÁS NUEVA que la del servidor donde restauras, y ese servidor no entiende sus '
                'órdenes. Restaura con las herramientas de PostgreSQL de la MISMA versión que el servidor de destino '
                '(--pg-bin).\n' + ' '.join(texto.splitlines()[:2]))
    return ' '.join(texto.splitlines()[:4]) or 'la herramienta terminó con error sin explicación'


def _correr(ejecutar, argumentos, entorno_extra, secreto):
    resultado = ejecutar(argumentos, env={**os.environ, **entorno_extra}, capture_output=True, text=True)
    if resultado.returncode != 0:
        raise ErrorCopia(f'{Path(argumentos[0]).name} falló: {_explicar(resultado.stderr, secreto)}')
    return resultado


def contar_tablas(url):
    """{tabla: número de filas} de todas las tablas de models.py (0 si la tabla no existe)."""
    motor = create_engine(url, **opciones_motor(url))
    try:
        existentes = set(inspect(motor).get_table_names())
        with motor.connect() as con:
            return {t.name: (con.execute(select(func.count()).select_from(t)).scalar_one() if t.name in existentes else 0)
                    for t in db.metadata.sorted_tables}
    finally:
        motor.dispose()


def podar(carpeta, conservar):
    """Borra las copias más antiguas y deja las `conservar` últimas (el nombre lleva la fecha: orden cronológico)."""
    copias = sorted(Path(carpeta).glob(f'{PREFIJO}*{EXTENSION}'))
    sobran = copias[:-conservar] if conservar > 0 else []
    for copia in sobran:
        copia.unlink()
        Path(str(copia) + SUFIJO_RECUENTOS).unlink(missing_ok=True)
    return sobran


def comprobar_legible(archivo, pg_restore, ejecutar=subprocess.run):
    """pg_restore --list: si la copia está corrupta o vacía, falla aquí y no el día que haga falta."""
    resultado = ejecutar([str(pg_restore), '--list', str(archivo)], capture_output=True, text=True)
    if resultado.returncode != 0 or 'TABLE DATA' not in (resultado.stdout or ''):
        raise ErrorCopia('La copia se ha creado pero no parece legible (pg_restore --list no ve ninguna tabla con datos).')


def hacer_copia(url, carpeta, pg_dump, pg_restore=None, conservar=CONSERVAR, momento=None,
                ejecutar=subprocess.run, contar=contar_tablas, salida=print):
    """pg_dump de la base `url` a un archivo con fecha en `carpeta`. Devuelve la ruta de la copia."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = carpeta / nombre_copia(momento or datetime.now())
    argumentos, entorno = comando_dump(pg_dump, url, archivo)
    _correr(ejecutar, argumentos, entorno, make_url(url).password)
    if not archivo.is_file() or archivo.stat().st_size == 0:
        raise ErrorCopia('pg_dump terminó sin error, pero el archivo de la copia no existe o está vacío.')
    if pg_restore:
        comprobar_legible(archivo, pg_restore, ejecutar)
    recuentos = contar(url)
    Path(str(archivo) + SUFIJO_RECUENTOS).write_text(json.dumps(recuentos, indent=1), encoding='utf-8')
    borradas = podar(carpeta, conservar)
    salida(f'Copia creada: {archivo} ({archivo.stat().st_size / 1024:.0f} KB)')
    salida(f'Filas copiadas: {sum(recuentos.values())} en {len(recuentos)} tablas (anotadas en {archivo.name}{SUFIJO_RECUENTOS})')
    if borradas:
        salida(f'Se han borrado {len(borradas)} copias antiguas (se conservan las últimas {conservar}).')
    return archivo


def _misma_base(url_a, url_b):
    a, b = make_url(url_a), make_url(url_b)
    return (a.host, a.port or 5432, a.database) == (b.host, b.port or 5432, b.database)


def restaurar(archivo, url_destino, pg_restore, url_produccion=None, forzar=False, ejecutar=subprocess.run,
              contar=contar_tablas, salida=print, pedir=input):
    """pg_restore de `archivo` sobre `url_destino`. Devuelve [(tabla, filas_copia, filas_restauradas)]."""
    archivo = Path(archivo)
    if not archivo.is_file():
        raise ErrorCopia(f'No existe el archivo de la copia: {archivo}')
    destino = make_url(url_destino)
    if destino.get_backend_name() not in ('postgresql', 'postgres'):
        raise ErrorCopia('El destino de la restauración tiene que ser una base PostgreSQL.')
    peligroso = destino.host not in HOSTS_LOCALES or (url_produccion and _misma_base(url_destino, url_produccion))
    if peligroso:
        if not forzar:
            raise ErrorCopia('El destino no está en este ordenador o es la misma base que DATABASE_URL: restaurar ahí '
                             'SUSTITUYE sus datos. Ensaya primero en una base local de pruebas. Si de verdad es lo que '
                             'quieres (p. ej. recuperar Neon), añade --forzar.')
        salida(f'ATENCIÓN: se van a SUSTITUIR los datos de {describir_url(url_destino)}')
        if pedir('Escribe SI para continuar: ').strip().upper() != 'SI':
            raise ErrorCopia('Cancelado: no se ha restaurado nada.')

    argumentos, entorno = comando_restore(pg_restore, url_destino, archivo)
    _correr(ejecutar, argumentos, entorno, destino.password)

    restauradas = contar(url_destino)
    ruta_recuentos = Path(str(archivo) + SUFIJO_RECUENTOS)
    esperadas = json.loads(ruta_recuentos.read_text(encoding='utf-8')) if ruta_recuentos.is_file() else None
    if esperadas is None:
        salida(f'AVISO: no encuentro {ruta_recuentos.name}: no se puede comparar con las filas de la copia.')
    resultados = [(tabla, None if esperadas is None else esperadas.get(tabla), filas) for tabla, filas in restauradas.items()]
    if esperadas is not None and any(copia != filas for _, copia, filas in resultados):
        mostrar_recuentos(resultados, salida)
        raise ErrorCopia('La restauración terminó, pero el número de filas NO coincide con el de la copia.')
    return resultados


def mostrar_recuentos(resultados, salida=print):
    ancho = max(len(tabla) for tabla, _, _ in resultados)
    salida(f'{"Tabla".ljust(ancho)}  {"Copia":>7}  {"Restaurada":>10}')
    for tabla, copia, filas in resultados:
        estado = '' if copia is None else ('  OK' if copia == filas else '  DIFERENTE')
        salida(f'{tabla.ljust(ancho)}  {"-" if copia is None else copia:>7}  {filas:>10}{estado}')


def main(argv=None, entorno=None, salida=print, pedir=input, ejecutar=subprocess.run):
    """Devuelve el código de salida: 0 si todo ha ido bien, 1 si no."""
    analizador = argparse.ArgumentParser(description='Copias de seguridad y restauración de PostgreSQL.')
    analizador.add_argument('--pg-bin', help='carpeta con pg_dump y pg_restore (o la variable PG_BIN)')
    analizador.add_argument('--carpeta', help='dónde guardar las copias (por defecto, saludos_copias en tu carpeta personal)')
    analizador.add_argument('--conservar', type=int, default=CONSERVAR, help=f'cuántas copias guardar (por defecto {CONSERVAR})')
    analizador.add_argument('--restaurar', metavar='ARCHIVO', help='restaura esta copia en la base de RESTORE_DATABASE_URL')
    analizador.add_argument('--forzar', action='store_true', help='permite restaurar sobre una base que no es local')
    args = analizador.parse_args(argv)
    entorno = os.environ if entorno is None else entorno

    try:
        if args.conservar < 1:
            raise ErrorCopia('--conservar tiene que ser 1 o más.')
        if args.restaurar:
            destino = (entorno.get('RESTORE_DATABASE_URL') or '').strip()
            if not destino:
                raise ErrorCopia('Falta la variable RESTORE_DATABASE_URL con la URL de la base donde restaurar '
                                 '(una base local de pruebas, para el ensayo).')
            url_destino = url_base_de_datos({'DATABASE_URL': destino}, '')
            url_origen = url_base_de_datos(entorno, '')
            pg_restore = buscar_herramienta('pg_restore', args.pg_bin, entorno)
            salida(f'Copia  : {args.restaurar}')
            salida(f'Destino: {describir_url(url_destino)}')
            resultados = restaurar(args.restaurar, url_destino, pg_restore, None if es_sqlite(url_origen) else url_origen,
                                   args.forzar, ejecutar, salida=salida, pedir=pedir)
            mostrar_recuentos(resultados, salida)
            salida('Restauración terminada: las filas coinciden con las de la copia.')
        else:
            url = url_base_de_datos(entorno, '')
            if es_sqlite(url):
                raise ErrorCopia('Falta la variable DATABASE_URL con la URL de PostgreSQL de la que hacer la copia '
                                 '(para el archivo SQLite local usa backup_bd.py).')
            pg_dump = buscar_herramienta('pg_dump', args.pg_bin, entorno)
            pg_restore = buscar_herramienta('pg_restore', args.pg_bin, entorno)
            salida(f'Base de datos: {describir_url(url)}')
            carpeta = Path(args.carpeta) if args.carpeta else carpeta_por_defecto(entorno)
            hacer_copia(url, carpeta, pg_dump, pg_restore, args.conservar, ejecutar=ejecutar, salida=salida)
    except ErrorCopia as error:
        salida(f'ERROR: {error}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

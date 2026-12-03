"""Pasa los datos de un archivo SQLite (app_salud.db) a una base PostgreSQL (la de Neon o una local).

Uso, en PowerShell y desde la raíz del proyecto:

    $env:DATABASE_URL = 'postgresql://usuario:clave@servidor/basededatos'     # el DESTINO (nunca se sube al repositorio)
    python backend/migrar_sqlite_a_postgres.py --origen backend/app_salud.db --simulacro    # ensayo: no guarda nada
    python backend/migrar_sqlite_a_postgres.py --origen backend/app_salud.db                # de verdad

Condiciones del destino: tiene que tener ya las tablas (las crea la app al arrancar con las migraciones, o
`flask --app app db upgrade`) y estar VACÍO. Si tiene datos, el script se niega: no mezcla ni pisa nada.

Qué hace:
  1. Abre el SQLite en solo lectura (el archivo original no se modifica).
  2. Copia las tablas en un orden que respeta las claves foráneas (primero users, luego lo que depende de ella...).
  3. Reajusta las secuencias de los id autoincrementales de PostgreSQL: si no, el primer registro nuevo daría
     "duplicate key" porque PostgreSQL empezaría a numerar desde 1.
  4. Compara el número de filas de cada tabla (origen / destino). Si algo no coincide, o algo falla, DESHACE todo
     (ROLLBACK) y el destino queda como estaba. Todo ocurre en una sola transacción.
"""
import argparse
import os
import sqlite3
import sys
from pathlib import Path

from sqlalchemy import create_engine, func, inspect, select, text

from config_bd import describir_url, es_sqlite, opciones_motor, url_base_de_datos
from models import db

LOTE = 500      # filas que se copian de una vez


class ErrorMigracion(RuntimeError):
    """Algo impide o ha estropeado la copia. El mensaje se escribe tal cual al usuario."""


def motor_sqlite_solo_lectura(ruta):
    """Motor sobre el archivo SQLite abierto en solo lectura (mode=ro): imposible modificarlo por error."""
    ruta = Path(ruta).resolve()
    if not ruta.is_file():
        raise ErrorMigracion(f'No existe el archivo de origen: {ruta}')
    uri = ruta.as_uri() + '?mode=ro'
    return create_engine('sqlite://', creator=lambda: sqlite3.connect(uri, uri=True))


def _contar(con, tabla):
    return con.execute(select(func.count()).select_from(tabla)).scalar_one()


def _copiar_tabla(tabla, con_origen, con_destino, columnas_origen, salida):
    """Copia las filas de una tabla. Un origen antiguo puede no tener alguna columna: se usan las que tiene y
    las demás reciben su valor por defecto. Devuelve cuántas filas se han copiado."""
    comunes = [c for c in tabla.columns if c.name in columnas_origen]
    faltan = [c.name for c in tabla.columns if c.name not in columnas_origen]
    if faltan:
        salida(f'  AVISO {tabla.name}: el origen no tiene las columnas {", ".join(faltan)} (reciben su valor por defecto)')
    copiadas = 0
    resultado = con_origen.execute(select(*comunes)).mappings()
    while True:
        lote = resultado.fetchmany(LOTE)
        if not lote:
            return copiadas
        con_destino.execute(tabla.insert(), [dict(fila) for fila in lote])
        copiadas += len(lote)


def _reajustar_secuencias(con, tablas):
    """PostgreSQL: que el siguiente id automático sea MAX(id) + 1 (o 1 si la tabla está vacía)."""
    for tabla in tablas:
        clave = list(tabla.primary_key.columns)
        if len(clave) != 1 or clave[0].name != 'id':       # p. ej. supervisor_dependiente no tiene id autonumérico
            continue
        con.execute(text(
            f"SELECT setval(pg_get_serial_sequence('{tabla.name}', 'id'), "
            f"COALESCE((SELECT MAX(id) FROM {tabla.name}), 1), "
            f"(SELECT MAX(id) IS NOT NULL FROM {tabla.name}))"))


def migrar(origen, destino, simulacro=False, salida=print):
    """Copia todas las tablas de models.py del motor `origen` al motor `destino`.

    Devuelve [(tabla, filas_origen, filas_destino)]. Lanza ErrorMigracion si el destino no está preparado o si
    algo no cuadra, y en ese caso el destino no cambia. Con simulacro=True hace todo y al final deshace.
    """
    tablas = db.metadata.sorted_tables      # ya ordenadas por dependencias de claves foráneas
    en_origen = set(inspect(origen).get_table_names())
    en_destino = set(inspect(destino).get_table_names())

    sin_esquema = [t.name for t in tablas if t.name not in en_destino]
    if sin_esquema:
        raise ErrorMigracion('Al destino le faltan tablas: ' + ', '.join(sin_esquema) + '. Crea antes el esquema: arranca '
                             'la app una vez con DATABASE_URL apuntando al destino, o ejecuta  flask --app app db upgrade')

    with origen.connect() as con_origen, destino.connect() as con_destino:
        transaccion = con_destino.begin()
        try:
            con_datos = [t.name for t in tablas if _contar(con_destino, t)]
            if con_datos:
                raise ErrorMigracion('El destino NO está vacío (tiene datos en: ' + ', '.join(con_datos) + '). '
                                     'Por seguridad no se copia nada: este script no mezcla ni pisa datos.')

            resultados = []
            for tabla in tablas:
                if tabla.name in en_origen:
                    columnas = {c['name'] for c in inspect(origen).get_columns(tabla.name)}
                    try:
                        _copiar_tabla(tabla, con_origen, con_destino, columnas, salida)
                    except ErrorMigracion:
                        raise
                    except Exception as error:
                        detalle = ' '.join(str(error).splitlines()[:2])
                        raise ErrorMigracion(f'Falló la copia de la tabla {tabla.name}: {detalle}') from error
                    filas_origen = _contar(con_origen, tabla)
                else:
                    salida(f'  AVISO {tabla.name}: el origen no tiene esta tabla (se queda vacía)')
                    filas_origen = 0
                resultados.append((tabla.name, filas_origen, _contar(con_destino, tabla)))

            if destino.dialect.name == 'postgresql':
                _reajustar_secuencias(con_destino, tablas)

            distintas = [nombre for nombre, o, d in resultados if o != d]
            if distintas:
                raise ErrorMigracion('El número de filas no coincide en: ' + ', '.join(distintas) + '. Se deshace todo.')
        except Exception:
            transaccion.rollback()
            raise
        if simulacro:
            transaccion.rollback()
        else:
            transaccion.commit()
    return resultados


def mostrar_resultados(resultados, salida=print):
    ancho = max(len(nombre) for nombre, _, _ in resultados)
    salida(f'{"Tabla".ljust(ancho)}  {"Origen":>7}  {"Destino":>7}')
    for nombre, filas_origen, filas_destino in resultados:
        estado = 'OK' if filas_origen == filas_destino else 'DIFERENTE'
        salida(f'{nombre.ljust(ancho)}  {filas_origen:>7}  {filas_destino:>7}  {estado}')


def main(argv=None, entorno=None, salida=print, pedir=input):
    """Devuelve el código de salida: 0 si todo ha ido bien, 1 si no."""
    analizador = argparse.ArgumentParser(description='Copia los datos de un SQLite a PostgreSQL.')
    analizador.add_argument('--origen', required=True, help='ruta del archivo SQLite, p. ej. backend/app_salud.db')
    analizador.add_argument('--simulacro', action='store_true', help='ensayo completo, pero no se guarda nada')
    analizador.add_argument('--si', action='store_true', help='no pedir confirmación')
    args = analizador.parse_args(argv)
    entorno = os.environ if entorno is None else entorno

    try:
        url = url_base_de_datos(entorno, '')
        if es_sqlite(url):
            raise ErrorMigracion('Falta la variable DATABASE_URL con la URL de PostgreSQL de destino '
                                 '(postgresql://usuario:clave@servidor/basededatos).')
        origen = motor_sqlite_solo_lectura(args.origen)

        salida(f'Origen : {Path(args.origen).resolve()} (solo lectura)')
        salida(f'Destino: {describir_url(url)}' + ('   [SIMULACRO: no se guardará nada]' if args.simulacro else ''))
        if not (args.simulacro or args.si):
            if pedir('Se copiarán los datos al destino. Escribe SI para continuar: ').strip().upper() != 'SI':
                salida('Cancelado: no se ha copiado nada.')
                return 1

        destino = create_engine(url, **opciones_motor(url))
        try:
            resultados = migrar(origen, destino, simulacro=args.simulacro, salida=salida)
        finally:
            origen.dispose()
            destino.dispose()
    except ErrorMigracion as error:
        salida(f'ERROR: {error}')
        return 1
    mostrar_resultados(resultados, salida)
    salida('SIMULACRO terminado: el destino NO ha cambiado.' if args.simulacro
           else 'Migración terminada: los recuentos coinciden y las secuencias están reajustadas.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

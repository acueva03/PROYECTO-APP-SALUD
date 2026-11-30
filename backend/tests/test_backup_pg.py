"""backup_pg.py: copias de seguridad y restauración de PostgreSQL.

Casi todo se prueba con un "pg_dump" falso (no hace falta tener PostgreSQL instalado). La prueba de ida y vuelta
con pg_dump / pg_restore de verdad solo corre con un PostgreSQL de pruebas (TEST_DATABASE_URL) y con las herramientas
de PostgreSQL disponibles (en el PATH o en la carpeta de la variable PG_BIN); si no, se salta.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backup_pg import (ErrorCopia, SUFIJO_RECUENTOS, buscar_herramienta, comando_dump, datos_de_conexion, hacer_copia,
                       main, nombre_copia, podar, restaurar)
from config_bd import es_sqlite, opciones_motor, url_base_de_datos
from entorno_tests import fijar_url_de_tests
from models import Alarm, User, db

URL_DE_TESTS = fijar_url_de_tests()
URL_PG = 'postgresql://usuario:secreto123@servidor.example:5432/basededatos?sslmode=require'
URL_LOCAL = 'postgresql://postgres@127.0.0.1:5432/saludos_restore'


class Ejecutor:
    """Hace de subprocess.run: apunta las llamadas y, si le toca, escribe el archivo de la copia."""

    def __init__(self, codigo=0, stderr='', stdout='; Data for Name: users; TABLE DATA public users'):
        self.codigo, self.stderr, self.stdout, self.llamadas = codigo, stderr, stdout, []

    def __call__(self, argumentos, **opciones):
        self.llamadas.append((argumentos, opciones))
        if self.codigo == 0 and '--file' in argumentos:
            Path(argumentos[argumentos.index('--file') + 1]).write_bytes(b'PGDMP-falso')
        return SimpleNamespace(returncode=self.codigo, stderr=self.stderr, stdout=self.stdout)


class BaseCopias(unittest.TestCase):
    def setUp(self):
        self.carpeta = Path(tempfile.mkdtemp())
        self.salida = []

    def tearDown(self):
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def escribir(self, texto):
        self.salida.append(texto)


class TestComandos(unittest.TestCase):
    def test_el_nombre_de_la_copia_lleva_la_fecha(self):
        self.assertEqual(nombre_copia(datetime(2026, 11, 30, 21, 5, 9)), 'saludos_20261130_210509.dump')

    def test_la_contrasena_va_en_el_entorno_y_no_en_la_linea_de_comandos(self):
        argumentos, entorno = datos_de_conexion(URL_PG)
        self.assertNotIn('secreto123', ' '.join(argumentos))
        self.assertEqual(entorno['PGPASSWORD'], 'secreto123')
        self.assertEqual(entorno['PGSSLMODE'], 'require')            # Neon lo exige
        self.assertEqual(argumentos[argumentos.index('--host') + 1], 'servidor.example')
        self.assertEqual(argumentos[argumentos.index('--dbname') + 1], 'basededatos')

    def test_el_comando_de_copia_usa_el_formato_custom(self):
        argumentos, _ = comando_dump('pg_dump', URL_PG, 'C:/copias/x.dump')
        self.assertIn('--format=custom', argumentos)
        self.assertEqual(argumentos[argumentos.index('--file') + 1], 'C:/copias/x.dump')
        self.assertNotIn('secreto123', ' '.join(argumentos))

    def test_una_base_sqlite_no_vale(self):
        with self.assertRaises(ErrorCopia):
            datos_de_conexion('sqlite:///app_salud.db')

    def test_una_herramienta_que_no_existe_da_error_claro(self):
        with self.assertRaises(ErrorCopia) as cm:
            buscar_herramienta('programa_que_no_existe_xyz', None, {})
        self.assertIn('--pg-bin', str(cm.exception))


class TestHacerCopia(BaseCopias):
    def test_crea_la_copia_y_anota_las_filas_de_cada_tabla(self):
        ejecutor = Ejecutor()
        archivo = hacer_copia(URL_PG, self.carpeta, 'pg_dump', momento=datetime(2026, 11, 30, 21, 0, 0), ejecutar=ejecutor,
                              contar=lambda url: {'users': 2, 'alarms': 5}, salida=self.escribir)

        self.assertEqual(archivo.name, 'saludos_20261130_210000.dump')
        self.assertTrue(archivo.is_file())
        recuentos = json.loads(Path(str(archivo) + SUFIJO_RECUENTOS).read_text(encoding='utf-8'))
        self.assertEqual(recuentos, {'users': 2, 'alarms': 5})
        argumentos, opciones = ejecutor.llamadas[0]
        self.assertNotIn('secreto123', ' '.join(argumentos))
        self.assertEqual(opciones['env']['PGPASSWORD'], 'secreto123')

    def test_conserva_solo_las_ultimas_copias(self):
        for dia in range(1, 6):
            hacer_copia(URL_PG, self.carpeta, 'pg_dump', conservar=3, momento=datetime(2026, 11, dia, 10, 0, 0),
                        ejecutar=Ejecutor(), contar=lambda url: {'users': 1}, salida=self.escribir)

        copias = sorted(p.name for p in self.carpeta.glob('*.dump'))
        self.assertEqual(copias, ['saludos_20261103_100000.dump', 'saludos_20261104_100000.dump',
                                  'saludos_20261105_100000.dump'])
        self.assertEqual(len(list(self.carpeta.glob('*' + SUFIJO_RECUENTOS))), 3)      # y sus recuentos también

    def test_podar_no_toca_otros_archivos(self):
        (self.carpeta / 'notas.txt').write_text('mis notas')
        for dia in range(1, 4):
            (self.carpeta / f'saludos_2026110{dia}_100000.dump').write_bytes(b'x')
        borradas = podar(self.carpeta, 1)
        self.assertEqual(len(borradas), 2)
        self.assertTrue((self.carpeta / 'notas.txt').is_file())

    def test_la_version_antigua_de_pg_dump_se_explica(self):
        ejecutor = Ejecutor(codigo=1, stderr='pg_dump: error: aborting because of server version mismatch\n'
                                              'pg_dump: detail: server version: 17.5; pg_dump version: 16.16')
        with self.assertRaises(ErrorCopia) as cm:
            hacer_copia(URL_PG, self.carpeta, 'pg_dump', ejecutar=ejecutor, contar=lambda url: {}, salida=self.escribir)
        self.assertIn('MÁS ANTIGUA', str(cm.exception))
        self.assertNotIn('secreto123', str(cm.exception))

    def test_un_fallo_de_pg_dump_no_deja_la_contrasena_en_el_mensaje(self):
        ejecutor = Ejecutor(codigo=1, stderr='fallo de autenticación con la contraseña secreto123')
        with self.assertRaises(ErrorCopia) as cm:
            hacer_copia(URL_PG, self.carpeta, 'pg_dump', ejecutar=ejecutor, contar=lambda url: {}, salida=self.escribir)
        self.assertNotIn('secreto123', str(cm.exception))

    def test_una_copia_ilegible_se_detecta_al_momento(self):
        ejecutor = Ejecutor(stdout='')                      # pg_restore --list no ve ninguna tabla
        with self.assertRaises(ErrorCopia) as cm:
            hacer_copia(URL_PG, self.carpeta, 'pg_dump', 'pg_restore', ejecutar=ejecutor, contar=lambda url: {},
                        salida=self.escribir)
        self.assertIn('no parece legible', str(cm.exception))


class TestRestaurar(BaseCopias):
    def crear_copia(self, recuentos):
        archivo = self.carpeta / 'saludos_20261130_210000.dump'
        archivo.write_bytes(b'PGDMP-falso')
        Path(str(archivo) + SUFIJO_RECUENTOS).write_text(json.dumps(recuentos), encoding='utf-8')
        return archivo

    def test_restaura_en_una_base_local_y_compara_las_filas(self):
        archivo = self.crear_copia({'users': 2, 'alarms': 5})
        ejecutor = Ejecutor()

        resultados = restaurar(archivo, URL_LOCAL, 'pg_restore', ejecutar=ejecutor,
                               contar=lambda url: {'users': 2, 'alarms': 5}, salida=self.escribir)

        self.assertEqual(resultados, [('users', 2, 2), ('alarms', 5, 5)])
        argumentos, _ = ejecutor.llamadas[0]
        self.assertIn('--single-transaction', argumentos)       # todo o nada

    def test_si_las_filas_no_coinciden_da_error(self):
        archivo = self.crear_copia({'users': 2})
        with self.assertRaises(ErrorCopia) as cm:
            restaurar(archivo, URL_LOCAL, 'pg_restore', ejecutar=Ejecutor(), contar=lambda url: {'users': 1},
                      salida=self.escribir)
        self.assertIn('NO coincide', str(cm.exception))

    def test_se_niega_a_restaurar_en_una_base_que_no_es_local(self):
        archivo = self.crear_copia({'users': 1})
        ejecutor = Ejecutor()
        with self.assertRaises(ErrorCopia) as cm:
            restaurar(archivo, URL_PG, 'pg_restore', ejecutar=ejecutor, contar=lambda url: {}, salida=self.escribir)
        self.assertIn('--forzar', str(cm.exception))
        self.assertEqual(ejecutor.llamadas, [])                 # ni siquiera lo intentó

    def test_se_niega_a_restaurar_sobre_la_base_de_produccion_aunque_sea_local(self):
        archivo = self.crear_copia({'users': 1})
        with self.assertRaises(ErrorCopia):
            restaurar(archivo, URL_LOCAL, 'pg_restore', url_produccion=URL_LOCAL, ejecutar=Ejecutor(),
                      contar=lambda url: {}, salida=self.escribir)

    def test_con_forzar_pide_confirmacion(self):
        archivo = self.crear_copia({'users': 1})
        ejecutor = Ejecutor()
        with self.assertRaises(ErrorCopia) as cm:
            restaurar(archivo, URL_PG, 'pg_restore', forzar=True, ejecutar=ejecutor, contar=lambda url: {},
                      salida=self.escribir, pedir=lambda _: 'no')
        self.assertIn('Cancelado', str(cm.exception))
        self.assertEqual(ejecutor.llamadas, [])
        self.assertNotIn('secreto123', '\n'.join(self.salida))

        restaurar(archivo, URL_PG, 'pg_restore', forzar=True, ejecutar=Ejecutor(), contar=lambda url: {'users': 1},
                  salida=self.escribir, pedir=lambda _: 'SI')   # con "SI" sí restaura

    def test_un_archivo_que_no_existe_da_error(self):
        with self.assertRaises(ErrorCopia):
            restaurar(self.carpeta / 'no_existe.dump', URL_LOCAL, 'pg_restore', ejecutar=Ejecutor(),
                      contar=lambda url: {}, salida=self.escribir)

    def test_un_pg_restore_mas_nuevo_que_el_servidor_se_explica(self):
        archivo = self.crear_copia({'users': 1})
        ejecutor = Ejecutor(codigo=1, stderr='pg_restore: error: could not execute query: ERROR:  unrecognized '
                                              'configuration parameter "transaction_timeout"\n'
                                              'Command was: SET transaction_timeout = 0;')
        with self.assertRaises(ErrorCopia) as cm:
            restaurar(archivo, URL_LOCAL, 'pg_restore', ejecutar=ejecutor, contar=lambda url: {}, salida=self.escribir)
        self.assertIn('MÁS NUEVA', str(cm.exception))
        self.assertIn('--pg-bin', str(cm.exception))


class TestLineaDeComandos(BaseCopias):
    def ejecutar(self, argumentos, entorno):
        return main(argumentos, entorno=entorno, salida=self.escribir, pedir=lambda _: 'SI')

    def test_sin_database_url_se_niega(self):
        self.assertEqual(self.ejecutar([], {}), 1)
        self.assertIn('DATABASE_URL', '\n'.join(self.salida))

    def test_restaurar_sin_destino_se_niega(self):
        self.assertEqual(self.ejecutar(['--restaurar', 'x.dump', '--pg-bin', str(self.carpeta)], {}), 1)

    def test_conservar_cero_se_niega(self):
        self.assertEqual(self.ejecutar(['--conservar', '0'], {'DATABASE_URL': URL_PG}), 1)


def _herramientas():
    carpeta = os.environ.get('PG_BIN')
    pg_dump = shutil.which('pg_dump', path=carpeta) if carpeta else shutil.which('pg_dump')
    pg_restore = shutil.which('pg_restore', path=carpeta) if carpeta else shutil.which('pg_restore')
    return pg_dump, pg_restore


PG_DUMP, PG_RESTORE = _herramientas()


def version_de(herramienta):
    """Versión principal de pg_dump / pg_restore: 'pg_restore (PostgreSQL) 16.16' -> 16."""
    texto = subprocess.run([herramienta, '--version'], capture_output=True, text=True).stdout
    return int(re.search(r'\(PostgreSQL\)\s+(\d+)', texto).group(1))


def version_del_servidor(url):
    motor = create_engine(url, **opciones_motor(url))
    try:
        with motor.connect() as con:
            return int(con.execute(text('SHOW server_version_num')).scalar_one()) // 10000
    finally:
        motor.dispose()


@unittest.skipIf(es_sqlite(URL_DE_TESTS) or not (PG_DUMP and PG_RESTORE),
                 'Solo con PostgreSQL de pruebas (TEST_DATABASE_URL) y pg_dump / pg_restore disponibles (PATH o PG_BIN)')
class TestIdaYVueltaConPostgreSQL(BaseCopias):
    """Copia y restauración de verdad: lo que se restaura tiene que ser lo que se copió."""

    BASE_RESTAURADA = 'saludos_restaurada_test'

    def setUp(self):
        url = url_base_de_datos({'DATABASE_URL': URL_DE_TESTS}, '')
        servidor, herramienta = version_del_servidor(url), version_de(PG_RESTORE)
        if herramienta > servidor:          # no se puede restaurar con una pg_restore más nueva que el servidor
            self.skipTest(f'pg_restore {herramienta} es más nueva que el PostgreSQL de pruebas ({servidor}): '
                          f'usa las herramientas de la versión {servidor} (variable PG_BIN)')
        super().setUp()
        self.url = url
        self.motor = create_engine(self.url, **opciones_motor(self.url))
        db.metadata.drop_all(self.motor)
        db.metadata.create_all(self.motor)
        with Session(self.motor) as sesion:
            maria = User(nombre='María', username='maria', rol='dependiente')
            sesion.add(maria)
            sesion.commit()
            sesion.add_all([Alarm(user_id=maria.id, titulo='Pastilla', hora='08:00'),
                            Alarm(user_id=maria.id, titulo='Agua', hora='10:00')])
            sesion.commit()
        self.url_restaurada = make_url(self.url).set(database=self.BASE_RESTAURADA).render_as_string(hide_password=False)
        self._recrear_base_restaurada()

    def _recrear_base_restaurada(self):
        mantenimiento = create_engine(make_url(self.url).set(database='postgres'), isolation_level='AUTOCOMMIT')
        with mantenimiento.connect() as con:
            con.execute(text(f'DROP DATABASE IF EXISTS {self.BASE_RESTAURADA}'))
            con.execute(text(f'CREATE DATABASE {self.BASE_RESTAURADA}'))
        mantenimiento.dispose()

    def tearDown(self):
        db.metadata.drop_all(self.motor)
        self.motor.dispose()
        mantenimiento = create_engine(make_url(self.url).set(database='postgres'), isolation_level='AUTOCOMMIT')
        with mantenimiento.connect() as con:
            con.execute(text(f'DROP DATABASE IF EXISTS {self.BASE_RESTAURADA}'))
        mantenimiento.dispose()
        super().tearDown()

    def test_lo_que_se_restaura_es_lo_que_se_copio(self):
        archivo = hacer_copia(self.url, self.carpeta, PG_DUMP, PG_RESTORE, salida=self.escribir)

        resultados = restaurar(archivo, self.url_restaurada, PG_RESTORE, salida=self.escribir)

        filas = {tabla: (copia, restauradas) for tabla, copia, restauradas in resultados}
        self.assertEqual(filas['users'], (1, 1))
        self.assertEqual(filas['alarms'], (2, 2))
        self.assertTrue(all(copia == restauradas for copia, restauradas in filas.values()))
        motor = create_engine(self.url_restaurada, **opciones_motor(self.url_restaurada))
        with Session(motor) as sesion:
            self.assertEqual(sorted(a.titulo for a in sesion.query(Alarm).all()), ['Agua', 'Pastilla'])
        motor.dispose()


if __name__ == '__main__':
    unittest.main()

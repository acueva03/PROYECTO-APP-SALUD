"""Script migrar_sqlite_a_postgres.py: copia segura de un SQLite antiguo a otra base.

Casi todo se prueba con dos SQLite temporales (origen y destino). La parte propia de PostgreSQL (reajustar las
secuencias de los id) solo corre en el trabajo del CI con PostgreSQL, o en un PostgreSQL local de pruebas.
"""
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config_bd import es_sqlite, opciones_motor, url_base_de_datos
from entorno_tests import fijar_url_de_tests
from migrar_sqlite_a_postgres import ErrorMigracion, main, migrar, motor_sqlite_solo_lectura
from models import Alarm, PesoRegistro, RegistroToma, User, db, supervisor_dependiente

URL_DE_TESTS = fijar_url_de_tests()          # SQLite en memoria, o el PostgreSQL de pruebas del CI


def tablas_con_filas(motor):
    with motor.connect() as con:
        return {t.name: con.execute(t.select()).fetchall() for t in db.metadata.sorted_tables}


def cargar_datos_de_ejemplo(motor):
    """Unos datos como los de un app_salud.db real. El id 7 comprueba que las secuencias se reajustan."""
    with motor.begin() as con:
        con.execute(User.__table__.insert(), [
            {'id': 1, 'nombre': 'Alberto', 'username': 'alberto', 'rol': 'supervisor'},
            {'id': 7, 'nombre': 'María', 'username': 'maria', 'rol': 'dependiente'}])
        con.execute(Alarm.__table__.insert(), [
            {'id': 1, 'user_id': 7, 'titulo': 'Pastilla', 'hora': '08:00', 'es_repetitiva': True, 'activa': True,
             'eliminada': False, 'ultima_vez_sono': datetime(2026, 11, 30, 8, 0, 5), 'eliminada_en': None},
            {'id': 2, 'user_id': 7, 'titulo': 'Vieja', 'hora': '09:00', 'es_repetitiva': False, 'activa': False,
             'eliminada': True, 'ultima_vez_sono': None, 'eliminada_en': datetime(2026, 11, 1, 10, 0, 0)}])
        con.execute(RegistroToma.__table__.insert(), [
            {'id': 1, 'alarma_id': 1, 'user_id': 7, 'titulo': 'Pastilla', 'fecha_prevista': '2026-11-30',
             'hora_prevista': '08:00', 'estado': 'CONFIRMADA'}])
        con.execute(PesoRegistro.__table__.insert(), [
            {'id': 1, 'user_id': 7, 'fecha': '2026-11-01', 'kg': 62.5}])
        con.execute(supervisor_dependiente.insert(), [{'supervisor_id': 1, 'dependiente_id': 7}])


class BaseMigrar(unittest.TestCase):
    """Dos SQLite en archivos temporales: el origen con datos y el destino con las tablas vacías."""

    def setUp(self):
        self.carpeta = tempfile.mkdtemp()
        self.ruta_origen = os.path.join(self.carpeta, 'origen.db')
        self.origen = create_engine('sqlite:///' + self.ruta_origen.replace(os.sep, '/'))
        self.destino = create_engine('sqlite:///' + os.path.join(self.carpeta, 'destino.db').replace(os.sep, '/'))
        db.metadata.create_all(self.origen)
        db.metadata.create_all(self.destino)
        cargar_datos_de_ejemplo(self.origen)
        self.salida = []

    def tearDown(self):
        self.origen.dispose()
        self.destino.dispose()
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def escribir(self, texto):
        self.salida.append(texto)


class TestCopia(BaseMigrar):
    def test_copia_todas_las_tablas_y_los_recuentos_coinciden(self):
        resultados = migrar(self.origen, self.destino, salida=self.escribir)

        self.assertEqual({nombre: (o, d) for nombre, o, d in resultados}['users'], (2, 2))
        self.assertTrue(all(o == d for _, o, d in resultados))
        self.assertEqual(tablas_con_filas(self.destino), tablas_con_filas(self.origen))   # mismos datos, no solo mismo número

    def test_conserva_booleanos_y_fechas(self):
        migrar(self.origen, self.destino, salida=self.escribir)
        with Session(self.destino) as sesion:
            vieja = sesion.get(Alarm, 2)
            self.assertIs(vieja.eliminada, True)
            self.assertIs(vieja.activa, False)
            self.assertEqual(vieja.eliminada_en, datetime(2026, 11, 1, 10, 0, 0))
            self.assertEqual(sesion.get(Alarm, 1).ultima_vez_sono, datetime(2026, 11, 30, 8, 0, 5))

    def test_el_origen_se_abre_en_solo_lectura(self):
        solo_lectura = motor_sqlite_solo_lectura(self.ruta_origen)
        with solo_lectura.connect() as con:
            self.assertEqual(con.execute(text('SELECT COUNT(*) FROM users')).scalar_one(), 2)
            with self.assertRaises(Exception):
                con.execute(text("INSERT INTO users (nombre, rol) VALUES ('X', 'dependiente')"))
        solo_lectura.dispose()

    def test_un_archivo_de_origen_que_no_existe_da_error_claro(self):
        with self.assertRaises(ErrorMigracion) as cm:
            motor_sqlite_solo_lectura(os.path.join(self.carpeta, 'no_existe.db'))
        self.assertIn('No existe', str(cm.exception))


class TestSeguridad(BaseMigrar):
    def test_un_destino_con_datos_se_rechaza_y_no_cambia(self):
        with self.destino.begin() as con:
            con.execute(User.__table__.insert(), [{'id': 99, 'nombre': 'Previo', 'rol': 'dependiente'}])

        with self.assertRaises(ErrorMigracion) as cm:
            migrar(self.origen, self.destino, salida=self.escribir)

        self.assertIn('NO está vacío', str(cm.exception))
        with self.destino.connect() as con:
            self.assertEqual(con.execute(text('SELECT id FROM users')).scalars().all(), [99])

    def test_si_los_recuentos_no_coinciden_se_deshace_todo(self):
        # Un disparador del destino descarta en silencio las filas de pesos: el origen tiene 1 y el destino 0
        with self.destino.begin() as con:
            con.execute(text('CREATE TRIGGER descarta BEFORE INSERT ON pesos BEGIN SELECT RAISE(IGNORE); END'))

        with self.assertRaises(ErrorMigracion) as cm:
            migrar(self.origen, self.destino, salida=self.escribir)

        self.assertIn('pesos', str(cm.exception))
        self.assertEqual(sum(len(filas) for filas in tablas_con_filas(self.destino).values()), 0)   # ROLLBACK: nada

    def test_un_error_al_copiar_deshace_todo_y_dice_la_tabla(self):
        # Un disparador del destino rechaza los pesos: falla a mitad de la copia, cuando users ya estaba copiada
        with self.destino.begin() as con:
            con.execute(text("CREATE TRIGGER rechaza BEFORE INSERT ON pesos BEGIN SELECT RAISE(ABORT, 'peso no admitido'); END"))

        with self.assertRaises(ErrorMigracion) as cm:
            migrar(self.origen, self.destino, salida=self.escribir)

        self.assertIn('pesos', str(cm.exception))
        self.assertEqual(sum(len(filas) for filas in tablas_con_filas(self.destino).values()), 0)

    def test_simulacro_hace_todo_pero_no_guarda_nada(self):
        resultados = migrar(self.origen, self.destino, simulacro=True, salida=self.escribir)

        self.assertEqual({nombre: (o, d) for nombre, o, d in resultados}['alarms'], (2, 2))   # lo habría copiado...
        self.assertEqual(sum(len(filas) for filas in tablas_con_filas(self.destino).values()), 0)   # ...pero no lo guarda

    def test_un_destino_sin_tablas_da_error_claro(self):
        vacio = create_engine('sqlite:///' + os.path.join(self.carpeta, 'vacio.db').replace(os.sep, '/'))
        with self.assertRaises(ErrorMigracion) as cm:
            migrar(self.origen, vacio, salida=self.escribir)
        vacio.dispose()
        self.assertIn('faltan tablas', str(cm.exception))
        self.assertIn('flask --app app db upgrade', str(cm.exception))


class TestOrigenAntiguo(BaseMigrar):
    """Un app_salud.db de un sprint anterior: le faltan tablas y columnas."""

    def setUp(self):
        super().setUp()
        self.origen.dispose()                   # se sustituye el origen completo por uno antiguo
        antiguo = os.path.join(self.carpeta, 'antiguo.db')
        self.origen = create_engine('sqlite:///' + antiguo.replace(os.sep, '/'))
        with self.origen.begin() as con:
            con.execute(text('CREATE TABLE users (id INTEGER PRIMARY KEY, nombre VARCHAR(100), rol VARCHAR(20))'))
            con.execute(text("INSERT INTO users (id, nombre, rol) VALUES (3, 'Luis', 'dependiente')"))
            con.execute(text('CREATE TABLE alarms (id INTEGER PRIMARY KEY, user_id INTEGER, titulo VARCHAR(100), '
                             'hora VARCHAR(5))'))
            con.execute(text("INSERT INTO alarms (id, user_id, titulo, hora) VALUES (1, 3, 'Agua', '10:00')"))

    def test_las_tablas_y_columnas_que_faltan_no_impiden_la_copia(self):
        resultados = {nombre: (o, d) for nombre, o, d in migrar(self.origen, self.destino, salida=self.escribir)}

        self.assertEqual(resultados['users'], (1, 1))
        self.assertEqual(resultados['alarms'], (1, 1))
        self.assertEqual(resultados['checkins'], (0, 0))              # tabla que el origen no tenía
        with Session(self.destino) as sesion:
            self.assertIs(sesion.get(Alarm, 1).eliminada, False)       # columna que el origen no tenía: valor por defecto
        self.assertTrue(any('eliminada' in linea for linea in self.salida))     # y se avisa
        self.assertTrue(any('checkins' in linea for linea in self.salida))


class TestLineaDeComandos(BaseMigrar):
    URL_PG = 'postgresql://usuario:secreto123@servidor.example/basededatos'

    def ejecutar(self, argumentos, entorno, respuesta='SI'):
        return main(argumentos, entorno=entorno, salida=self.escribir, pedir=lambda _: respuesta)

    def test_sin_database_url_se_niega(self):
        self.assertEqual(self.ejecutar(['--origen', self.ruta_origen], {}), 1)
        self.assertIn('DATABASE_URL', '\n'.join(self.salida))

    def test_un_destino_sqlite_se_niega(self):
        self.assertEqual(self.ejecutar(['--origen', self.ruta_origen], {'DATABASE_URL': 'sqlite:///otra.db'}), 1)

    def test_un_origen_que_no_existe_se_niega(self):
        codigo = self.ejecutar(['--origen', os.path.join(self.carpeta, 'nada.db')], {'DATABASE_URL': self.URL_PG})
        self.assertEqual(codigo, 1)
        self.assertIn('No existe', '\n'.join(self.salida))

    def test_pide_confirmacion_y_no_enseña_la_contrasena(self):
        codigo = self.ejecutar(['--origen', self.ruta_origen], {'DATABASE_URL': self.URL_PG}, respuesta='no')
        texto = '\n'.join(self.salida)
        self.assertEqual(codigo, 1)
        self.assertIn('Cancelado', texto)
        self.assertIn('servidor.example', texto)
        self.assertNotIn('secreto123', texto)


@unittest.skipIf(es_sqlite(URL_DE_TESTS), 'Solo con PostgreSQL (TEST_DATABASE_URL): reajusta las secuencias de los id')
class TestSecuenciasPostgreSQL(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.mkdtemp()
        self.ruta_origen = os.path.join(self.carpeta, 'origen.db')
        self.origen = create_engine('sqlite:///' + self.ruta_origen.replace(os.sep, '/'))
        db.metadata.create_all(self.origen)
        cargar_datos_de_ejemplo(self.origen)
        url = url_base_de_datos({'DATABASE_URL': URL_DE_TESTS}, '')     # añade el driver psycopg2, como hace la app
        self.destino = create_engine(url, **opciones_motor(url))
        db.metadata.drop_all(self.destino)
        db.metadata.create_all(self.destino)

    def tearDown(self):
        db.metadata.drop_all(self.destino)
        self.destino.dispose()
        self.origen.dispose()
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def test_el_siguiente_id_es_el_maximo_mas_uno(self):
        migrar(self.origen, self.destino, salida=lambda _: None)

        # Sin reajustar las secuencias, PostgreSQL daría id=1 y fallaría con "duplicate key" (el 1 ya existe)
        with Session(self.destino) as sesion:
            nuevo = User(nombre='Nueva', username='nueva', rol='dependiente')
            sesion.add(nuevo)
            sesion.commit()
            self.assertEqual(nuevo.id, 8)               # el mayor id copiado era el 7
            alarma = Alarm(user_id=8, titulo='Otra', hora='11:00')
            sesion.add(alarma)
            sesion.commit()
            self.assertEqual(alarma.id, 3)

    def test_una_tabla_vacia_empieza_en_1(self):
        migrar(self.origen, self.destino, salida=lambda _: None)
        from models import CheckIn
        with Session(self.destino) as sesion:
            registro = CheckIn(user_id=7, fecha='2026-11-30')
            sesion.add(registro)
            sesion.commit()
            self.assertEqual(registro.id, 1)

    def test_un_simulacro_no_deja_nada_en_postgresql(self):
        migrar(self.origen, self.destino, simulacro=True, salida=lambda _: None)
        self.assertEqual(sum(len(filas) for filas in tablas_con_filas(self.destino).values()), 0)


if __name__ == '__main__':
    unittest.main()

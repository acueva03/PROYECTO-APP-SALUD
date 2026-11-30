"""Migraciones de Alembic (backend/migrations) y su aplicación al arrancar (migraciones.py).

Cada test usa una base SQLite temporal propia y una mini-app de Flask: no tocan app_salud.db ni la base de los demás tests.
"""
from base_tests import BaseTest      # primero: fija DATABASE_URL de pruebas antes de importar app

import os
import shutil
import tempfile
import unittest

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from flask import Flask
from flask_migrate import Migrate
from sqlalchemy import inspect, text

from app import app as app_real
from esquema import comprobar_esquema
from migraciones import REVISION_INICIAL, TABLA_VERSION, aplicar_migraciones
from models import db, User

CARPETA_MIGRACIONES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'migrations')


def tablas_del_modelo():
    return {t.name for t in db.metadata.sorted_tables}


class BaseMigraciones(unittest.TestCase):
    """Una mini-app con su propia base SQLite en un archivo temporal."""

    def setUp(self):
        self.carpeta = tempfile.mkdtemp()
        ruta = os.path.join(self.carpeta, 'prueba.db').replace(os.sep, '/')
        self.app = Flask('prueba_migraciones')
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + ruta
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(self.app)
        Migrate(self.app, db, directory=CARPETA_MIGRACIONES, render_as_batch=True)
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        db.session.remove()
        db.engine.dispose()
        self.ctx.pop()
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def tablas(self):
        return set(inspect(db.engine).get_table_names())

    def version(self):
        return db.session.execute(text(f'SELECT version_num FROM {TABLA_VERSION}')).scalars().all()


class TestBaseNueva(BaseMigraciones):
    def test_una_base_vacia_se_crea_con_las_migraciones(self):
        aplicar_migraciones()
        self.assertEqual(self.tablas(), tablas_del_modelo() | {TABLA_VERSION})
        self.assertEqual(self.version(), [REVISION_INICIAL])
        comprobar_esquema(db)

    def test_las_migraciones_coinciden_con_models_py(self):
        """Si falla: has cambiado models.py sin crear la migración (flask --app app db migrate)."""
        aplicar_migraciones()
        with db.engine.connect() as con:
            diferencias = compare_metadata(MigrationContext.configure(con), db.metadata)
        self.assertEqual(diferencias, [])

    def test_aplicarlas_dos_veces_no_falla(self):
        aplicar_migraciones()
        aplicar_migraciones()
        self.assertEqual(self.version(), [REVISION_INICIAL])


class TestBaseQueYaExistia(BaseMigraciones):
    """La base de Neon (y los app_salud.db) se crearon antes de las migraciones: tienen tablas pero no alembic_version."""

    def test_se_marca_sin_tocar_los_datos(self):
        db.create_all()                                   # así se creaba la base antes de las migraciones
        db.session.add(User(nombre='María', username='maria', rol='dependiente'))
        db.session.commit()
        self.assertNotIn(TABLA_VERSION, self.tablas())

        aplicar_migraciones()                             # no debe intentar crear tablas que ya existen

        self.assertEqual(self.version(), [REVISION_INICIAL])
        self.assertEqual([u.username for u in User.query.all()], ['maria'])

    def test_una_base_vaciada_conserva_el_control_de_versiones_y_se_reconstruye(self):
        aplicar_migraciones()
        db.drop_all()                                     # quedan alembic_version y ninguna tabla
        self.assertEqual(self.tablas(), {TABLA_VERSION})

        aplicar_migraciones()

        self.assertEqual(self.tablas(), tablas_del_modelo() | {TABLA_VERSION})
        comprobar_esquema(db)


class TestComandos(BaseTest):
    def test_existe_el_comando_para_rellenar_usernames(self):
        self.assertIn('rellenar-usernames', app_real.cli.commands)

    def test_el_comando_da_username_a_quien_no_lo_tiene(self):
        sin_username = User(nombre='Luis', rol='dependiente')
        db.session.add(sin_username)
        db.session.commit()
        resultado = app_real.test_cli_runner().invoke(args=['rellenar-usernames'])
        self.assertEqual(resultado.exit_code, 0, resultado.output)
        db.session.expire_all()
        self.assertEqual(db.session.get(User, sin_username.id).username, 'luis')


if __name__ == '__main__':
    unittest.main()

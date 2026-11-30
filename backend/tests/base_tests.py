import os
import sys

# Asegurar que 'backend' esté en sys.path antes de importar app
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from entorno_tests import fijar_url_de_tests, comprobar_url_de_tests
fijar_url_de_tests()   # SIEMPRE antes de importar app (SQLite en memoria, o PostgreSQL de pruebas si hay TEST_DATABASE_URL)

import unittest
from app import app
from models import db, User


class BaseTest(unittest.TestCase):

    def setUp(self):
        comprobar_url_de_tests(app.config['SQLALCHEMY_DATABASE_URI'])   # los tests borran las tablas: nunca una BD real

        app.config['TESTING'] = True
        self.cliente = app.test_client()
        self.ctx = app.app_context()
        self.ctx.push()
        db.create_all()

        self.maria = User(nombre='María', username='maria', rol='dependiente')
        self.alberto = User(nombre='Alberto', username='alberto', rol='supervisor')
        for u in (self.maria, self.alberto):
            u.set_password('1234')
        self.alberto.dependientes.append(self.maria)
        db.session.add_all([self.maria, self.alberto])
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self, username, password='1234'):
        return self.cliente.post('/login', data={'username': username, 'password': password})
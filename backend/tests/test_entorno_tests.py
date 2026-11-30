import unittest

from sqlalchemy.engine import make_url

from entorno_tests import URL_MEMORIA, comprobar_url_de_tests, con_zona_utc, url_de_tests

PG_LOCAL = 'postgresql://postgres:postgres@localhost:5432/saludos_test'


class TestUrlDeTests(unittest.TestCase):
    """Los tests solo pueden usar SQLite en memoria o una PostgreSQL local de pruebas (db.drop_all() borra todo)."""

    def test_sin_variable_usa_sqlite_en_memoria(self):
        self.assertEqual(url_de_tests({}), URL_MEMORIA)
        self.assertEqual(url_de_tests({'TEST_DATABASE_URL': '   '}), URL_MEMORIA)

    def test_acepta_postgresql_local_de_pruebas(self):
        self.assertEqual(url_de_tests({'TEST_DATABASE_URL': PG_LOCAL}), PG_LOCAL)
        for host in ('localhost', '127.0.0.1'):
            comprobar_url_de_tests(f'postgresql+psycopg2://u:p@{host}/saludos_test')

    def test_rechaza_una_base_en_otro_servidor(self):
        neon = 'postgresql://usuario:secreto@ep-algo.eu-central-1.aws.neon.tech/neondb_test?sslmode=require'
        with self.assertRaises(RuntimeError):
            comprobar_url_de_tests(neon)

    def test_rechaza_una_base_local_que_no_es_de_pruebas(self):
        with self.assertRaises(RuntimeError):
            comprobar_url_de_tests('postgresql://postgres:postgres@localhost:5432/saludos')

    def test_rechaza_sqlite_de_archivo(self):
        with self.assertRaises(RuntimeError):
            comprobar_url_de_tests('sqlite:////ruta/app_salud.db')

    def test_el_error_no_muestra_la_contrasena(self):
        with self.assertRaises(RuntimeError) as cm:
            comprobar_url_de_tests('postgresql://usuario:secreto123@servidor.example/saludos')
        self.assertNotIn('secreto123', str(cm.exception))

    def test_postgresql_se_conecta_en_utc_y_sqlite_no_cambia(self):
        url = con_zona_utc(PG_LOCAL)
        self.assertTrue(url.startswith(PG_LOCAL))
        self.assertEqual(make_url(url).query['options'], '-c timezone=utc')
        self.assertEqual(con_zona_utc(URL_MEMORIA), URL_MEMORIA)

    def test_rechaza_una_url_mal_escrita(self):
        with self.assertRaises(RuntimeError):
            url_de_tests({'TEST_DATABASE_URL': 'esto no es una url'})


if __name__ == '__main__':
    unittest.main()

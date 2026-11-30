"""Base de datos que usan los tests, definida en un único sitio.

Por defecto, SQLite en memoria: es rápida y no toca nunca app_salud.db.
El CI (y quien tenga PostgreSQL en su ordenador) también ejecuta los tests contra PostgreSQL:
para eso se define la variable TEST_DATABASE_URL.

Cada test termina con db.drop_all(), que BORRA todas las tablas. Por eso aquí se rechaza cualquier base
que no sea claramente de pruebas: PostgreSQL solo si está en este mismo ordenador (o en el servicio del CI)
y su nombre contiene "test". Así nadie puede borrar por error la base de Neon ni sus datos locales.
"""
import os

from sqlalchemy.engine import make_url

from config_bd import describir_url

URL_MEMORIA = 'sqlite:///:memory:'
HOSTS_LOCALES = ('localhost', '127.0.0.1', '::1')


def comprobar_url_de_tests(url):
    """Lanza RuntimeError si los tests no deberían usar esta base de datos (no se escribe la contraseña)."""
    try:
        partes = make_url(url)
    except Exception:
        raise RuntimeError('La URL de la base de datos de los tests no es válida.') from None

    motor = partes.get_backend_name()
    if motor == 'sqlite' and partes.database == ':memory:':
        return
    if motor in ('postgresql', 'postgres'):
        es_local = partes.host in HOSTS_LOCALES
        es_de_pruebas = 'test' in (partes.database or '').lower()
        if es_local and es_de_pruebas:
            return
    raise RuntimeError(
        f'¡Los tests apuntan a una BD que no es de pruebas! ({describir_url(url)}). '
        'Solo se admite SQLite en memoria o PostgreSQL en este ordenador con "test" en el nombre de la base.')


def url_de_tests(entorno):
    """La URL que deben usar los tests: TEST_DATABASE_URL si existe y es válida; si no, SQLite en memoria."""
    url = (entorno.get('TEST_DATABASE_URL') or '').strip()
    if not url:
        return URL_MEMORIA
    comprobar_url_de_tests(url)
    return url


def con_zona_utc(url):
    """En PostgreSQL, hace que la sesión de los tests trabaje en UTC.

    La app guarda las fechas en UTC y PostgreSQL, al recibir una fecha con zona horaria en una columna sin zona,
    la convierte a la hora del servidor. Con un PostgreSQL en hora de España (como el de un ordenador personal)
    todo se desplaza 1 hora y fallan los tests de caducidades. Neon y el servicio del CI ya van en UTC.
    """
    partes = make_url(url)
    if partes.get_backend_name() not in ('postgresql', 'postgres'):
        return url
    return partes.update_query_dict({'options': '-c timezone=utc'}).render_as_string(hide_password=False)


def fijar_url_de_tests():
    """Pone DATABASE_URL para los tests. Se llama SIEMPRE antes de importar app."""
    url = con_zona_utc(url_de_tests(os.environ))
    os.environ['DATABASE_URL'] = url
    return url

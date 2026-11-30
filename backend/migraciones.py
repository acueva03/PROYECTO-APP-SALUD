"""Deja la base de datos lista al arrancar la app, con migraciones de Alembic (Flask-Migrate).

- Base nueva y vacía: se crean las tablas ejecutando las migraciones (flask db upgrade).
- Base que ya existía antes de las migraciones (la de Neon, un app_salud.db antiguo): ya tiene el esquema inicial,
  así que se la marca con esa revisión (stamp) SIN tocar sus datos y se aplican las migraciones posteriores.
- Base ya migrada: solo se aplican las migraciones nuevas, si las hay.

Render gratis no tiene "Pre-Deploy Command", por eso las migraciones se aplican aquí, al arrancar.
Con un solo proceso de gunicorn (render.yaml) no hay dos arranques migrando a la vez.
"""
from flask_migrate import stamp, upgrade
from sqlalchemy import inspect, text

from models import db

REVISION_INICIAL = '0001_inicial'       # migrations/versions/0001_inicial_baseline.py
TABLA_VERSION = 'alembic_version'


def aplicar_migraciones():
    """Se llama dentro de app.app_context()."""
    tablas = set(inspect(db.engine).get_table_names())
    if TABLA_VERSION in tablas and 'users' not in tablas:
        # Alguien vació la base a mano (o un test borró las tablas) y quedó el control de versiones:
        # sin tablas, Alembic cree que no falta nada. Se reinicia para que reconstruya el esquema.
        with db.engine.begin() as con:
            con.execute(text(f'DROP TABLE {TABLA_VERSION}'))
        tablas.discard(TABLA_VERSION)
    if 'users' in tablas and TABLA_VERSION not in tablas:
        stamp(revision=REVISION_INICIAL)
    upgrade()

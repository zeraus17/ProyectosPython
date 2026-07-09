# app/db.py
import sqlite3
from flask import current_app, g

def get_db():
    if 'db' not in g:
        # Conectar a la base de datos usando la configuración de 'DATABASE'
        g.db = sqlite3.connect(current_app.config['DATABASE'])
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

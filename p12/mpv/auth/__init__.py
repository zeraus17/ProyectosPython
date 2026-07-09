from flask import Blueprint

register = Blueprint('register', __name__, url_prefix='/register')
login = Blueprint('login', __name__, url_prefix='/login')

from . import register, login  # Importar las rutas de register y login

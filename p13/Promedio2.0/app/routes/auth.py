#Acá es donde se va a definir el Blueprint
from flask import Blueprint

auth_bp = Blueprint('auth', __name__)

#Definir las rutas
@auth_bp.route('/login')
def login():
    return "Página de login"

@auth_bp.route('/logout')
def logout():
    return "Logout exitoso"

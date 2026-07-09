# app/__init__.py
from flask import Flask
from auth import register, login  # Importación absoluta
from routes import products, sales, sheets  # Correcta importación relativa

def create_app():
    """Crea y configura la aplicación Flask."""
    app = Flask(__name__)

    # Configuración de la aplicación (ajusta según tu necesidad)
    app.config.from_mapping(
        SECRET_KEY='mi_clave_secreta',
        DATABASE='db.sqlite',  # Ruta de tu base de datos
    )

    # Registrar los Blueprints
    app.register_blueprint(register)  # Registra el Blueprint de autenticación
    app.register_blueprint(products)  # Registra el Blueprint de productos
    app.register_blueprint(sales)    # Registra el Blueprint de ventas
    app.register_blueprint(sheets)   # Registra el Blueprint de Google Sheets

    return app

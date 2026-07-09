# app.py
from flask import Flask
from routes import products_bp, sales_bp, sheets_bp, register_bp  # Importación desde routes

def create_app():
    app = Flask(__name__)

    # Configuración de la aplicación
    app.config.from_mapping(
        SECRET_KEY='mi_clave_secreta',
        DATABASE='db.sqlite',
    )

    # Registrar los Blueprints
    app.register_blueprint(products_bp)  # Registrar el Blueprint de productos
    app.register_blueprint(sales_bp)  # Registrar el Blueprint de ventas
    app.register_blueprint(sheets_bp)  # Registrar el Blueprint de sheets
    app.register_blueprint(register_bp)  # Registrar el Blueprint de registro

    return app

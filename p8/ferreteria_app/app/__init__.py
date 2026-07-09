from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # Importar blueprints dentro de la función para evitar importaciones circulares
    from app.routes.auth import bp as auth_bp
    from app.routes.productos import bp as productos_bp
    from app.routes.ventas import bp as ventas_bp
    from app.routes.clientes import bp as clientes_bp
    from app.routes.reportes import bp as reportes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(productos_bp)
    app.register_blueprint(ventas_bp)
    app.register_blueprint(clientes_bp)
    app.register_blueprint(reportes_bp)

    return app
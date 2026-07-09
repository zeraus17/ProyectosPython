#Acá es donde se van a registrar los Blueprints
from flask import Flask

def create_app():
    app = Flask(__name__)

    from .routes.auth import auth_bp
    from .routes.products import products_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(products_bp, url_prefix='/api')

    return app

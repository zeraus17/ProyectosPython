from routes.menu import menu_bp
from routes.item import item_bp

def register_blueprints(app):
    app.register_blueprint(menu_bp)
    app.register_blueprint(item_bp)

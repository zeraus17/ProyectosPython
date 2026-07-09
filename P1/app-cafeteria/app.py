from flask import Flask
from db.database import db
from config import Config
from routes import register_blueprints

# Importa los modelos aquí
from models.item import Item
from models.category import Category

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()  # Ahora creará 'categories' antes que 'items'

register_blueprints(app)

if __name__ == "__main__":
    app.run(debug=True)

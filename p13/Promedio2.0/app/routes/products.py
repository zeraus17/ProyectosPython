#Continuamos el blueprints para las rutas de los productos
from flask import Blueprint

products_bp = Blueprint('products', __name__)

@products_bp.route('/products')
def get_products():
    return "Lista de productos"

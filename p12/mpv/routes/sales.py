#Registro de ventas
from flask import Blueprint

# Define el Blueprint para ventas
sales_bp = Blueprint('sales', __name__, url_prefix='/sales')

@sales_bp.route('/', methods=['GET'])
def get_all_sales():
    # Lógica para obtener todas las ventas
    return "Listado de ventas"

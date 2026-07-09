#Integración con Google Sheets
from flask import Blueprint

# Define el Blueprint para la integración con Google Sheets
sheets_bp = Blueprint('sheets', __name__, url_prefix='/sheets')

@sheets_bp.route('/import', methods=['POST'])
def import_from_sheets():
    # Lógica para importar datos desde Google Sheets
    return "Importar desde Sheets"

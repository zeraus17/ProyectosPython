from flask import Blueprint, request, jsonify
from db.database import db
from models.menu import Menu

menu_bp = Blueprint('menu_bp', __name__)

# Obtener todos los menús
@menu_bp.route('/menus', methods=['GET'])
def get_menus():
    menus = Menu.query.all()
    return jsonify([{'id': menu.id, 'name': menu.name, 'description': menu.description} for menu in menus])

# Obtener un menú específico
@menu_bp.route('/menus/<int:id>', methods=['GET'])
def get_menu(id):
    menu = Menu.query.get_or_404(id)
    return jsonify({'id': menu.id, 'name': menu.name, 'description': menu.description})

# Crear un nuevo menú
@menu_bp.route('/menus', methods=['POST'])
def create_menu():
    data = request.get_json()
    new_menu = Menu(name=data['name'], description=data.get('description'))
    db.session.add(new_menu)
    db.session.commit()
    return jsonify({'message': 'Menú creado exitosamente'}), 201

# Editar un menú existente
@menu_bp.route('/menus/<int:id>', methods=['PUT'])
def update_menu(id):
    menu = Menu.query.get_or_404(id)
    data = request.get_json()
    menu.name = data['name']
    menu.description = data.get('description')
    db.session.commit()
    return jsonify({'message': 'Menú actualizado exitosamente'})

# Eliminar un menú
@menu_bp.route('/menus/<int:id>', methods=['DELETE'])
def delete_menu(id):
    menu = Menu.query.get_or_404(id)
    db.session.delete(menu)
    db.session.commit()
    return jsonify({'message': 'Menú eliminado exitosamente'})

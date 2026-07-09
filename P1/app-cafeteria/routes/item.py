from flask import Blueprint, request, jsonify
from db.database import db
from models.item import Item

item_bp = Blueprint('item_bp', __name__)

# Obtener todos los platos
@item_bp.route('/items', methods=['GET'])
def get_items():
    items = Item.query.all()
    return jsonify([{
        'id': item.id,
        'name': item.name,
        'description': item.description,
        'price': item.price,
        'image_url': item.image_url
    } for item in items])

# Obtener un plato específico
@item_bp.route('/items/<int:id>', methods=['GET'])
def get_item(id):
    item = Item.query.get_or_404(id)
    return jsonify({
        'id': item.id,
        'name': item.name,
        'description': item.description,
        'price': item.price,
        'image_url': item.image_url
    })

# Crear un nuevo plato
@item_bp.route('/items', methods=['POST'])
def create_item():
    data = request.get_json()
    new_item = Item(
        name=data['name'],
        description=data.get('description'),
        price=data['price'],
        image_url=data.get('image_url'),
        menu_id=data['menu_id']
    )
    db.session.add(new_item)
    db.session.commit()
    return jsonify({'message': 'Plato creado exitosamente'}), 201

# Editar un plato existente
@item_bp.route('/items/<int:id>', methods=['PUT'])
def update_item(id):
    item = Item.query.get_or_404(id)
    data = request.get_json()
    item.name = data['name']
    item.description = data.get('description')
    item.price = data['price']
    item.image_url = data.get('image_url')
    db.session.commit()
    return jsonify({'message': 'Plato actualizado exitosamente'})

# Eliminar un plato
@item_bp.route('/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    item = Item.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Plato eliminado exitosamente'})

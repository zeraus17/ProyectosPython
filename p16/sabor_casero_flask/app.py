import os
from flask import Flask, render_template, request, jsonify, redirect, url_for
import uuid, json
from pathlib import Path

app = Flask(__name__)
DATA_DIR = Path(__file__).parent / 'data'
DATA_DIR.mkdir(exist_ok=True)
BASE_URL = os.environ.get('BASE_URL', 'http://localhost:5000')  # Cambiar al dominio público al desplegar
BUSINESS_NUMBER = os.environ.get('BUSINESS_NUMBER', '+5491157400516')

MENU = [
    {"id":"canelones",
     "title":"Canelones Caseros",
     "options":"Verdura y Ricota / Ricota y Jamón / Jamón y Mozzarella / Verdura y Pollo",
     "price":"6 x $9.000",
     "note":"Incluye salsa de tomate y blanca",
     "image": "/img/canelones.jpg"
    },
    
    {"id":"sorrentinos",
     "title":"Sorrentinos",
     "options":"Verdura y Ricota / Jamón y Mozzarella",
     "price":"8 unidades x $7.000",
     "image": "/img/sorrentinos.jpeg"
    },
    
    {"id":"empanadas",
     "title":"Empanadas de Pollo",
     "price":"$18.000 la docena",
     "note":"Se entregan listas para hornear",
     "image": "/img/empanadas-de-pollo.jpg"
    },
    
    {"id":"salsas",
     "title":"Salsa Boloñesa",
     "options":"Boloñesa",
     "image": "img/bolognesa.jpg"
    },
    
    {"id":"salsas",
     "title":"Salsa Blanca",
     "options":"Blanca",
     "image": "img/blanca.jpg"
    },
    
    {"id":"menu_semana",
     "title":"Menú semanal",
     "price":"$7.000",
     "note":"Consultar opciones disponibles"
    },
    
    {"id":"postres",
     "title":"Postres Caseros",
     "options":"Flan casero con crema y dulce de leche / Panqueques con dulce de leche / Brownie con helado",
     "image": "img/flan.jpg" 
    }
]

def save_order(order):
    order_id = uuid.uuid4().hex[:10]
    path = DATA_DIR / f"{order_id}.json"
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(order, f, ensure_ascii=False, indent=2)
    return order_id

def load_order(order_id):
    path = DATA_DIR / f"{order_id}.json"
    if not path.exists():
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

@app.route('/')
def index():
    return render_template('index.html', menu=MENU)

@app.route('/create_order', methods=['POST'])
def create_order():
    data = request.get_json()
    # Expected fields: name, phone, items: [{id, title, qty}], comments
    order = {
        'name': data.get('name','').strip(),
        'phone': data.get('phone','').strip(),
        'items': data.get('items', []),
        'comments': data.get('comments','').strip()
    }
    order_id = save_order(order)
    order_link = f"{BASE_URL.rstrip('/')}/pedido?id={order_id}"
    # message for whatsapp
    msg = f"Hola, este es mi pedido: {order_link}"
    wa_url = f"https://wa.me/{BUSINESS_NUMBER.replace('+','') }?text={json.dumps(msg)[1:-1].replace(' ', '%20')}"
    return jsonify({'ok': True, 'order_id': order_id, 'wa_url': wa_url})

@app.route('/pedido')
def pedido_view():
    order_id = request.args.get('id')
    order = load_order(order_id)
    if not order:
        return "Pedido no encontrado", 404
    return render_template('order.html', order=order, order_id=order_id)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')

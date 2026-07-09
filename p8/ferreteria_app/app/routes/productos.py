from flask import Blueprint, render_template, request, redirect, url_for
from app.models import Producto
from app import db
from flask_login import login_required

bp = Blueprint('productos', __name__, url_prefix='/productos')

@bp.route('/')
@login_required
def lista():
    productos = Producto.query.all()
    return render_template('productos/lista.html', productos=productos)

@bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        precio = float(request.form['precio'])
        stock = int(request.form['stock'])
        producto = Producto(nombre=nombre, precio=precio, stock=stock)
        db.session.add(producto)
        db.session.commit()
        return redirect(url_for('productos.lista'))
    return render_template('productos/nuevo.html')
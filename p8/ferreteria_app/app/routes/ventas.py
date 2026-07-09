from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Venta, DetalleVenta, Producto, Cliente
from datetime import datetime

bp = Blueprint('ventas', __name__, url_prefix='/ventas')

@bp.route('/')
def lista():
    ventas = Venta.query.order_by(Venta.fecha.desc()).all()
    return render_template('ventas.html', ventas=ventas)

@bp.route('/registrar', methods=['GET', 'POST'])
def registrar():
    productos = Producto.query.all()
    clientes = Cliente.query.all()

    if request.method == 'POST':
        cliente_id = request.form['cliente']
        fecha = datetime.now()
        total = 0
        venta = Venta(fecha=fecha, cliente_id=cliente_id, total=0)
        db.session.add(venta)
        db.session.commit()

        for producto in productos:
            cantidad = int(request.form.get(f'cantidad_{producto.id}', 0))
            if cantidad > 0:
                detalle = DetalleVenta(
                    venta_id=venta.id,
                    producto_id=producto.id,
                    cantidad=cantidad,
                    precio_unitario=producto.precio
                )
                total += producto.precio * cantidad
                producto.stock -= cantidad
                db.session.add(detalle)

        venta.total = total
        db.session.commit()
        return redirect(url_for('ventas.lista'))

    return render_template('registrar_venta.html', productos=productos, clientes=clientes)
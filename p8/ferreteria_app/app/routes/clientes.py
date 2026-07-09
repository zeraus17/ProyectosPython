from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Cliente

bp = Blueprint('clientes', __name__, url_prefix='/clientes')

@bp.route('/')
def lista():
    clientes = Cliente.query.all()
    return render_template('clientes.html', clientes=clientes)

@bp.route('/agregar', methods=['POST'])
def agregar():
    nombre = request.form['nombre']
    email = request.form['email']
    nuevo = Cliente(nombre=nombre, email=email)
    db.session.add(nuevo)
    db.session.commit()
    return redirect(url_for('clientes.lista'))
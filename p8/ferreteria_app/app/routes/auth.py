from flask import Blueprint, render_template, redirect, request, url_for, flash
from flask_login import login_user, logout_user
from app.models import Usuario
from app import db, login_manager

bp = Blueprint('auth', __name__, url_prefix='/auth')

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        contraseña = request.form['contraseña']
        usuario = Usuario.query.filter_by(email=email, contraseña=contraseña).first()
        if usuario:
            login_user(usuario)
            return redirect(url_for('productos.lista'))
        else:
            flash('Credenciales incorrectas')
    return render_template('login.html')

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
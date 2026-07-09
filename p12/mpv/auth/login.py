"""Crea vista login"""
from flask import session, request, abort, jsonify
from werkzeug.security import check_password_hash
from app.db import get_db
from ... import auth

@auth.post('/login')
def login():
    """Verifica datos enviados y autentica al usuario."""
    form = request.get_json()

    if not form or 'email' not in form or 'password' not in form:
        abort(400, "Se requieren email y contraseña.")

    email = form['email']
    password = form['password']
    db = get_db()
    
    user = db.execute(
        'SELECT * FROM User WHERE Email = ?', (email,)
    ).fetchone()

    if user is None or not check_password_hash(user['Password'], password):
        return jsonify({'error': 'Credenciales incorrectas'}), 401

    # Usando sesiones (si quieres autenticación basada en cookies)
    session.clear()
    session['user_id'] = user['Email']

    return jsonify({'message': 'Inicio de sesión exitoso', 'email': email})

# routes/register.py
from flask import Blueprint, request, jsonify, abort
from werkzeug.security import generate_password_hash
from app.db import get_db

register_bp = Blueprint('register', __name__)

@register_bp.post('/register')
def user_register():
    """Registra usuario en la base de datos."""
    form = request.get_json()
    db = get_db()

    # Verificar si el email ya está registrado
    existing_user = db.execute(
        "SELECT Email FROM User WHERE Email = ?",
        (form['email'],)
    ).fetchone()

    if existing_user:
        abort(400, f"El usuario con {form['email']} ya está registrado.")

    try:
        db.execute(
            """
            INSERT INTO User (Email, Password, Lastname, Firstname, Phone, Role_Name)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (form['email'], generate_password_hash(form['password']),
             form['lastname'], form['name'], form['phone'], form['role'])
        )
        db.commit()
    except Exception as error:
        print("Error:", error)
        abort(500, "Error al registrar el usuario.")
    
    return jsonify({'message': 'Usuario registrado exitosamente', 'email': form['email']})

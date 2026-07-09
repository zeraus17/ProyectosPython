from flask import request, abort, jsonify
from app.db import get_db
from . import register

@register.post('/client')
def register_client():
    """Registra nuevo cliente en base de datos."""
    form = request.get_json()

    if not form or 'email' not in form or 'location' not in form or 'postalCode' not in form:
        abort(400, "Faltan datos obligatorios (email, location, postalCode).")

    db = get_db()

    # Verificar si el cliente ya existe
    existing_client = db.execute(
        "SELECT Email FROM Client WHERE Email = ?",
        (form['email'],)
    ).fetchone()

    if existing_client:
        abort(400, f"Cliente ya registrado con {form['email']}.")

    try:
        db.execute(
            """
            INSERT INTO Client (Email, Location, Postal_Code)
            VALUES (?, ?, ?)
            """,
            (form['email'], form['location'], form['postalCode'])
        )
        db.commit()
    except Exception as error:
        print("Error:", error)
        abort(500, "Error al registrar el cliente.")
    
    return jsonify({'message': 'Cliente registrado exitosamente', 'email': form['email']})

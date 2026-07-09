from os.path import join
from flask import current_app, request, abort, jsonify
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from app.db import get_db
from app.utils import allowed_file, create_directory
from . import register

def save_file(file: FileStorage):
    """Guarda archivo en static/ y retorna path."""
    create_directory("static")
    allowed_extensions = ['jpg', 'png', 'jpeg']
    if not file.filename:
        raise ValueError('Ningún archivo enviado.')
    if file.filename and allowed_file(file.filename, allowed_extensions):
        filename = secure_filename(file.filename)
        file.save(join(current_app.config['UPLOAD_FOLDER'], filename))
        return f"static/{filename}"

@register.post('/business')
def register_restaurant():
    """Registra nuevo restaurant en base de datos."""
    form = request.form  # Para manejar archivos, request.form sigue siendo necesario

    if 'banner' not in request.files:
        abort(400, "Debe subir un archivo de imagen para el banner.")

    banner_file = request.files['banner']
    
    db = get_db()

    # Verificar si el restaurante ya existe por email
    existing_restaurant = db.execute(
        "SELECT Email FROM Restaurant WHERE Email = ?",
        (form['email'],)
    ).fetchone()

    if existing_restaurant:
        abort(400, f"Restaurante ya registrado con {form['email']}.")

    try:
        db.execute(
            """
            INSERT INTO Restaurant (Brand, Location, Location_Name, Category_Name, Email, Banner_Url)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (form['brand'], form['location'],
             form['locationName'], form['category'], form['email'], save_file(banner_file))
        )
        db.commit()
    except Exception as error:
        print("Error:", error)
        abort(500, "Error al registrar el restaurante.")
    
    return jsonify({'message': 'Restaurante registrado exitosamente', 'email': form['email']})

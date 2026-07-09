from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
import os
from werkzeug.utils import secure_filename
from fpdf import FPDF

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
DATABASE = 'productos.db'

# Crear tabla productos
def create_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            codigo TEXT,
            categoria TEXT,
            descripcion TEXT,
            imagen TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Página principal
@app.route('/')
def index():
    create_table()
    query = request.args.get('query', '')
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    if query:
        cursor.execute("SELECT * FROM productos WHERE nombre LIKE ? OR codigo LIKE ?", (f'%{query}%', f'%{query}%'))
    else:
        cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    conn.close()
    return render_template('index.html', productos=productos, query=query)

# Agregar producto
@app.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        codigo = request.form['codigo']
        categoria = request.form['categoria']
        descripcion = request.form['descripcion']
        imagen = request.files['imagen']
        imagen_filename = ''

        if imagen:
            imagen_filename = secure_filename(imagen.filename)
            imagen.save(os.path.join(app.config['UPLOAD_FOLDER'], imagen_filename))

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO productos (nombre, codigo, categoria, descripcion, imagen)
                          VALUES (?, ?, ?, ?, ?)''',
                       (nombre, codigo, categoria, descripcion, imagen_filename))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('nuevo.html')

# Editar producto
@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        codigo = request.form['codigo']
        categoria = request.form['categoria']
        descripcion = request.form['descripcion']
        imagen = request.files['imagen']
        imagen_filename = request.form['imagen_actual']

        if imagen and imagen.filename:
            imagen_filename = secure_filename(imagen.filename)
            imagen.save(os.path.join(app.config['UPLOAD_FOLDER'], imagen_filename))

        cursor.execute('''UPDATE productos SET nombre=?, codigo=?, categoria=?, descripcion=?, imagen=? WHERE id=?''',
                       (nombre, codigo, categoria, descripcion, imagen_filename, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    cursor.execute('SELECT * FROM productos WHERE id=?', (id,))
    producto = cursor.fetchone()
    conn.close()
    return render_template('editar.html', producto=producto)

# Eliminar producto
@app.route('/eliminar/<int:id>', methods=['POST'])
def eliminar(id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM productos WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# Generar remito PDF individual
@app.route('/remito/<int:id>')
def remito(id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM productos WHERE id=?', (id,))
    producto = cursor.fetchone()
    conn.close()

    if not producto:
        return "Producto no encontrado", 404

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, 'Remito de Producto', ln=True, align='C')
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(50, 10, "Campo", 1, 0, 'C')
    pdf.cell(130, 10, "Valor", 1, 1, 'C')

    # Imagen como fila de la tabla
    pdf.set_font("Arial", '', 12)
    pdf.cell(50, 40, "Imagen", 1)
    img_path = os.path.join(app.config['UPLOAD_FOLDER'], producto[5])
    if os.path.exists(img_path):
        x = pdf.get_x()
        y = pdf.get_y()
        pdf.image(img_path, x=x + 2, y=y + 2, w=40)  # Imagen dentro de celda
    pdf.cell(130, 40, "", 1, 1)  # Celda vacía con altura igual

    # Otras filas
    campos = ["ID", "Nombre", "Código", "Categoría", "Descripción"]
    for i, campo in enumerate(campos):
        valor = str(producto[i])
        if campo == "Descripción":
            pdf.cell(50, 10, campo, 1)
            x, y = pdf.get_x(), pdf.get_y()
            pdf.multi_cell(130, 10, valor, border=1)
        else:
            pdf.cell(50, 10, campo, 1)
            pdf.cell(130, 10, valor, 1, 1)

    pdf_output = f'static/remito_{id}.pdf'
    pdf.output(pdf_output)
    return send_file(pdf_output, as_attachment=True)


# Exportar todos los productos a PDF
@app.route('/exportar_pdf')
def exportar_pdf():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM productos')
    productos = cursor.fetchall()
    conn.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, 'Listado de Productos', ln=True, align='C')
    pdf.ln(10)

    for p in productos:
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(40, 10, 'Nombre:', 0)
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, p[1], ln=True)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(40, 10, 'Código:', 0)
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, p[2], ln=True)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(40, 10, 'Categoría:', 0)
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, p[3], ln=True)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(40, 10, 'Descripción:', 0)
        pdf.set_font("Arial", '', 12)
        pdf.multi_cell(0, 10, p[4])
        pdf.ln(5)

    output_path = 'static/productos_listado.pdf'
    pdf.output(output_path)
    return send_file(output_path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)

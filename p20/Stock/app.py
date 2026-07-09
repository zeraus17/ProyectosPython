from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
import os
from fpdf import FPDF
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from urllib.parse import quote

app = Flask(__name__)
DB_NAME = 'productos.db'
CREDENTIALS_FILE = 'credentials.json'
DRIVE_FOLDER_ID = '1dGHbckAxDAjH3CociYWZsMxJAbOU-pbb'

# ------------------------ BASE DE DATOS ------------------------

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            imagen TEXT,
            nombre TEXT NOT NULL,
            dispositivo TEXT,
            marca TEXT,
            modelo TEXT,
            estado TEXT DEFAULT 'En Stock',
            fecha_ingreso TEXT DEFAULT CURRENT_DATE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT,
            telefono TEXT,
            email TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS proveedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            cliente TEXT NOT NULL,
            producto TEXT NOT NULL,
            monto REAL NOT NULL,
            observaciones TEXT
        )
    ''')

    conn.commit()
    conn.close()

# ------------------------ GOOGLE DRIVE ------------------------

def subir_a_drive(local_path, filename):
    SCOPES = ['https://www.googleapis.com/auth/drive.file']
    creds = service_account.Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    service = build('drive', 'v3', credentials=creds)

    file_metadata = {'name': filename, 'parents': [DRIVE_FOLDER_ID]}
    media = MediaFileUpload(local_path, mimetype='application/pdf')
    file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()

    file_id = file.get('id')
    service.permissions().create(fileId=file_id, body={'role': 'reader', 'type': 'anyone'}).execute()

    return f"https://drive.google.com/file/d/{file_id}/view?usp=sharing"

# ------------------------ REMITO ------------------------

def generar_remito(fecha, cliente, producto, monto, observaciones):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "REMITO", ln=True, align="C")
    pdf.set_font("Arial", "", 12)
    pdf.ln(10)
    pdf.cell(0, 10, f"Fecha: {fecha}", ln=True)
    pdf.cell(0, 10, f"Cliente: {cliente}", ln=True)
    pdf.cell(0, 10, f"Producto: {producto}", ln=True)
    pdf.cell(0, 10, f"Monto: ${monto}", ln=True)
    pdf.multi_cell(0, 10, f"Observaciones: {observaciones}")

    if not os.path.exists('static/remitos'):
        os.makedirs('static/remitos')

    safe_cliente = cliente.replace(" ", "_")
    filename = f"static/remitos/remito_{safe_cliente}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    pdf.output(filename)
    return filename

# ------------------------ RUTAS ------------------------

@app.route('/')
def index():
    return redirect(url_for('productos'))

# ----- Productos -----
@app.route('/productos')
def productos():
    conn = get_db_connection()
    productos = conn.execute('SELECT * FROM productos').fetchall()
    conn.close()
    return render_template('productos.html', productos=productos)

@app.route('/productos/nuevo', methods=['GET', 'POST'])
def nuevo_producto():
    if request.method == 'POST':
        nombre = request.form['nombre']
        dispositivo = request.form['dispositivo']
        marca = request.form['marca']
        modelo = request.form['modelo']
        estado = request.form['estado']
        imagen = request.form['imagen']

        conn = get_db_connection()
        conn.execute('INSERT INTO productos (imagen, nombre, dispositivo, marca, modelo, estado) VALUES (?, ?, ?, ?, ?, ?)',
                     (imagen, nombre, dispositivo, marca, modelo, estado))
        conn.commit()
        conn.close()
        return redirect(url_for('productos'))

    return render_template('nuevo_producto.html')

@app.route('/productos/editar/<int:id>', methods=['GET', 'POST'])
def editar_producto(id):
    conn = get_db_connection()
    producto = conn.execute('SELECT * FROM productos WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        dispositivo = request.form['dispositivo']
        marca = request.form['marca']
        modelo = request.form['modelo']
        estado = request.form['estado']
        imagen = request.form['imagen']

        conn.execute('''
            UPDATE productos
            SET imagen = ?, nombre = ?, dispositivo = ?, marca = ?, modelo = ?, estado = ?
            WHERE id = ?
        ''', (imagen, nombre, dispositivo, marca, modelo, estado, id))
        conn.commit()
        conn.close()
        return redirect(url_for('productos'))

    conn.close()
    return render_template('editar_producto.html', producto=producto)


@app.route('/productos/eliminar/<int:id>')
def eliminar_producto(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM productos WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('productos'))

# ----- Clientes -----
@app.route('/clientes')
def clientes():
    conn = get_db_connection()
    clientes = conn.execute('SELECT * FROM clientes').fetchall()
    conn.close()
    return render_template('clientes.html', clientes=clientes)

@app.route('/clientes/nuevo', methods=['GET', 'POST'])
def nuevo_cliente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        direccion = request.form['direccion']
        telefono = request.form['telefono']
        email = request.form['email']

        conn = get_db_connection()
        conn.execute('INSERT INTO clientes (nombre, direccion, telefono, email) VALUES (?, ?, ?, ?)',
                     (nombre, direccion, telefono, email))
        conn.commit()
        conn.close()
        return redirect(url_for('clientes'))

    return render_template('nuevo_cliente.html')

@app.route('/clientes/editar/<int:id>', methods=['GET', 'POST'])
def editar_cliente(id):
    conn = get_db_connection()
    cliente = conn.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        direccion = request.form['direccion']
        telefono = request.form['telefono']
        email = request.form['email']

        conn.execute('''
            UPDATE clientes
            SET nombre = ?, direccion = ?, telefono = ?, email = ?
            WHERE id = ?
        ''', (nombre, direccion, telefono, email, id))
        conn.commit()
        conn.close()
        return redirect(url_for('clientes'))

    conn.close()
    return render_template('editar_cliente.html', cliente=cliente)


@app.route('/clientes/eliminar/<int:id>')
def eliminar_cliente(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM clientes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('clientes'))

# ----- Proveedores -----
@app.route('/proveedores')
def proveedores():
    conn = get_db_connection()
    proveedores = conn.execute('SELECT * FROM proveedores').fetchall()
    conn.close()
    return render_template('proveedores.html', proveedores=proveedores)

@app.route('/proveedores/nuevo', methods=['GET', 'POST'])
def nuevo_proveedor():
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']

        conn = get_db_connection()
        conn.execute('INSERT INTO proveedores (nombre, telefono) VALUES (?, ?)',
                     (nombre, telefono))
        conn.commit()
        conn.close()
        return redirect(url_for('proveedores'))

    return render_template('nuevo_proveedor.html')

@app.route('/proveedores/editar/<int:id>', methods=['GET', 'POST'])
def editar_proveedor(id):
    conn = get_db_connection()
    proveedor = conn.execute('SELECT * FROM proveedores WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']

        conn.execute('''
            UPDATE proveedores
            SET nombre = ?, telefono = ?
            WHERE id = ?
        ''', (nombre, telefono, id))
        conn.commit()
        conn.close()
        return redirect(url_for('proveedores'))

    conn.close()
    return render_template('nuevo_proveedor.html', proveedor=proveedor)


@app.route('/proveedores/eliminar/<int:id>')
def eliminar_proveedor(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM proveedores WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('proveedores'))

# ----- Ventas -----
@app.route('/ventas')
def ventas():
    conn = get_db_connection()
    ventas = conn.execute('SELECT * FROM ventas').fetchall()
    conn.close()
    return render_template('ventas.html', ventas=ventas)

@app.route('/ventas/nueva', methods=['GET', 'POST'])
def nueva_venta():
    conn = get_db_connection()
    clientes = conn.execute('SELECT * FROM clientes').fetchall()
    productos = conn.execute('SELECT * FROM productos').fetchall()

    if request.method == 'POST':
        fecha = request.form['fecha']
        cliente = request.form['cliente']
        producto = request.form['producto']
        monto = request.form['monto']
        observaciones = request.form['observaciones']

        conn.execute('INSERT INTO ventas (fecha, cliente, producto, monto, observaciones) VALUES (?, ?, ?, ?, ?)',
                     (fecha, cliente, producto, monto, observaciones))
        conn.commit()

        remito_path = generar_remito(fecha, cliente, producto, monto, observaciones)
        filename_pdf = os.path.basename(remito_path)
        drive_link = subir_a_drive(remito_path, filename_pdf)

        cliente_row = next((c for c in clientes if c['nombre'] == cliente), None)
        if cliente_row:
            telefono = cliente_row['telefono']
            mensaje = f"Hola {cliente}, te envío el remito de tu compra: {drive_link}"
            whatsapp_link = f"https://wa.me/54{telefono}?text={quote(mensaje)}"
            conn.close()
            return redirect(whatsapp_link)

        conn.close()
        return redirect(url_for('ventas'))

    conn.close()
    return render_template('nueva_venta.html', clientes=clientes, productos=productos)

@app.route('/ventas/editar/<int:id>', methods=['GET', 'POST'])
def editar_venta(id):
    conn = get_db_connection()
    venta = conn.execute('SELECT * FROM ventas WHERE id = ?', (id,)).fetchone()
    clientes = conn.execute('SELECT * FROM clientes').fetchall()
    productos = conn.execute('SELECT * FROM productos').fetchall()

    if request.method == 'POST':
        fecha = request.form['fecha']
        cliente = request.form['cliente']
        producto = request.form['producto']
        monto = request.form['monto']
        observaciones = request.form['observaciones']

        conn.execute('''
            UPDATE ventas
            SET fecha = ?, cliente = ?, producto = ?, monto = ?, observaciones = ?
            WHERE id = ?
        ''', (fecha, cliente, producto, monto, observaciones, id))
        conn.commit()
        conn.close()
        return redirect(url_for('ventas'))

    conn.close()
    return render_template('nueva_venta.html', venta=venta, clientes=clientes, productos=productos)

@app.route('/ventas/eliminar/<int:id>', methods=['POST'])
def eliminar_venta(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM ventas WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('ventas'))



# ----- Cierre -----
@app.route('/cierre')
def cierre():
    conn = get_db_connection()
    hoy = datetime.now().strftime("%Y-%m-%d")
    ventas = conn.execute('SELECT * FROM ventas WHERE fecha = ?', (hoy,)).fetchall()
    total = conn.execute('SELECT SUM(monto) FROM ventas WHERE fecha = ?', (hoy,)).fetchone()[0]
    conn.close()
    return render_template('cierre.html', ventas=ventas, total=total or 0)

# ------------------------ MAIN ------------------------

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

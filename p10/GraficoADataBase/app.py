from flask import Flask, render_template, request
import pytesseract
from PIL import Image
import os
import csv
import sqlite3
import re

app = Flask(__name__)

# Ruta de Tesseract (ajusta la ruta según tu sistema)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Ajusta según tu instalación

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Página principal
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        imagen = request.files['imagen']
        imagen_path = os.path.join(UPLOAD_FOLDER, imagen.filename)
        imagen.save(imagen_path)

        # Usar Tesseract para extraer texto de la imagen
        texto_extraido = pytesseract.image_to_string(Image.open(imagen_path))

        # Procesar el texto para organizar las columnas
        encabezados, filas = procesar_texto_generico(texto_extraido)

        return render_template('resultado.html', texto=texto_extraido, columnas=encabezados, filas=filas)

    return render_template('index.html')

# Procesamiento mejorado del texto para detectar columnas
def procesar_texto_generico(texto):
    lineas = [line.strip() for line in texto.strip().split('\n') if line.strip()]

    if not lineas:
        return [], []

    # Intentamos usar un enfoque más robusto para dividir las columnas
    encabezados = re.split(r'\s{3,}|\t|:', lineas[0])  # Ahora estamos buscando al menos 3 espacios
    filas = []

    for linea in lineas[1:]:
        # Dividimos las filas basándonos en el patrón de al menos 3 espacios o tabulaciones
        fila = re.split(r'\s{3,}|\t|:', linea)
        # Aseguramos que las filas coincidan con el número de columnas
        if len(fila) == len(encabezados):
            filas.append(fila)

    return encabezados, filas

# Guardar en CSV (opcional si necesitas guardar los datos)
def guardar_csv(nombre_archivo, encabezados, filas):
    with open(nombre_archivo, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(encabezados)
        writer.writerows(filas)

# Guardar en SQLite (opcional si necesitas guardar los datos)
def guardar_sqlite(nombre_db, tabla, columnas, filas):
    conn = sqlite3.connect(nombre_db)
    c = conn.cursor()
    columnas_sql = ', '.join(f'{col} TEXT' for col in columnas)
    c.execute(f'CREATE TABLE IF NOT EXISTS {tabla} ({columnas_sql})')
    placeholders = ', '.join('?' for _ in columnas)
    c.executemany(f'INSERT INTO {tabla} VALUES ({placeholders})', filas)
    conn.commit()
    conn.close()

if __name__ == '__main__':
    app.run(debug=True)

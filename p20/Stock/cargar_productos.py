import sqlite3
from random import choice, randint

DB_NAME = 'productos.db'

def insertar_productos_fake():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    dispositivos = ['Celular', 'Tablet', 'Notebook', 'PC', 'Smartwatch']
    marcas = ['Samsung', 'Apple', 'Huawei', 'Xiaomi', 'Lenovo', 'HP', 'Dell']
    estados = ['En Stock', 'Vendido', 'En reparación']

    for i in range(1, 201):  # 200 productos
        nombre = f"Producto{i}"
        dispositivo = choice(dispositivos)
        marca = choice(marcas)
        modelo = f"Modelo{randint(100,999)}"
        estado = choice(estados)
        imagen = f"imagen{i}.jpg"

        cursor.execute('''
            INSERT INTO productos (imagen, nombre, dispositivo, marca, modelo, estado)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (imagen, nombre, dispositivo, marca, modelo, estado))

    conn.commit()
    conn.close()
    print("✅ 200 productos de prueba agregados exitosamente.")

if __name__ == '__main__':
    insertar_productos_fake()

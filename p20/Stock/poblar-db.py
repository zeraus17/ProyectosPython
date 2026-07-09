import sqlite3
import random

DB_NAME = 'productos.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def generar_telefono():
    return f"11{random.randint(10000000, 99999999)}"

def insertar_clientes():
    conn = get_db_connection()
    for i in range(1, 201):
        nombre = f"Cliente {i}"
        direccion = f"Calle Falsa {i} {random.randint(100,999)}"
        telefono = generar_telefono()
        email = f"cliente{i}@ejemplo.com"
        conn.execute(
            'INSERT INTO clientes (nombre, direccion, telefono, email) VALUES (?, ?, ?, ?)',
            (nombre, direccion, telefono, email)
        )
    conn.commit()
    conn.close()
    print("✅ 200 clientes agregados correctamente.")

def insertar_proveedores():
    conn = get_db_connection()
    for i in range(1, 201):
        nombre = f"Proveedor {i}"
        telefono = generar_telefono()
        conn.execute(
            'INSERT INTO proveedores (nombre, telefono) VALUES (?, ?)',
            (nombre, telefono)
        )
    conn.commit()
    conn.close()
    print("✅ 200 proveedores agregados correctamente.")

if __name__ == '__main__':
    insertar_clientes()
    insertar_proveedores()

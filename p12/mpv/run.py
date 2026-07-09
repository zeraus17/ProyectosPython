from app import create_app  # Importar la función create_app desde app.py

app = create_app()  # Crear la aplicación

if __name__ == "__main__":
    app.run(debug=True)  # Iniciar el servidor Flask

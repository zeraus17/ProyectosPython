FROM python:3.10

# Establecer el directorio de trabajo en /app
WORKDIR /app

# Copiar los archivos del proyecto al contenedor, excepto los ignorados
COPY . /app

# No copiar archivos sensibles
RUN rm -f .gitignore .env firebase_key.json

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Exponer el puerto en el que corre Flask
EXPOSE 4000

# Definir la variable de entorno para Flask
ENV FLASK_APP=app.py

# Comando para ejecutar la aplicación
CMD ["flask", "run", "--host=0.0.0.0", "--port=4000"]
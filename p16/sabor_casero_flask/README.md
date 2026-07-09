# Sabor Casero - Flask (Pedido compartible)

Proyecto mínimo en Flask que permite:
- Mostrar landing con menú (escala de grises).
- Armar pedido y generar link compartible `/pedido?id=<id>`.
- Abrir WhatsApp con el mensaje `Hola, este es mi pedido: <link>`.

## Cómo usar (local)
1. Crear un virtualenv e instalar dependencias:
   ```
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. (Opcional) configurar variables de entorno:
   - `BASE_URL` → dominio público donde estará desplegado (ej: https://saborcasero.vercel.app)
   - `BUSINESS_NUMBER` → número sin espacios, por defecto +5491157400516

   Ejemplo:
   ```
   export BASE_URL=https://saborcasero.vercel.app
   export BUSINESS_NUMBER=+5491157400516
   ```

3. Ejecutar:
   ```
   python app.py
   ```

## Deploy
- Cambiar `BASE_URL` al dominio público al que desplegues (Vercel, Render, Heroku, etc).
- Asegurate de que la carpeta `data/` sea escribible (almacena pedidos en JSON).


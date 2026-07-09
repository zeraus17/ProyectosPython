# app.py
# Sistema Punto de Venta / Gestión Comercial – Versión 2026 limpia
# Flask + SQLite3

import os
import secrets
import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation
from flask import Flask, render_template, request, redirect, url_for,session, flash, send_file, abort, jsonify
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

import sqlite3


# ────────────────────────────────────────────────
# Configuración básica
# ────────────────────────────────────────────────

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", secrets.token_hex(32))
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "False").lower() == "true",
    PERMANENT_SESSION_LIFETIME=8 * 3600,  # 8 horas
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

DB_PATH = os.path.join(BASE_DIR, "comercial_2026.db")

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_IMAGE_SIZE = 3 * 1024 * 1024  # 3 MiB


# ────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as db:
        c = db.cursor()

        # Crear tablas (tu código original)
        c.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id                    INTEGER PRIMARY KEY AUTOINCREMENT,
                username              TEXT UNIQUE NOT NULL,
                password              TEXT NOT NULL,
                role                  TEXT NOT NULL CHECK(role IN ('admin', 'cashier')),
                must_change_password  INTEGER DEFAULT 1,
                creado_en             TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre          TEXT NOT NULL,
                precio          REAL NOT NULL CHECK(precio >= 0),
                codigo_barra    TEXT UNIQUE,
                stock           INTEGER NOT NULL DEFAULT 0,
                imagen          TEXT,
                creado_en       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                total       REAL NOT NULL CHECK(total >= 0),
                usuario_id  INTEGER,
                creado_en   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS venta_detalle (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                venta_id        INTEGER NOT NULL,
                producto_id     INTEGER NOT NULL,
                cantidad        INTEGER NOT NULL CHECK(cantidad > 0),
                precio_unitario REAL NOT NULL,
                FOREIGN KEY (venta_id)    REFERENCES ventas(id),
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        """)

       # Usuario admin por defecto SOLO si la tabla está vacía
        c.execute("SELECT COUNT(*) FROM usuarios")
        if c.fetchone()[0] == 0:
            # Definir la contraseña ANTES de usarla
            default_pw = os.getenv("ADMIN_DEFAULT_PASSWORD", "admin")  # ← aquí se define
            
            c.execute(
                """
                INSERT INTO usuarios 
                (username, password, role, must_change_password) 
                VALUES (?, ?, ?, ?)
                """,
                (
                    "admin",
                    generate_password_hash(default_pw),
                    "admin",
                    1  # debe cambiar contraseña
                )
            )

        db.commit()

# Filtro personalizado para formatear fechas
@app.template_filter('datetimeformat')
def datetimeformat(value, format='%d/%m/%Y %H:%M'):
    if value is None:
        return ""
    # value ya es string desde SQLite, lo convertimos a datetime
    from datetime import datetime
    try:
        dt = datetime.fromisoformat(value.replace(' ', 'T'))  # ajusta si es necesario
        return dt.strftime(format)
    except (ValueError, TypeError):
        return value  # fallback si el formato falla

def login_required(f):
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Debes iniciar sesión", "warning")
            return redirect(url_for("login"))

        # Forzar cambio de contraseña si está marcado
        if session.get("must_change_password"):
            flash("Por seguridad, debes cambiar tu contraseña antes de continuar", "warning")
            return redirect(url_for("cambiar_contrasena"))

        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


def admin_required(f):
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Acceso restringido a administradores", "danger")
            return redirect(url_for("dashboard"))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


def allowed_file(filename):
    return os.path.splitext(filename.lower())[1] in ALLOWED_EXTENSIONS


def parse_price(value: str) -> float | None:
    try:
        d = Decimal(value.replace(",", "."))
        if d < 0:
            return None
        return float(d.quantize(Decimal("0.01")))
    except (InvalidOperation, TypeError, AttributeError):
        return None


# ────────────────────────────────────────────────
# Autenticación
# ────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Usuario y contraseña son obligatorios", "danger")
            return render_template("login.html")

        with get_db() as db:
            user = db.execute(
                "SELECT * FROM usuarios WHERE username = ?",
                (username,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session.update({
                "user_id": user["id"],
                "username": user["username"],
                "role": user["role"],
                "logged_in_at": datetime.now().isoformat()
            })
            flash(f"Bienvenido {user['username']}", "success")
            return redirect(url_for("dashboard"))

        flash("Credenciales incorrectas", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada", "info")
    return redirect(url_for("login"))


# ────────────────────────────────────────────────
# Dashboard principal
# ────────────────────────────────────────────────

@app.route("/")
@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        stats = {
            "productos_total": db.execute("SELECT COUNT(*) FROM productos").fetchone()[0],
            "ventas_total":    db.execute("SELECT COUNT(*) FROM ventas").fetchone()[0],
            "ventas_hoy":      db.execute(
                "SELECT COUNT(*) FROM ventas WHERE date(creado_en) = date('now')"
            ).fetchone()[0],
            "ingreso_total":   db.execute("SELECT COALESCE(SUM(total),0) FROM ventas").fetchone()[0],
            "ingreso_hoy":     db.execute(
                "SELECT COALESCE(SUM(total),0) FROM ventas WHERE date(creado_en) = date('now')"
            ).fetchone()[0],
        }

    return render_template("dashboard.html", **stats)

@app.route("/ventas")
@login_required
@admin_required
def ventas_historial():
    with get_db() as db:
        ventas = db.execute("""
            SELECT 
                v.id,
                v.total,
                v.creado_en,
                u.username as usuario,
                (SELECT COUNT(*) FROM venta_detalle vd WHERE vd.venta_id = v.id) as items_count
            FROM ventas v
            LEFT JOIN usuarios u ON v.usuario_id = u.id
            ORDER BY v.creado_en DESC
            LIMIT 200
        """).fetchall()

    return render_template("ventas.html", ventas=ventas)

@app.route("/ventas/exportar")
@login_required
@admin_required
def ventas_exportar_csv():
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID", "Fecha", "Usuario", "Items", "Total"])

    with get_db() as db:
        ventas = db.execute("""
            SELECT 
                v.id, v.creado_en, u.username, 
                (SELECT COUNT(*) FROM venta_detalle WHERE venta_id = v.id) as items,
                v.total
            FROM ventas v LEFT JOIN usuarios u ON v.usuario_id = u.id
            ORDER BY v.creado_en DESC
        """).fetchall()

        for v in ventas:
            writer.writerow([v["id"], v["creado_en"], v["username"] or "—", v["items"], v["total"]])

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8-sig')),
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"ventas_{datetime.now().strftime('%Y%m%d')}.csv"
    )

@app.route("/ventas/<int:venta_id>/eliminar", methods=["POST"])
@login_required
@admin_required
def venta_eliminar(venta_id):
    with get_db() as db:
        try:
            detalles = db.execute(
                "SELECT producto_id, cantidad FROM venta_detalle WHERE venta_id = ?",
                (venta_id,)
            ).fetchall()

            for det in detalles:
                db.execute(
                    "UPDATE productos SET stock = stock + ? WHERE id = ?",
                    (det["cantidad"], det["producto_id"])
                )

            db.execute("DELETE FROM venta_detalle WHERE venta_id = ?", (venta_id,))
            db.execute("DELETE FROM ventas WHERE id = ?", (venta_id,))
            db.commit()
            flash(f"Venta #{venta_id} eliminada. Stock restaurado.", "success")
        except Exception as e:
            db.rollback()
            flash(f"Error: {str(e)}", "danger")

    return redirect(url_for("ventas_historial"))
# ────────────────────────────────────────────────
# Gestión de Productos
# ────────────────────────────────────────────────

@app.route("/productos")
@login_required
def productos():
    with get_db() as db:
        items = db.execute("""
            SELECT id, nombre, precio, codigo_barra, stock, imagen
            FROM productos
            ORDER BY nombre
        """).fetchall()

    return render_template("productos.html", productos=items)


@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_required
@admin_required
def producto_nuevo():
    if request.method == "POST":
        nombre       = request.form.get("nombre", "").strip()
        precio_str   = request.form.get("precio", "").strip()
        codigo       = request.form.get("codigo_barra", "").strip() or None
        stock_str    = request.form.get("stock", "0").strip()

        precio = parse_price(precio_str)
        try:
            stock = max(0, int(stock_str))
        except ValueError:
            stock = 0

        if not nombre or precio is None:
            flash("Nombre y precio válido son obligatorios", "danger")
            return redirect(url_for("producto_nuevo"))

        imagen_filename = None
        if "imagen" in request.files:
            file = request.files["imagen"]
            if file and file.filename and allowed_file(file.filename):
                if len(file.read()) <= MAX_IMAGE_SIZE:
                    file.seek(0)
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(UPLOAD_DIR, filename))
                    imagen_filename = filename
                else:
                    flash("Imagen demasiado grande (máx 3 MB)", "warning")

        with get_db() as db:
            try:
                db.execute("""
                    INSERT INTO productos (nombre, precio, codigo_barra, stock, imagen)
                    VALUES (?, ?, ?, ?, ?)
                """, (nombre, precio, codigo, stock, imagen_filename))
                db.commit()
                flash("Producto creado correctamente", "success")
                return redirect(url_for("productos"))
            except sqlite3.IntegrityError:
                flash("El código de barras ya está registrado", "danger")

    return render_template("nuevo_producto.html", producto=None)


# (agregar aquí rutas de editar y eliminar producto si las necesitas)
@app.route("/productos/<int:producto_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def producto_editar(producto_id):
    with get_db() as db:
        producto = db.execute(
            "SELECT * FROM productos WHERE id = ?",
            (producto_id,)
        ).fetchone()

        if not producto:
            flash("Producto no encontrado", "danger")
            return redirect(url_for("productos"))

        if request.method == "POST":
            nombre       = request.form.get("nombre", "").strip()
            precio_str   = request.form.get("precio", "").strip()
            codigo       = request.form.get("codigo_barra", "").strip() or None
            stock_str    = request.form.get("stock", "0").strip()

            precio = parse_price(precio_str)
            try:
                stock = max(0, int(stock_str))
            except ValueError:
                stock = 0

            if not nombre or precio is None:
                flash("Nombre y precio válido son obligatorios", "danger")
                return render_template("editar_producto.html", producto=producto)

            imagen_filename = producto["imagen"]  # mantener la anterior por defecto
            if "imagen" in request.files:
                file = request.files["imagen"]
                if file and file.filename and allowed_file(file.filename):
                    if len(file.read()) <= MAX_IMAGE_SIZE:
                        file.seek(0)
                        filename = secure_filename(file.filename)
                        file.save(os.path.join(UPLOAD_DIR, filename))
                        imagen_filename = filename
                    else:
                        flash("Imagen demasiado grande (máx 3 MB)", "warning")

            try:
                db.execute("""
                    UPDATE productos 
                    SET nombre = ?, precio = ?, codigo_barra = ?, stock = ?, imagen = ?
                    WHERE id = ?
                """, (nombre, precio, codigo, stock, imagen_filename, producto_id))
                db.commit()
                flash("Producto actualizado correctamente", "success")
                return redirect(url_for("productos"))
            except sqlite3.IntegrityError:
                flash("El código de barras ya está registrado por otro producto", "danger")

        return render_template("editar_producto.html", producto=producto)


@app.route("/productos/<int:producto_id>/eliminar", methods=["POST"])
@login_required
@admin_required
def producto_eliminar(producto_id):
    with get_db() as db:
        # Verificar si hay ventas asociadas
        ventas_count = db.execute("""
            SELECT COUNT(*) 
            FROM venta_detalle 
            WHERE producto_id = ?
        """, (producto_id,)).fetchone()[0]

        if ventas_count > 0:
            flash(f"No se puede eliminar este producto: tiene {ventas_count} venta(s) asociada(s).", "danger")
            return redirect(url_for("productos"))

        # Si no hay ventas → proceder
        producto = db.execute("SELECT imagen FROM productos WHERE id = ?", (producto_id,)).fetchone()
        if not producto:
            flash("Producto no encontrado", "danger")
            return redirect(url_for("productos"))

        # Borrar imagen si existe
        if producto["imagen"]:
            try:
                os.remove(os.path.join(UPLOAD_DIR, producto["imagen"]))
            except OSError:
                pass

        db.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        db.commit()
        flash("Producto eliminado correctamente", "success")

    return redirect(url_for("productos"))
# ────────────────────────────────────────────────
# Punto de venta (Caja)
# ────────────────────────────────────────────────

def get_cart():
    if "cart" not in session:
        session["cart"] = []
    return session["cart"]


@app.route("/caja")
@login_required
def caja():
    cart = get_cart()
    total = sum(item["precio"] * item["cantidad"] for item in cart)

    return render_template("caja.html", cart=cart, total=total)


@app.route("/caja/agregar", methods=["GET", "POST"])
@login_required
def caja_agregar():
    if request.method == "GET":
        codigo = request.args.get("codigo", "").strip()
    else:
        codigo = request.form.get("codigo", "").strip()

    if not codigo:
        flash("Ingresa un código de barras", "warning")
        return redirect(url_for("caja"))

    with get_db() as db:
        prod = db.execute("""
            SELECT id, nombre, precio, stock
            FROM productos
            WHERE codigo_barra = ?
        """, (codigo,)).fetchone()

        if not prod:
            flash("Producto no encontrado", "danger")
            return redirect(url_for("caja"))

        if prod["stock"] <= 0:
            flash("Sin stock disponible", "warning")
            return redirect(url_for("caja"))

        cart = get_cart()

        # Buscar si ya está en carrito
        for item in cart:
            if item["id"] == prod["id"]:
                if item["cantidad"] + 1 > prod["stock"]:
                    flash("Stock insuficiente", "warning")
                    return redirect(url_for("caja"))
                item["cantidad"] += 1
                break
        else:
            # agregar nuevo
            cart.append({
                "id": prod["id"],
                "nombre": prod["nombre"],
                "precio": float(prod["precio"]),
                "cantidad": 1
            })

        session.modified = True
        flash(f"Agregado: {prod['nombre']}", "success")

    return redirect(url_for("caja"))


@app.route("/caja/eliminar/<int:prod_id>", methods=["POST"])
@login_required
def caja_eliminar(prod_id):
    cart = get_cart()
    session["cart"] = [i for i in cart if i["id"] != prod_id]
    session.modified = True
    flash("Producto eliminado del carrito", "info")
    return redirect(url_for("caja"))


@app.route("/caja/vaciar", methods=["POST"])
@login_required
def caja_vaciar():
    session.pop("cart", None)
    flash("Carrito vaciado", "info")
    return redirect(url_for("caja"))


@app.route("/caja/confirmar", methods=["POST"])
@login_required
def caja_confirmar():
    cart = get_cart()
    if not cart:
        flash("El carrito está vacío", "warning")
        return redirect(url_for("caja"))

    with get_db() as db:
        total = sum(i["precio"] * i["cantidad"] for i in cart)

        db.execute(
            "INSERT INTO ventas (total, usuario_id) VALUES (?, ?)",
            (total, session["user_id"])
        )
        venta_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]

        for item in cart:
            prod_id = item["id"]
            qty = item["cantidad"]
            precio_u = item["precio"]

            # Verificar stock otra vez (por si cambió mientras tanto)
            stock_row = db.execute(
                "SELECT stock FROM productos WHERE id = ?",
                (prod_id,)
            ).fetchone()

            if not stock_row or stock_row[0] < qty:
                db.rollback()
                flash("Stock insuficiente en uno o más productos", "danger")
                return redirect(url_for("caja"))

            db.execute("""
                INSERT INTO venta_detalle
                (venta_id, producto_id, cantidad, precio_unitario)
                VALUES (?, ?, ?, ?)
            """, (venta_id, prod_id, qty, precio_u))

            db.execute(
                "UPDATE productos SET stock = stock - ? WHERE id = ?",
                (qty, prod_id)
            )

        db.commit()

    session.pop("cart", None)
    flash(f"Venta #{venta_id} registrada exitosamente • Total: ${total:,.2f}", "success")
    return redirect(url_for("caja"))

@app.route("/usuarios")
@login_required
@admin_required
def usuarios():
    with get_db() as db:
        users = db.execute("""
            SELECT id, username, role
            FROM usuarios
            ORDER BY username
        """).fetchall()
    return render_template("usuarios/list.html", usuarios=users)


@app.route("/usuarios/nuevo", methods=["GET", "POST"])
@login_required
@admin_required
def usuario_nuevo():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "cashier")

        if not username or not password:
            flash("Usuario y contraseña obligatorios", "danger")
            return render_template("usuarios/form.html", usuario=None)

        with get_db() as db:
            try:
                # Insert sin la columna nueva si no existe (pero ahora sí existe)
                db.execute(
                    "INSERT INTO usuarios (username, password, role, must_change_password) VALUES (?, ?, ?, 1)",
                    (username, generate_password_hash(password), role)
                )
                db.commit()
                flash(f"Usuario {username} creado como {role}. Deberá cambiar contraseña al primer login.", "success")
                return redirect(url_for("usuarios"))
            except sqlite3.OperationalError as e:
                # Fallback si la columna no existe (por si alguien no ejecutó ALTER)
                db.execute(
                    "INSERT INTO usuarios (username, password, role) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), role)
                )
                db.commit()
                flash(f"Usuario {username} creado (sin forzar cambio de contraseña)", "warning")
                return redirect(url_for("usuarios"))
            except sqlite3.IntegrityError:
                flash("Ese nombre de usuario ya existe", "danger")

    return render_template("usuarios/form.html", usuario=None)

@app.route("/usuarios/<int:user_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def usuario_editar(user_id):
    with get_db() as db:
        user = db.execute("SELECT * FROM usuarios WHERE id = ?", (user_id,)).fetchone()
        if not user:
            flash("Usuario no encontrado", "danger")
            return redirect(url_for("usuarios"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            role = request.form.get("role", user["role"])

            if not username:
                flash("Usuario obligatorio", "danger")
                return render_template("usuarios/form.html", usuario=user)

            query = "UPDATE usuarios SET username = ?, role = ?"
            params = [username, role]

            if password:
                query += ", password = ?"
                params.append(generate_password_hash(password))

            query += " WHERE id = ?"
            params.append(user_id)

            try:
                db.execute(query, params)
                db.commit()
                flash("Usuario actualizado", "success")
                return redirect(url_for("usuarios"))
            except sqlite3.IntegrityError:
                flash("Ese nombre de usuario ya existe", "danger")

        return render_template("usuarios/form.html", usuario=user)

@app.route("/cambiar-contrasena", methods=["GET", "POST"])
@login_required
def cambiar_contrasena():
    if request.method == "POST":
        pw = request.form.get("password", "")
        pw2 = request.form.get("password2", "")

        if not pw or pw != pw2:
            flash("Las contraseñas no coinciden o están vacías", "danger")
            return redirect(url_for("cambiar_contraseña"))

        with get_db() as db:
            db.execute(
                "UPDATE usuarios SET password = ?, must_change_password = 0 WHERE id = ?",
                (generate_password_hash(pw), session["user_id"])
            )
            db.commit()

        session.pop("must_change_password", None)
        flash("Contraseña cambiada correctamente. Bienvenido!", "success")
        return redirect(url_for("dashboard"))

    return render_template("cambiar_contraseña.html")
# ────────────────────────────────────────────────
# Ejecución
# ────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=bool(os.getenv("FLASK_DEBUG", "False"))
    )
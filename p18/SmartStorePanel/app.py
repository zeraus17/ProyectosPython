from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import io, csv, urllib.parse, os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'cambia_esta_clave_por_una_segura')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

# ----------------- MODELOS -----------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    business_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    whatsapp = db.Column(db.String(50), nullable=True)  # formato internacional sin '+' (ej: 5491112345678)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    image_url = db.Column(db.String(400), nullable=True)
    owner = db.relationship('User', backref=db.backref('products', lazy=True, cascade='all, delete-orphan'))

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Float, nullable=False)
    product = db.relationship('Product')
    owner = db.relationship('User')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ----------------- HELPERS -----------------
def seed_demo_data():
    # crea un demo shop si no existen usuarios
    if User.query.count() == 0:
        demo = User(
            business_name="Panadería Luna (demo)",
            email="demo@example.com",
            password_hash=generate_password_hash("demo123"),
            whatsapp="5491112345678"
        )
        db.session.add(demo)
        db.session.commit()
        demo_products = [
            {"name":"Medialuna", "price":120.0, "stock":20, "image_url":"https://images.unsplash.com/photo-1604908177522-7e4b3d1f4f7a?q=80&w=800&auto=format&fit=crop&ixlib=rb-4.0.3&s=2a3d7f2d3f7d3f6b"},
            {"name":"Cafecito", "price":250.0, "stock":15, "image_url":"https://images.unsplash.com/photo-1509042239860-f550ce710b93?q=80&w=800&auto=format&fit=crop&ixlib=rb-4.0.3&s=1a2b3c4d5e6f7a8b"},
            {"name":"Tarta de Frutillas", "price":1500.0, "stock":3, "image_url":"https://images.unsplash.com/photo-1546069901-ba9599a7e63c?q=80&w=800&auto=format&fit=crop&ixlib=rb-4.0.3&s=3c4d5e6f7a8b9c0d"}
        ]
        for p in demo_products:
            prod = Product(owner_id=demo.id, name=p['name'], price=p['price'], stock=p['stock'], image_url=p['image_url'])
            db.session.add(prod)
        db.session.commit()

# ----------------- RUTAS -----------------
@app.route('/')
def home():
    # muestra algunas tiendas (limitadas) para demo
    users = User.query.limit(6).all()
    return render_template('home.html', users=users)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        business_name = request.form['business_name']
        email = request.form['email']
        password = request.form['password']
        whatsapp = request.form.get('whatsapp') or ''
        if User.query.filter_by(email=email).first():
            flash('Ya existe una cuenta con ese correo.', 'danger')
            return redirect(url_for('register'))
        user = User(business_name=business_name, email=email, password_hash=generate_password_hash(password), whatsapp=whatsapp)
        db.session.add(user)
        db.session.commit()
        flash('Cuenta creada. Ya podés iniciar sesión.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Credenciales inválidas.', 'danger')
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    products = Product.query.filter_by(owner_id=current_user.id).all()
    orders = Order.query.filter_by(owner_id=current_user.id).all()
    total_sales = sum(o.total for o in orders)
    total_orders = len(orders)
    low_stock = [p for p in products if p.stock <= 3]
    return render_template('dashboard.html', products=products, orders=orders, total_sales=total_sales, total_orders=total_orders, low_stock=low_stock)

@app.route('/products')
@login_required
def products():
    products = Product.query.filter_by(owner_id=current_user.id).all()
    return render_template('products.html', products=products)

@app.route('/products/add', methods=['GET','POST'])
@login_required
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        price = float(request.form['price'])
        stock = int(request.form['stock'])
        image_url = request.form.get('image_url') or ''
        p = Product(owner_id=current_user.id, name=name, price=price, stock=stock, image_url=image_url)
        db.session.add(p)
        db.session.commit()
        flash('Producto agregado.', 'success')
        return redirect(url_for('products'))
    return render_template('add_product.html')

@app.route('/products/edit/<int:id>', methods=['GET','POST'])
@login_required
def edit_product(id):
    p = Product.query.get_or_404(id)
    if p.owner_id != current_user.id:
        flash('No autorizado', 'danger'); return redirect(url_for('products'))
    if request.method == 'POST':
        p.name = request.form['name']
        p.price = float(request.form['price'])
        p.stock = int(request.form['stock'])
        p.image_url = request.form.get('image_url') or ''
        db.session.commit()
        flash('Producto actualizado.', 'success')
        return redirect(url_for('products'))
    return render_template('edit_product.html', p=p)

@app.route('/products/delete/<int:id>')
@login_required
def delete_product(id):
    p = Product.query.get_or_404(id)
    if p.owner_id != current_user.id:
        flash('No autorizado', 'danger'); return redirect(url_for('products'))
    # si hay pedidos asociados, evitar eliminar por defecto
    linked = Order.query.filter_by(product_id=p.id).first()
    if linked:
        flash('No se puede eliminar el producto porque tiene pedidos asociados.', 'danger')
        return redirect(url_for('products'))
    db.session.delete(p)
    db.session.commit()
    flash('Producto eliminado.', 'success')
    return redirect(url_for('products'))

@app.route('/store/<int:owner_id>')
def store(owner_id):
    owner = User.query.get_or_404(owner_id)
    products = Product.query.filter_by(owner_id=owner_id).filter(Product.stock>0).all()
    return render_template('store.html', owner=owner, products=products)

@app.route('/order', methods=['POST'])
def create_order():
    try:
        product_id = int(request.form['product_id'])
        quantity = int(request.form['quantity'])
    except (KeyError, ValueError):
        flash('Datos inválidos del pedido.', 'danger')
        return redirect(request.referrer or url_for('home'))

    product = Product.query.get_or_404(product_id)
    owner = product.owner
    if product.stock < quantity:
        flash('Stock insuficiente para el producto solicitado.', 'danger')
        return redirect(request.referrer or url_for('home'))

    total = product.price * quantity
    product.stock -= quantity
    order = Order(owner_id=owner.id, product_id=product.id, quantity=quantity, total=total)
    db.session.add(order)
    db.session.commit()

    # preparar mensaje de WhatsApp con el número del dueño (si lo puso)
    msg = f"Hola {owner.business_name}, quiero {quantity} x {product.name} (Total: ${total:.2f})"
    encoded = urllib.parse.quote(msg)
    wa = owner.whatsapp.strip() if owner.whatsapp else ''
    if wa:
        link = f"https://wa.me/{wa}?text={encoded}"
    else:
        link = f"https://wa.me/?text={encoded}"
    return redirect(link)

# exportes CSV
@app.route('/export/products')
@login_required
def export_products():
    products = Product.query.filter_by(owner_id=current_user.id).all()
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['id','name','price','stock','image_url'])
    for p in products:
        cw.writerow([p.id,p.name,p.price,p.stock,p.image_url or ''])
    mem = io.BytesIO()
    mem.write(si.getvalue().encode('utf-8'))
    mem.seek(0)
    return send_file(mem, mimetype='text/csv', as_attachment=True, download_name='products.csv')

@app.route('/export/orders')
@login_required
def export_orders():
    orders = Order.query.filter_by(owner_id=current_user.id).all()
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['id','product','quantity','total'])
    for o in orders:
        cw.writerow([o.id,o.product.name,o.quantity,o.total])
    mem = io.BytesIO()
    mem.write(si.getvalue().encode('utf-8'))
    mem.seek(0)
    return send_file(mem, mimetype='text/csv', as_attachment=True, download_name='orders.csv')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_demo_data()
    app.run(debug=True)

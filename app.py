from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production-12345'
app.config['DATABASE'] = 'database/medicine_system.db'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, email, role, name=None, status=None):
        self.id = id
        self.email = email
        self.role = role
        self.name = name
        self.status = status

def get_db():
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    os.makedirs('database', exist_ok=True)
    db = get_db()

    db.execute('''CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        store_name TEXT NOT NULL,
        mobile TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        location TEXT NOT NULL,
        gst TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    db.execute('''CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        stock INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    db.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (customer_id) REFERENCES customers (id)
    )''')

    db.execute('''CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        medicine_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders (id),
        FOREIGN KEY (medicine_id) REFERENCES medicines (id)
    )''')

    db.execute('''CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )''')

    admin_exists = db.execute('SELECT * FROM admins WHERE email = ?', ('admin@medidist.com',)).fetchone()
    if not admin_exists:
        admin_password = generate_password_hash('admin123')
        db.execute('INSERT INTO admins (email, password_hash) VALUES (?, ?)',
                  ('admin@medidist.com', admin_password))

    db.commit()
    db.close()

@login_manager.user_loader
def load_user(user_id):
    db = get_db()
    role, uid = user_id.split('_')

    if role == 'admin':
        admin = db.execute('SELECT * FROM admins WHERE id = ?', (uid,)).fetchone()
        if admin:
            return User(user_id, admin['email'], 'admin')
    elif role == 'customer':
        customer = db.execute('SELECT * FROM customers WHERE id = ?', (uid,)).fetchone()
        if customer:
            return User(user_id, customer['email'], 'customer', customer['name'], customer['status'])

    db.close()
    return None

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def customer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'customer':
            flash('Customer access required', 'danger')
            return redirect(url_for('login'))
        if current_user.status != 'approved':
            flash('Your account is pending approval', 'warning')
            return redirect(url_for('logout'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        store_name = request.form.get('store_name')
        mobile = request.form.get('mobile')
        email = request.form.get('email')
        location = request.form.get('location')
        gst = request.form.get('gst')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('register'))

        db = get_db()
        existing = db.execute('SELECT * FROM customers WHERE email = ?', (email,)).fetchone()

        if existing:
            flash('Email already registered', 'danger')
            db.close()
            return redirect(url_for('register'))

        password_hash = generate_password_hash(password)
        db.execute('''INSERT INTO customers (name, store_name, mobile, email, location, gst, password_hash)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (name, store_name, mobile, email, location, gst, password_hash))
        db.commit()
        db.close()

        flash('Registration successful! Please wait for admin approval.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user_type = request.form.get('user_type')

        db = get_db()

        if user_type == 'admin':
            admin = db.execute('SELECT * FROM admins WHERE email = ?', (email,)).fetchone()
            if admin and check_password_hash(admin['password_hash'], password):
                user = User(f"admin_{admin['id']}", admin['email'], 'admin')
                login_user(user)
                db.close()
                return redirect(url_for('admin_dashboard'))
        else:
            customer = db.execute('SELECT * FROM customers WHERE email = ?', (email,)).fetchone()
            if customer and check_password_hash(customer['password_hash'], password):
                if customer['status'] == 'pending':
                    flash('Your account is pending admin approval', 'warning')
                    db.close()
                    return redirect(url_for('login'))
                elif customer['status'] == 'rejected':
                    flash('Your account has been rejected', 'danger')
                    db.close()
                    return redirect(url_for('login'))
                else:
                    user = User(f"customer_{customer['id']}", customer['email'], 'customer',
                              customer['name'], customer['status'])
                    login_user(user)
                    db.close()
                    return redirect(url_for('customer_dashboard'))

        db.close()
        flash('Invalid credentials', 'danger')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    db = get_db()

    pending_customers = db.execute(
        'SELECT * FROM customers WHERE status = "pending" ORDER BY created_at DESC'
    ).fetchall()

    recent_orders = db.execute('''
        SELECT o.*, c.name, c.store_name, c.email
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        ORDER BY o.created_at DESC
    ''').fetchall()

    medicines_count = db.execute('SELECT COUNT(*) as count FROM medicines').fetchone()['count']
    customers_count = db.execute('SELECT COUNT(*) as count FROM customers WHERE status = "approved"').fetchone()['count']
    pending_count = len(pending_customers)
    orders_count = len(recent_orders)

    db.close()

    return render_template('admin_dashboard.html',
                         pending_customers=pending_customers,
                         recent_orders=recent_orders,
                         medicines_count=medicines_count,
                         customers_count=customers_count,
                         pending_count=pending_count,
                         orders_count=orders_count)

@app.route('/admin/approve-customer/<int:customer_id>')
@login_required
@admin_required
def approve_customer(customer_id):
    db = get_db()
    db.execute('UPDATE customers SET status = "approved" WHERE id = ?', (customer_id,))
    db.commit()
    db.close()
    flash('Customer approved successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject-customer/<int:customer_id>')
@login_required
@admin_required
def reject_customer(customer_id):
    db = get_db()
    db.execute('UPDATE customers SET status = "rejected" WHERE id = ?', (customer_id,))
    db.commit()
    db.close()
    flash('Customer rejected', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/medicines')
@login_required
@admin_required
def admin_medicines():
    db = get_db()
    medicines = db.execute('SELECT * FROM medicines ORDER BY name').fetchall()
    db.close()
    return render_template('admin_medicines.html', medicines=medicines)

@app.route('/admin/medicine/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_medicine():
    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        price = float(request.form.get('price'))
        stock = int(request.form.get('stock'))

        db = get_db()
        db.execute('INSERT INTO medicines (name, category, price, stock) VALUES (?, ?, ?, ?)',
                  (name, category, price, stock))
        db.commit()
        db.close()

        flash('Medicine added successfully', 'success')
        return redirect(url_for('admin_medicines'))

    return render_template('add_medicine.html')

@app.route('/admin/medicine/edit/<int:medicine_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_medicine(medicine_id):
    db = get_db()

    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        price = float(request.form.get('price'))
        stock = int(request.form.get('stock'))

        db.execute('UPDATE medicines SET name = ?, category = ?, price = ?, stock = ? WHERE id = ?',
                  (name, category, price, stock, medicine_id))
        db.commit()
        db.close()

        flash('Medicine updated successfully', 'success')
        return redirect(url_for('admin_medicines'))

    medicine = db.execute('SELECT * FROM medicines WHERE id = ?', (medicine_id,)).fetchone()
    db.close()

    return render_template('edit_medicine.html', medicine=medicine)

@app.route('/admin/medicine/delete/<int:medicine_id>')
@login_required
@admin_required
def delete_medicine(medicine_id):
    db = get_db()
    db.execute('DELETE FROM medicines WHERE id = ?', (medicine_id,))
    db.commit()
    db.close()
    flash('Medicine deleted successfully', 'success')
    return redirect(url_for('admin_medicines'))

@app.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    db = get_db()
    orders = db.execute('''
        SELECT o.*, c.name, c.store_name, c.email, c.mobile
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        ORDER BY o.created_at DESC
    ''').fetchall()
    db.close()
    return render_template('admin_orders.html', orders=orders)

@app.route('/admin/order/<int:order_id>')
@login_required
@admin_required
def admin_order_details(order_id):
    db = get_db()
    order = db.execute('''
        SELECT o.*, c.name, c.store_name, c.email, c.mobile, c.location
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        WHERE o.id = ?
    ''', (order_id,)).fetchone()

    items = db.execute('''
        SELECT oi.*, m.name as medicine_name, m.category
        FROM order_items oi
        JOIN medicines m ON oi.medicine_id = m.id
        WHERE oi.order_id = ?
    ''', (order_id,)).fetchall()

    db.close()

    total = sum(item['quantity'] * item['price'] for item in items)

    return render_template('admin_order_details.html', order=order, items=items, total=total)

@app.route('/admin/order/<int:order_id>/accept')
@login_required
@admin_required
def accept_order(order_id):
    db = get_db()
    db.execute('UPDATE orders SET status = "accepted" WHERE id = ?', (order_id,))
    db.commit()
    db.close()
    flash('Order accepted successfully', 'success')
    return redirect(url_for('admin_orders'))

@app.route('/admin/order/<int:order_id>/cancel')
@login_required
@admin_required
def cancel_order(order_id):
    db = get_db()
    db.execute('UPDATE orders SET status = "cancelled" WHERE id = ?', (order_id,))
    db.commit()
    db.close()
    flash('Order cancelled', 'success')
    return redirect(url_for('admin_orders'))

@app.route('/customer/dashboard')
@login_required
@customer_required
def customer_dashboard():
    db = get_db()
    customer_id = int(current_user.id.split('_')[1])

    orders = db.execute('''
        SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC
    ''', (customer_id,)).fetchall()

    medicines = db.execute('SELECT * FROM medicines WHERE stock > 0 ORDER BY name').fetchall()

    db.close()

    return render_template('customer_dashboard.html', orders=orders, medicines=medicines)

@app.route('/customer/medicines')
@login_required
@customer_required
def customer_medicines():
    db = get_db()
    medicines = db.execute('SELECT * FROM medicines WHERE stock > 0 ORDER BY category, name').fetchall()
    db.close()
    return render_template('customer_medicines.html', medicines=medicines)

@app.route('/customer/cart')
@login_required
@customer_required
def view_cart():
    cart = session.get('cart', {})

    if not cart:
        return render_template('cart.html', cart_items=[], total=0)

    db = get_db()
    cart_items = []
    total = 0

    for medicine_id, quantity in cart.items():
        medicine = db.execute('SELECT * FROM medicines WHERE id = ?', (medicine_id,)).fetchone()
        if medicine:
            subtotal = medicine['price'] * quantity
            cart_items.append({
                'id': medicine['id'],
                'name': medicine['name'],
                'category': medicine['category'],
                'price': medicine['price'],
                'quantity': quantity,
                'subtotal': subtotal
            })
            total += subtotal

    db.close()

    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/customer/add-to-cart/<int:medicine_id>', methods=['POST'])
@login_required
@customer_required
def add_to_cart(medicine_id):
    quantity = int(request.form.get('quantity', 1))

    db = get_db()
    medicine = db.execute('SELECT * FROM medicines WHERE id = ?', (medicine_id,)).fetchone()
    db.close()

    if not medicine or medicine['stock'] < quantity:
        return jsonify({'success': False, 'message': 'Insufficient stock'})

    cart = session.get('cart', {})
    cart[str(medicine_id)] = cart.get(str(medicine_id), 0) + quantity
    session['cart'] = cart

    return jsonify({'success': True, 'message': 'Added to cart', 'cart_count': len(cart)})

@app.route('/customer/update-cart/<int:medicine_id>', methods=['POST'])
@login_required
@customer_required
def update_cart(medicine_id):
    quantity = int(request.form.get('quantity', 1))

    if quantity <= 0:
        return remove_from_cart(medicine_id)

    cart = session.get('cart', {})
    cart[str(medicine_id)] = quantity
    session['cart'] = cart

    flash('Cart updated', 'success')
    return redirect(url_for('view_cart'))

@app.route('/customer/remove-from-cart/<int:medicine_id>')
@login_required
@customer_required
def remove_from_cart(medicine_id):
    cart = session.get('cart', {})
    if str(medicine_id) in cart:
        del cart[str(medicine_id)]
        session['cart'] = cart

    flash('Item removed from cart', 'success')
    return redirect(url_for('view_cart'))

@app.route('/customer/place-order', methods=['POST'])
@login_required
@customer_required
def place_order():
    cart = session.get('cart', {})

    if not cart:
        flash('Cart is empty', 'warning')
        return redirect(url_for('view_cart'))

    customer_id = int(current_user.id.split('_')[1])
    db = get_db()

    cursor = db.execute('INSERT INTO orders (customer_id) VALUES (?)', (customer_id,))
    order_id = cursor.lastrowid

    for medicine_id, quantity in cart.items():
        medicine = db.execute('SELECT * FROM medicines WHERE id = ?', (medicine_id,)).fetchone()
        if medicine and medicine['stock'] >= quantity:
            db.execute('''INSERT INTO order_items (order_id, medicine_id, quantity, price)
                         VALUES (?, ?, ?, ?)''',
                      (order_id, medicine_id, quantity, medicine['price']))
            db.execute('UPDATE medicines SET stock = stock - ? WHERE id = ?',
                      (quantity, medicine_id))

    db.commit()
    db.close()

    session['cart'] = {}

    flash('Order placed successfully!', 'success')
    return redirect(url_for('customer_orders'))

@app.route('/customer/orders')
@login_required
@customer_required
def customer_orders():
    customer_id = int(current_user.id.split('_')[1])
    db = get_db()

    orders = db.execute('''
        SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC
    ''', (customer_id,)).fetchall()

    db.close()

    return render_template('customer_orders.html', orders=orders)

@app.route('/customer/order/<int:order_id>')
@login_required
@customer_required
def customer_order_details(order_id):
    customer_id = int(current_user.id.split('_')[1])
    db = get_db()

    order = db.execute('''
        SELECT * FROM orders WHERE id = ? AND customer_id = ?
    ''', (order_id, customer_id)).fetchone()

    if not order:
        flash('Order not found', 'danger')
        db.close()
        return redirect(url_for('customer_orders'))

    items = db.execute('''
        SELECT oi.*, m.name as medicine_name, m.category
        FROM order_items oi
        JOIN medicines m ON oi.medicine_id = m.id
        WHERE oi.order_id = ?
    ''', (order_id,)).fetchall()

    db.close()

    total = sum(item['quantity'] * item['price'] for item in items)

    return render_template('customer_order_details.html', order=order, items=items, total=total)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)

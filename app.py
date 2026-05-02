from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import random
import string
import os

app = Flask(__name__)
app.secret_key = 'food_order_secret_key_2024'

# ─── MySQL Configuration ──────────────────────────────────────────────────────
# Update these with your MySQL Workbench credentials
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/food_ordering_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─── Database Models ──────────────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = 'users'
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    phone      = db.Column(db.String(15), nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    orders     = db.relationship('Order', backref='user', lazy=True)

class OTPStore(db.Model):
    __tablename__ = 'otp_store'
    id         = db.Column(db.Integer, primary_key=True)
    email      = db.Column(db.String(120), nullable=False)
    otp        = db.Column(db.String(6), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    is_used    = db.Column(db.Boolean, default=False)

class FoodItem(db.Model):
    __tablename__ = 'food_items'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price       = db.Column(db.Float, nullable=False)
    category    = db.Column(db.String(50))
    image_url   = db.Column(db.String(200))
    is_available = db.Column(db.Boolean, default=True)

class Order(db.Model):
    __tablename__ = 'orders'
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status       = db.Column(db.String(30), default='Pending')  # Pending, Confirmed, Preparing, Delivered, Cancelled
    address      = db.Column(db.Text)
    payment_mode = db.Column(db.String(30), default='Cash on Delivery')
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    items        = db.relationship('OrderItem', backref='order', lazy=True)

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id          = db.Column(db.Integer, primary_key=True)
    order_id    = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    food_item_id = db.Column(db.Integer, db.ForeignKey('food_items.id'), nullable=False)
    quantity    = db.Column(db.Integer, nullable=False)
    price       = db.Column(db.Float, nullable=False)
    food_item   = db.relationship('FoodItem')


# ─── OTP Helper ───────────────────────────────────────────────────────────────

def generate_otp():
    return ''.join(random.choices(string.digits, k=6))

def send_otp_email(email, otp):
    """
    In production: integrate SendGrid / SMTP here.
    For development: OTP is printed to console and shown on screen.
    """
    print(f"\n{'='*40}")
    print(f"  📧 OTP for {email}: {otp}")
    print(f"{'='*40}\n")
    return True

# ─── Routes: Authentication ───────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('menu'))
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name  = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        pwd   = request.form['password']

        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register'))

        user = User(name=name, email=email, phone=phone, password=pwd)
        db.session.add(user)
        db.session.commit()

        # Generate and send OTP
        otp = generate_otp()
        expires = datetime.utcnow() + timedelta(minutes=10)
        otp_entry = OTPStore(email=email, otp=otp, expires_at=expires)
        db.session.add(otp_entry)
        db.session.commit()
        send_otp_email(email, otp)

        session['pending_email'] = email
        flash(f'OTP sent! (Dev mode: check console) OTP = {otp}', 'info')
        return redirect(url_for('verify_otp'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        pwd   = request.form['password']
        user  = User.query.filter_by(email=email, password=pwd).first()

        if user:
            session['user_id'] = user.id
            session['user_name'] = user.name
            return redirect(url_for('menu'))
        else:
            flash('Invalid credentials!', 'error')

    return render_template('login.html')

@app.route('/send-otp', methods=['POST'])
def send_otp():
    email = request.form.get('email')
    user  = User.query.filter_by(email=email).first()
    if not user:
        flash('Email not registered.', 'error')
        return redirect(url_for('login'))

    otp = generate_otp()
    expires = datetime.utcnow() + timedelta(minutes=10)
    otp_entry = OTPStore(email=email, otp=otp, expires_at=expires)
    db.session.add(otp_entry)
    db.session.commit()
    send_otp_email(email, otp)

    session['pending_email'] = email
    flash(f'OTP sent! (Dev mode: check console) OTP = {otp}', 'info')
    return redirect(url_for('verify_otp'))

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'pending_email' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        entered_otp = request.form['otp']
        email = session['pending_email']

        record = OTPStore.query.filter_by(
            email=email, otp=entered_otp, is_used=False
        ).order_by(OTPStore.created_at.desc()).first()

        if record and datetime.utcnow() < record.expires_at:
            record.is_used = True
            db.session.commit()
            user = User.query.filter_by(email=email).first()
            session.pop('pending_email', None)
            session['user_id']   = user.id
            session['user_name'] = user.name
            flash('Login successful!', 'success')
            return redirect(url_for('menu'))
        else:
            flash('Invalid or expired OTP!', 'error')

    return render_template('verify_otp.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ─── Routes: Menu & Cart ──────────────────────────────────────────────────────

@app.route('/menu')
def menu():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    items      = FoodItem.query.filter_by(is_available=True).all()
    categories = list(set(item.category for item in items))
    return render_template('menu.html', items=items, categories=categories)

@app.route('/cart')
def cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('cart.html')

# ─── Routes: Orders ───────────────────────────────────────────────────────────

@app.route('/place-order', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401

    data    = request.get_json()
    items   = data.get('items', [])
    address = data.get('address', '')
    payment = data.get('payment_mode', 'Cash on Delivery')

    if not items:
        return jsonify({'success': False, 'message': 'Cart is empty'}), 400

    total = 0
    order = Order(
        user_id      = session['user_id'],
        total_amount = 0,
        address      = address,
        payment_mode = payment,
        status       = 'Confirmed'
    )
    db.session.add(order)
    db.session.flush()

    for item_data in items:
        food = FoodItem.query.get(item_data['id'])
        if food:
            qty        = item_data['quantity']
            subtotal   = food.price * qty
            total     += subtotal
            order_item = OrderItem(
                order_id     = order.id,
                food_item_id = food.id,
                quantity     = qty,
                price        = food.price
            )
            db.session.add(order_item)

    order.total_amount = total
    db.session.commit()

    return jsonify({'success': True, 'order_id': order.id, 'total': total})

@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_orders = Order.query.filter_by(user_id=session['user_id'])\
                             .order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=user_orders)

@app.route('/order/<int:order_id>')
def order_detail(order_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    order = Order.query.filter_by(id=order_id, user_id=session['user_id']).first_or_404()
    return render_template('order_detail.html', order=order)

# ─── API: Food Items ──────────────────────────────────────────────────────────

@app.route('/api/food-items')
def api_food_items():
    items = FoodItem.query.filter_by(is_available=True).all()
    return jsonify([{
        'id': i.id, 'name': i.name, 'description': i.description,
        'price': i.price, 'category': i.category, 'image_url': i.image_url
    } for i in items])

# ─── Seed Sample Data ─────────────────────────────────────────────────────────

def seed_food_items():
    if FoodItem.query.count() == 0:
        items = [
            FoodItem(name='Margherita Pizza',   description='Classic tomato, mozzarella & basil',       price=249, category='Pizza',   image_url='🍕'),
            FoodItem(name='Pepperoni Pizza',    description='Loaded with pepperoni & cheese',            price=299, category='Pizza',   image_url='🍕'),
            FoodItem(name='Veg Burger',         description='Crispy veggie patty with fresh veggies',   price=129, category='Burger',  image_url='🍔'),
            FoodItem(name='Chicken Burger',     description='Juicy grilled chicken burger',              price=169, category='Burger',  image_url='🍔'),
            FoodItem(name='French Fries',       description='Crispy golden fries with seasoning',       price=89,  category='Sides',   image_url='🍟'),
            FoodItem(name='Paneer Tikka',       description='Smoky marinated paneer cubes',             price=199, category='Starters',image_url='🧆'),
            FoodItem(name='Chicken Wings',      description='Spicy buffalo wings with dip',             price=229, category='Starters',image_url='🍗'),
            FoodItem(name='Veg Fried Rice',     description='Wok-tossed rice with fresh vegetables',   price=149, category='Rice',    image_url='🍚'),
            FoodItem(name='Chicken Biryani',    description='Fragrant basmati rice with chicken',       price=249, category='Rice',    image_url='🍛'),
            FoodItem(name='Pasta Arrabbiata',   description='Penne in spicy tomato sauce',              price=179, category='Pasta',   image_url='🍝'),
            FoodItem(name='Cold Coffee',        description='Creamy iced coffee blend',                 price=99,  category='Drinks',  image_url='☕'),
            FoodItem(name='Fresh Lime Soda',    description='Refreshing lime with soda',                price=69,  category='Drinks',  image_url='🥤'),
            FoodItem(name='Chocolate Brownie',  description='Warm fudgy brownie with ice cream',        price=119, category='Desserts',image_url='🍫'),
            FoodItem(name='Gulab Jamun',        description='Soft milk dumplings in sugar syrup',       price=79,  category='Desserts',image_url='🍮'),
        ]
        db.session.bulk_save_objects(items)
        db.session.commit()
        print("✅ Sample food items seeded!")

# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_food_items()
        print("✅ Database tables created!")
    app.run(debug=True, port=5000)

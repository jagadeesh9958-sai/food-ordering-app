# 🍽️ FoodieHub – Food Ordering App
## Flask + SQLAlchemy + MySQL + OTP Authentication

---

## 📁 Project Structure

```
food_ordering/
├── app.py                  ← Main Flask application
├── requirements.txt        ← Python dependencies
├── setup_mysql.sql         ← MySQL Workbench setup script
├── templates/
│   ├── base.html           ← Base layout with navbar
│   ├── login.html          ← Login page (password + OTP)
│   ├── register.html       ← Registration page
│   ├── verify_otp.html     ← OTP verification page
│   ├── menu.html           ← Food menu with cart
│   ├── cart.html           ← Cart & checkout
│   ├── orders.html         ← Order history
│   └── order_detail.html   ← Single order detail
└── static/
    ├── css/style.css       ← All styles
    └── js/cart.js          ← Cart utilities
```

---

## ⚙️ Setup Instructions

### Step 1 – MySQL Workbench Setup
1. Open **MySQL Workbench**
2. Connect to your local MySQL server
3. Run this SQL:
   ```sql
   CREATE DATABASE food_ordering_db CHARACTER SET utf8mb4;
   ```

### Step 2 – Update DB Password in app.py
Open `app.py` and edit line ~12:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:YOUR_PASSWORD@localhost/food_ordering_db'
```
Replace `YOUR_PASSWORD` with your MySQL root password.

### Step 3 – Install Dependencies
Open terminal in VS Code (`Ctrl + ~`) and run:
```bash
pip install -r requirements.txt
```

### Step 4 – Run the App
```bash
python app.py
```
The app will:
- Create all database tables automatically
- Seed 14 sample food items
- Start at: **http://localhost:5000**

---

## 🔐 Authentication Features

| Feature | Description |
|---------|-------------|
| Register | Name, email, phone, password – sends OTP |
| Login with Password | Direct email + password login |
| Login with OTP | Enter email → receive OTP → verify |
| OTP Validity | 10 minutes, single use |
| OTP Dev Mode | OTP shown in terminal + flash message |

### To integrate real email OTP:
Install: `pip install Flask-Mail`
Update `send_otp_email()` in `app.py` with SMTP credentials.

---

## 🗄️ Database Tables (MySQL Workbench)

| Table | Contents |
|-------|----------|
| `users` | Registered user accounts |
| `otp_store` | OTP logs with expiry |
| `food_items` | Menu items (seeded automatically) |
| `orders` | All placed orders |
| `order_items` | Individual items per order |

### View orders in MySQL Workbench:
```sql
USE food_ordering_db;
SELECT o.id, u.name, o.total_amount, o.status, o.created_at
FROM orders o JOIN users u ON o.user_id = u.id;
```

---

## 🚀 Features

- ✅ User registration with OTP verification
- ✅ Login with password OR OTP
- ✅ Browse menu by category
- ✅ Add to cart (localStorage)
- ✅ Place orders (saved to MySQL)
- ✅ View order history
- ✅ Order detail with status tracker
- ✅ All data stored in MySQL Workbench
- ✅ Beautiful responsive UI

---

## 🛠️ VS Code Tips

1. Install **Python** extension
2. Install **MySQL** extension to browse DB in VS Code
3. Use `Ctrl + ~` to open terminal
4. Use `Ctrl + Shift + P` → "Python: Select Interpreter" to pick your env

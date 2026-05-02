-- ============================================================
--  FoodieHub – MySQL Workbench Setup Script
--  Run this in MySQL Workbench before starting the app
-- ============================================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS food_ordering_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE food_ordering_db;

-- Step 2: Tables are created automatically by SQLAlchemy when you run app.py
-- But you can verify them here after running the app:

-- SHOW TABLES;
-- DESC users;
-- DESC food_items;
-- DESC orders;
-- DESC order_items;
-- DESC otp_store;

-- ============================================================
--  Useful Queries to view data in MySQL Workbench
-- ============================================================

-- View all registered users
-- SELECT id, name, email, phone, created_at FROM users;

-- View all orders with user info
-- SELECT o.id, u.name, u.email, o.total_amount, o.status, o.payment_mode, o.created_at
-- FROM orders o JOIN users u ON o.user_id = u.id
-- ORDER BY o.created_at DESC;

-- View all order items with food names
-- SELECT oi.order_id, f.name, oi.quantity, oi.price, (oi.quantity * oi.price) AS subtotal
-- FROM order_items oi JOIN food_items f ON oi.food_item_id = f.id;

-- View OTP logs
-- SELECT * FROM otp_store ORDER BY created_at DESC;

-- View all food items
-- SELECT * FROM food_items;

-- ============================================================
--  Update order status manually (for testing)
-- ============================================================
-- UPDATE orders SET status = 'Delivered' WHERE id = 1;
-- UPDATE orders SET status = 'Preparing' WHERE id = 2;

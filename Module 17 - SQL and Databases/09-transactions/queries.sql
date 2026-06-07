-- Module 17, Lesson 09: Transactions
-- Run against the schema from lesson 03 or a fresh database

-- ============================================================
-- Setup: create a simple accounts table for demonstration
-- ============================================================
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS accounts;

CREATE TABLE accounts (
    id      SERIAL PRIMARY KEY,
    name    TEXT NOT NULL,
    balance NUMERIC(12, 2) NOT NULL CHECK (balance >= 0)
);

CREATE TABLE products (
    id    SERIAL PRIMARY KEY,
    name  TEXT NOT NULL,
    price NUMERIC(10, 2) NOT NULL
);

CREATE TABLE orders (
    id         SERIAL PRIMARY KEY,
    user_id    INT NOT NULL,
    total      NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE order_items (
    id         SERIAL PRIMARY KEY,
    order_id   INT REFERENCES orders(id),
    product_id INT REFERENCES products(id),
    quantity   INT DEFAULT 1
);

INSERT INTO accounts (name, balance) VALUES
    ('Alice', 1000.00),
    ('Bob',    500.00);

INSERT INTO products (name, price) VALUES
    ('Widget A', 29.99),
    ('Widget B', 49.99);

-- ============================================================
-- Example 1: Successful bank transfer (both updates commit)
-- ============================================================
BEGIN;

UPDATE accounts SET balance = balance - 100 WHERE id = 1;  -- Alice pays
UPDATE accounts SET balance = balance + 100 WHERE id = 2;  -- Bob receives

COMMIT;

SELECT name, balance FROM accounts;
-- Alice: 900.00, Bob: 600.00

-- ============================================================
-- Example 2: Failed transfer rolls back (simulated error)
-- ============================================================
BEGIN;

UPDATE accounts SET balance = balance - 5000 WHERE id = 1;  -- would violate CHECK
-- In a real scenario an application error triggers ROLLBACK:

ROLLBACK;  -- Alice stays at 900.00

SELECT name, balance FROM accounts;  -- unchanged

-- ============================================================
-- Example 3: Savepoints
-- ============================================================
BEGIN;

INSERT INTO orders (user_id, total) VALUES (1, 79.98) RETURNING id;

SAVEPOINT after_order;

-- Pretend we tried the wrong product id (999 doesn't exist → FK error)
-- In a real app the error fires ROLLBACK TO savepoint; here we simulate:
ROLLBACK TO after_order;

-- Now insert with the correct product
INSERT INTO order_items (order_id, product_id, quantity)
    VALUES (currval('orders_id_seq'), 1, 1);

INSERT INTO order_items (order_id, product_id, quantity)
    VALUES (currval('orders_id_seq'), 2, 1);

COMMIT;

SELECT o.id, o.total, oi.product_id, oi.quantity
FROM orders o
JOIN order_items oi ON oi.order_id = o.id;

-- ============================================================
-- Example 4: Explicit locking (SELECT FOR UPDATE)
-- ============================================================
-- Simulate reading a row with an intent to update it, preventing
-- another transaction from modifying it simultaneously.
BEGIN;

SELECT balance FROM accounts WHERE id = 1 FOR UPDATE;
-- Row is now locked; another transaction trying to update id=1 will wait

UPDATE accounts SET balance = balance + 50 WHERE id = 1;

COMMIT;

SELECT name, balance FROM accounts WHERE id = 1;
-- Alice: 950.00

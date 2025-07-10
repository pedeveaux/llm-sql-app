CREATE SCHEMA IF NOT EXISTS widgets;

SET search_path TO widgets;

-- Drop tables in dependency order to avoid FK issues on rebuild
DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

-- Customers table
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    region TEXT
);

-- Products table
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL
);

-- Orders table
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    order_date DATE NOT NULL,
    status TEXT CHECK (status IN ('pending', 'shipped', 'cancelled')) NOT NULL DEFAULT 'pending'
);

-- Order Items table
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    price_per_unit NUMERIC(10, 2) NOT NULL CHECK (price_per_unit >= 0)
);

-- Shipments table
CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL UNIQUE REFERENCES orders(id) ON DELETE CASCADE,
    shipped_date DATE,
    tracking_number TEXT
);


-- Create read_only app_user
CREATE USER app_user WITH PASSWORD 'readonly_password';
GRANT CONNECT ON DATABASE mydb TO app_user;
GRANT USAGE ON SCHEMA widgets TO app_user;
GRANT SELECT ON ALL TABLES IN SCHEMA widgets TO app_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA widgets
GRANT SELECT ON TABLES TO app_user;
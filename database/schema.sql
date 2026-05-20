-- E-Commerce Database Schema
CREATE DATABASE IF NOT EXISTS ecommerce_db;
USE ecommerce_db;

-- Categories Table
CREATE TABLE IF NOT EXISTS categories (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products Table
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    category_id INT,
    stock_quantity INT NOT NULL DEFAULT 0,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

-- Cart Table
CREATE TABLE IF NOT EXISTS cart (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_cart_item (user_id, product_id)
);

-- Seed Data: Categories
INSERT INTO categories (name, description) VALUES
('Electronics', 'Electronic devices and gadgets including smartphones, laptops, tablets, and accessories'),
('Fashion', 'Clothing, footwear, and accessories for men and women'),
('Home & Garden', 'Furniture, decor, and garden essentials for your home');

-- Seed Data: Products
INSERT INTO products (name, description, price, category_id, stock_quantity, image_url) VALUES
('Wireless Bluetooth Headphones', 'High-quality wireless headphones with noise cancellation and 30-hour battery life', 79.99, 1, 150, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'),
('Smartphone Pro Max', 'Latest flagship smartphone with 6.7-inch display, 5G connectivity, and 108MP camera', 999.99, 1, 50, 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'),
('Ultra Slim Laptop 15"', 'Powerful laptop with 16GB RAM, 512GB SSD, and 15.6-inch 4K display', 1299.99, 1, 30, 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400'),
('Smart Watch Series 8', 'Advanced smartwatch with health monitoring, GPS, and 7-day battery life', 349.99, 1, 80, 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'),
('Portable Wireless Speaker', 'Waterproof portable speaker with 360-degree sound and 24-hour playtime', 129.99, 1, 200, 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400'),
('Classic Denim Jacket', 'Timeless denim jacket with vintage wash, perfect for casual wear', 89.99, 2, 100, 'https://images.unsplash.com/photo-1576995853123-5a10305d93c0?w=400'),
('Running Sports Shoes', 'Lightweight breathable running shoes with cushioned sole and ergonomic design', 119.99, 2, 150, 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'),
('Leather Crossbody Bag', 'Genuine leather crossbody bag with multiple compartments and adjustable strap', 159.99, 2, 75, 'https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=400'),
('Cotton Casual T-Shirt', 'Premium cotton t-shirt with comfortable fit and breathable fabric', 34.99, 2, 300, 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400'),
('Modern Table Lamp', 'Elegant modern table lamp with LED bulb and touch control dimming', 69.99, 3, 90, 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400'),
('Indoor Plant Pot Set', 'Set of 3 ceramic plant pots with drainage holes and bamboo trays', 44.99, 3, 120, 'https://images.unsplash.com/photo-1485955900006-10f4d324d411?w=400'),
('Memory Foam Pillows (2 Pack)', 'Premium memory foam pillows with cooling gel and washable covers', 79.99, 3, 85, 'https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?w=400');

-- Seed Data: Users
INSERT INTO users (username, email, password_hash) VALUES
('john_doe', 'john@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4gF.YVvu7dX7GUXW');

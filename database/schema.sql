CREATE DATABASE IF NOT EXISTS cloudkart CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cloudkart;
CREATE TABLE IF NOT EXISTS products (
  id INT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  price DECIMAL(10,2) NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  quantity INT NOT NULL,
  total DECIMAL(12,2) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id)
);
INSERT IGNORE INTO products (id,name,price) VALUES
 (1,'Wireless Mouse',799.00), (2,'Mechanical Keyboard',2499.00), (3,'USB-C Hub',1299.00);

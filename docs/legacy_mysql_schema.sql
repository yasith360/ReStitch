CREATE DATABASE IF NOT EXISTS restitch_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE restitch_db;

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(190) NOT NULL UNIQUE,
    phone VARCHAR(30) NOT NULL,
    location VARCHAR(140) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('tailor','maker','buyer','admin') NOT NULL DEFAULT 'buyer',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS fabric_listings (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tailor_id INT UNSIGNED NOT NULL,
    title VARCHAR(140) NOT NULL,
    material VARCHAR(60) NOT NULL,
    color VARCHAR(60) NOT NULL,
    condition_label ENUM('new','good','usable') NOT NULL DEFAULT 'good',
    length_cm DECIMAL(8,2) NOT NULL,
    width_cm DECIMAL(8,2) NOT NULL,
    total_pieces INT UNSIGNED NOT NULL,
    remaining_pieces INT UNSIGNED NOT NULL,
    price_per_piece DECIMAL(10,2) NOT NULL DEFAULT 0,
    location VARCHAR(140) NOT NULL,
    description TEXT NOT NULL,
    image_path VARCHAR(255) NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_fabric_tailor FOREIGN KEY (tailor_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_fabric_search (material, color, is_active),
    INDEX idx_fabric_owner (tailor_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS fabric_requests (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    listing_id INT UNSIGNED NOT NULL,
    maker_id INT UNSIGNED NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    note VARCHAR(500) NULL,
    status ENUM('pending','approved','rejected','collected') NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_request_listing FOREIGN KEY (listing_id) REFERENCES fabric_listings(id) ON DELETE CASCADE,
    CONSTRAINT fk_request_maker FOREIGN KEY (maker_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_request_listing_status (listing_id, status),
    INDEX idx_request_maker (maker_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS products (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    maker_id INT UNSIGNED NOT NULL,
    name VARCHAR(140) NOT NULL,
    category VARCHAR(60) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    stock INT UNSIGNED NOT NULL DEFAULT 1,
    image_path VARCHAR(255) NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_product_maker FOREIGN KEY (maker_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_product_search (category, is_active),
    INDEX idx_product_maker (maker_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS product_orders (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    product_id INT UNSIGNED NOT NULL,
    buyer_id INT UNSIGNED NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    contact_name VARCHAR(100) NOT NULL,
    contact_phone VARCHAR(30) NOT NULL,
    pickup_address VARCHAR(200) NOT NULL,
    buyer_note VARCHAR(500) NULL,
    status ENUM('pending','accepted','ready','completed','cancelled') NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_order_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    CONSTRAINT fk_order_buyer FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_order_buyer (buyer_id, created_at),
    INDEX idx_order_product_status (product_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

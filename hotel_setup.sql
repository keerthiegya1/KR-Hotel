CREATE DATABASE IF NOT EXISTS hotel_booking_db;
use hotel_booking_db;

-- hotel_setup_corrected.sql
-- This file sets up the MySQL database schema and populates it with initial data
-- ensuring tables are dropped in the correct order to handle foreign key constraints.

-- IMPORTANT: Replace 'your_database_name' with the actual name of your database.
-- First, ensure you are using the correct database.
USE hotel_booking_db; -- Make sure you have created this database first, e.g., CREATE DATABASE hotel_booking_db;

-- 1. Drop tables in the correct order to avoid foreign key constraint errors.
--    'bookings' depends on 'room', so 'bookings' must be dropped first.
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS room;

-- 2. Create the 'room' table
CREATE TABLE room (
    id INT AUTO_INCREMENT PRIMARY KEY,
    number VARCHAR(10) UNIQUE NOT NULL,
    type VARCHAR(50) NOT NULL,
    price FLOAT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE
);

-- 3. Create the 'bookings' table
CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    customer_email VARCHAR(120),
    customer_phone VARCHAR(20),
    room_id INT,
    check_in VARCHAR(20),
    check_out VARCHAR(20),
    num_persons INT,
    is_paid BOOLEAN DEFAULT FALSE,
    status VARCHAR(50) DEFAULT 'pending',
    FOREIGN KEY (room_id) REFERENCES room(id)
);

-- 4. Populate the 'room' table with sample data
INSERT INTO room (number, type, price, is_available) VALUES
('306', 'Single', 100.0, TRUE),
('102', 'Double', 200.0, TRUE),
('201', 'Suite', 250.0, TRUE),
('202', 'Suite', 250.0, TRUE),
('105', 'Double', 200.0, TRUE),
('209', 'Twin', 150.0, TRUE),
('308', 'Twin', 150.0, TRUE),
('406', 'Single', 100.0, TRUE),
('108', 'Single', 100.0, TRUE),
('307', 'Double', 200.0, TRUE),
('124', 'Suite', 250.0, TRUE),
('501', 'Penthouse', 500.0, TRUE),
('502', 'Penthouse', 500.0, TRUE),
('401', 'Double', 200.0, TRUE),
('402', 'Single', 100.0, TRUE),
('301', 'Twin', 150.0, TRUE);

-- You can optionally add a print-like message
-- SELECT 'Database schema created and sample rooms added.' AS Message;
DROP TABLE IF EXISTS bookings;

DROP TABLE IF EXISTS room;

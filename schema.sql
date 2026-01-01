-- Bank Management System Database Schema
-- MySQL Database Setup Script

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS bank_db;
USE bank_db;

-- Drop existing tables if they exist
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS users;

-- Create users table
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    password VARCHAR(255) NOT NULL,
    account_number BIGINT UNIQUE NOT NULL,
    balance DECIMAL(10,2) DEFAULT 0.00,
    role ENUM('customer', 'admin') NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_account (account_number)
);

-- Create transactions table
CREATE TABLE transactions (
    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    type ENUM('deposit', 'withdraw', 'transfer') NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    balance_after DECIMAL(10,2) NOT NULL,
    details VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_time (user_id, timestamp)
);

-- Create employees table
CREATE TABLE employees (
    emp_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(100) NOT NULL,
    salary DECIMAL(10,2) NOT NULL
);

-- ============================================================================
-- SEED DATA - Sample Users, Employees, and Transactions
-- ============================================================================
-- This section contains sample data for testing and development purposes.
-- All passwords are hashed using Werkzeug's generate_password_hash() function.
--
-- DEFAULT LOGIN CREDENTIALS:
-- -------------------------
-- Admin Account:
--   Email: admin@bank.com
--   Password: admin123
--   Account Number: 1000000001
--
-- Customer Accounts (all use password: customer123):
--   1. john@example.com   - Account: 1234567890 - Balance: $5,000.00
--   2. jane@example.com   - Account: 9876543210 - Balance: $7,500.50
--   3. bob@example.com    - Account: 5555555555 - Balance: $3,200.75
--   4. alice@example.com  - Account: 1111222233 - Balance: $10,000.00
--   5. charlie@example.com- Account: 2222333344 - Balance: $15,250.00
-- ============================================================================

-- Insert sample admin user
-- Password: admin123 (hashed using Werkzeug scrypt algorithm)
INSERT INTO users (name, email, phone, password, account_number, balance, role) VALUES
('Admin User', 'admin@bank.com', '1234567890', 'scrypt:32768:8:1$dMBglvHKZxKXJV8w$134b95475309580ac6dfed675f5cc79553e1f2983d8be8d7c37dc5505da6df20d777de30d11e9760522ca106dcad324770448bb1a641748b455dd1d1fd1510db', 1000000001, 0.00, 'admin');

-- Insert sample customer accounts with various balances
-- All customers use password: customer123 (hashed using Werkzeug scrypt algorithm)
INSERT INTO users (name, email, phone, password, account_number, balance, role) VALUES
('John Doe', 'john@example.com', '5551234567', 'scrypt:32768:8:1$yIfVJqnEffRNFF7R$485cecae3c6ba76a931123bcf58153247dc5b4a807de0e8a41ea053f2a613d6836a2dba5c8d6051747bdf1b7855922b0d75045642db217041c8e46aae45df666', 1234567890, 5000.00, 'customer'),
('Jane Smith', 'jane@example.com', '5559876543', 'scrypt:32768:8:1$yIfVJqnEffRNFF7R$485cecae3c6ba76a931123bcf58153247dc5b4a807de0e8a41ea053f2a613d6836a2dba5c8d6051747bdf1b7855922b0d75045642db217041c8e46aae45df666', 9876543210, 7500.50, 'customer'),
('Bob Johnson', 'bob@example.com', '5555551234', 'scrypt:32768:8:1$yIfVJqnEffRNFF7R$485cecae3c6ba76a931123bcf58153247dc5b4a807de0e8a41ea053f2a613d6836a2dba5c8d6051747bdf1b7855922b0d75045642db217041c8e46aae45df666', 5555555555, 3200.75, 'customer'),
('Alice Williams', 'alice@example.com', '5554443333', 'scrypt:32768:8:1$yIfVJqnEffRNFF7R$485cecae3c6ba76a931123bcf58153247dc5b4a807de0e8a41ea053f2a613d6836a2dba5c8d6051747bdf1b7855922b0d75045642db217041c8e46aae45df666', 1111222233, 10000.00, 'customer'),
('Charlie Brown', 'charlie@example.com', '5556667777', 'scrypt:32768:8:1$yIfVJqnEffRNFF7R$485cecae3c6ba76a931123bcf58153247dc5b4a807de0e8a41ea053f2a613d6836a2dba5c8d6051747bdf1b7855922b0d75045642db217041c8e46aae45df666', 2222333344, 15250.00, 'customer');

-- Insert sample employees with different roles and salaries
-- This data is used for testing the admin dashboard employee salary chart
INSERT INTO employees (name, role, salary) VALUES
('Michael Brown', 'Branch Manager', 75000.00),
('Sarah Davis', 'Loan Officer', 55000.00),
('David Wilson', 'Teller', 35000.00),
('Emily Taylor', 'Customer Service Rep', 40000.00),
('James Anderson', 'Financial Advisor', 65000.00),
('Patricia Martinez', 'Assistant Manager', 50000.00);

-- Insert sample transactions for testing charts and transaction history
-- These transactions create a realistic history for the customer dashboard line chart
-- User IDs: 2=John, 3=Jane, 4=Bob, 5=Alice, 6=Charlie

-- John Doe's transactions (user_id = 2)
INSERT INTO transactions (user_id, type, amount, timestamp, balance_after, details) VALUES
(2, 'deposit', 1000.00, '2024-01-15 10:30:00', 6000.00, 'Initial deposit'),
(2, 'withdraw', 500.00, '2024-01-20 14:15:00', 5500.00, 'ATM withdrawal'),
(2, 'deposit', 250.00, '2024-02-05 09:45:00', 5750.00, 'Cash deposit'),
(2, 'transfer', -750.00, '2024-02-10 16:20:00', 5000.00, 'Transfer to account 9876543210'),
(2, 'deposit', 1500.00, '2024-02-25 11:00:00', 6500.00, 'Paycheck deposit'),
(2, 'withdraw', 1500.00, '2024-03-01 15:30:00', 5000.00, 'Rent payment');

-- Jane Smith's transactions (user_id = 3)
INSERT INTO transactions (user_id, type, amount, timestamp, balance_after, details) VALUES
(3, 'deposit', 2000.00, '2024-01-10 11:00:00', 9500.50, 'Salary deposit'),
(3, 'transfer', 750.00, '2024-02-10 16:20:00', 10250.50, 'Transfer from account 1234567890'),
(3, 'withdraw', 2750.00, '2024-02-15 13:30:00', 7500.50, 'Bill payment'),
(3, 'deposit', 3000.00, '2024-02-28 10:00:00', 10500.50, 'Bonus payment'),
(3, 'withdraw', 3000.00, '2024-03-05 14:00:00', 7500.50, 'Investment transfer');

-- Bob Johnson's transactions (user_id = 4)
INSERT INTO transactions (user_id, type, amount, timestamp, balance_after, details) VALUES
(4, 'deposit', 500.00, '2024-01-18 15:00:00', 3700.75, 'Check deposit'),
(4, 'withdraw', 500.00, '2024-02-01 10:10:00', 3200.75, 'Cash withdrawal'),
(4, 'deposit', 800.00, '2024-02-20 09:30:00', 4000.75, 'Freelance payment'),
(4, 'withdraw', 800.00, '2024-03-10 16:45:00', 3200.75, 'Utility bills');

-- Alice Williams's transactions (user_id = 5)
INSERT INTO transactions (user_id, type, amount, timestamp, balance_after, details) VALUES
(5, 'deposit', 5000.00, '2024-01-05 08:30:00', 15000.00, 'Business deposit'),
(5, 'withdraw', 5000.00, '2024-02-20 12:00:00', 10000.00, 'Investment withdrawal'),
(5, 'deposit', 2500.00, '2024-03-01 10:15:00', 12500.00, 'Client payment'),
(5, 'withdraw', 2500.00, '2024-03-15 14:30:00', 10000.00, 'Business expense');

-- Charlie Brown's transactions (user_id = 6)
INSERT INTO transactions (user_id, type, amount, timestamp, balance_after, details) VALUES
(6, 'deposit', 10000.00, '2024-01-08 09:00:00', 25250.00, 'Initial business capital'),
(6, 'withdraw', 5000.00, '2024-01-25 11:30:00', 20250.00, 'Equipment purchase'),
(6, 'deposit', 3000.00, '2024-02-12 10:45:00', 23250.00, 'Sales revenue'),
(6, 'withdraw', 8000.00, '2024-02-28 15:00:00', 15250.00, 'Inventory purchase'),
(6, 'transfer', -2000.00, '2024-03-10 13:20:00', 13250.00, 'Transfer to account 1234567890'),
(6, 'deposit', 2000.00, '2024-03-20 09:30:00', 15250.00, 'Customer payment');

-- ============================================================================
-- DATABASE SETUP INSTRUCTIONS
-- ============================================================================
-- 
-- To set up the Bank Management System database:
--
-- 1. Create the database:
--    mysql -u root -p
--    CREATE DATABASE bank_db;
--    USE bank_db;
--
-- 2. Run this schema file:
--    SOURCE /path/to/schema.sql;
--    -- OR from command line:
--    mysql -u root -p bank_db < schema.sql
--
-- 3. Verify the setup:
--    SHOW TABLES;
--    SELECT COUNT(*) FROM users;
--    SELECT COUNT(*) FROM employees;
--    SELECT COUNT(*) FROM transactions;
--
-- 4. Update config.py with your database credentials:
--    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://appuser:app123@localhost/bank_db'
--
-- 5. Start the Flask application:
--    cd bank_management
--    python app.py
--
-- 6. Access the application:
--    Open browser to http://localhost:5000
--    Login with admin@bank.com / admin123 or any customer account
--
-- NOTES:
-- - All sample passwords are hashed using Werkzeug's scrypt algorithm
-- - The admin account has zero balance (admins don't have banking accounts)
-- - Customer accounts have varying balances for realistic testing
-- - Transactions are dated across multiple months for chart visualization
-- - Employee data is used for the admin dashboard salary chart
-- - Foreign key constraints ensure referential integrity
-- - Indexes are created on frequently queried columns for performance
--
-- SECURITY REMINDER:
-- - Change the admin password after initial setup in production
-- - Use environment variables for database credentials
-- - Never commit real passwords or sensitive data to version control
-- ============================================================================

-- Create MySQL user for Bank Management System
-- Run this as root user first: mysql -u root -p < create_user.sql

-- Create the appuser if it doesn't exist
CREATE USER IF NOT EXISTS 'appuser'@'localhost' IDENTIFIED BY 'app123';

-- Grant all privileges on bank_db database
GRANT ALL PRIVILEGES ON bank_db.* TO 'appuser'@'localhost';

-- Grant privilege to create database
GRANT CREATE ON *.* TO 'appuser'@'localhost';

-- Apply the changes
FLUSH PRIVILEGES;

-- Verify user was created
SELECT User, Host FROM mysql.user WHERE User = 'appuser';

-- Show granted privileges
SHOW GRANTS FOR 'appuser'@'localhost';

@echo off
REM Bank Management System - Complete Setup Script
REM This script creates the MySQL user and sets up the database

echo ========================================
echo Bank Management System - Complete Setup
echo ========================================
echo.

set MYSQL_PATH="C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"

echo Checking MySQL installation...
if not exist %MYSQL_PATH% (
    echo ERROR: MySQL not found at %MYSQL_PATH%
    echo Please update the MYSQL_PATH variable in this script.
    pause
    exit /b 1
)

echo MySQL found!
echo.
echo This script will:
echo   1. Create MySQL user 'appuser' with password 'app123'
echo   2. Create the bank_db database
echo   3. Create all required tables
echo   4. Insert sample data
echo.
echo Please enter your MySQL ROOT password when prompted.
echo (This is needed only once to create the appuser)
echo.

echo Step 1: Creating MySQL user 'appuser'...
%MYSQL_PATH% -u root -p < "%~dp0create_user.sql"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo WARNING: User creation failed or user already exists.
    echo Continuing with database setup...
    echo.
)

echo.
echo Step 2: Setting up database with appuser...
%MYSQL_PATH% -u appuser -papp123 < "%~dp0schema.sql"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo Setup completed successfully!
    echo ========================================
    echo.
    echo MySQL Credentials:
    echo   Username: appuser
    echo   Password: app123
    echo   Database: bank_db
    echo.
    echo You can now run the application:
    echo   cd bank_management
    echo   python app.py
    echo.
    echo Then open: http://localhost:5000
    echo.
    echo Default Login:
    echo   Admin: admin@bank.com / Admin123
    echo   Customer: john.doe@example.com / Password123
    echo.
) else (
    echo.
    echo ========================================
    echo Database setup failed!
    echo ========================================
    echo.
    echo Please check:
    echo   1. MySQL is running
    echo   2. appuser was created successfully
    echo   3. You have necessary permissions
    echo.
    echo To manually create the user, run as root:
    echo   mysql -u root -p
    echo   Then: source %~dp0create_user.sql
    echo.
)

pause

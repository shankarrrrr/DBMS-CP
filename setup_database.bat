@echo off
REM Bank Management System - Database Setup Script
REM This script initializes the MySQL database

echo ========================================
echo Bank Management System - Database Setup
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
echo   1. Create the bank_db database
echo   2. Create all required tables
echo   3. Insert sample data
echo.
echo Please enter your MySQL appuser password when prompted (default: app123).
echo.

%MYSQL_PATH% -u appuser -papp123 < "%~dp0schema.sql"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo Database setup completed successfully!
    echo ========================================
    echo.
    echo You can now run the application:
    echo   python app.py
    echo.
) else (
    echo.
    echo ========================================
    echo Database setup failed!
    echo ========================================
    echo.
    echo Please check:
    echo   1. MySQL is running
    echo   2. appuser password is correct (default: app123)
    echo   3. You have necessary permissions
    echo.
)

pause

@echo off
REM Bank Management System - Quick Start Script

echo ========================================
echo Bank Management System - Quick Start
echo ========================================
echo.

echo Step 1: Installing cryptography package...
pip install cryptography
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install cryptography
    pause
    exit /b 1
)
echo ✓ Cryptography installed
echo.

echo Step 2: Setting up MySQL user and database...
echo.
call setup_complete.bat

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the application, run:
echo   cd bank_management
echo   python app.py
echo.
echo Then open your browser to: http://localhost:5000
echo.
echo Default credentials:
echo   Admin: admin@bank.com / Admin123
echo   Customer: john.doe@example.com / Password123
echo.
pause

@echo off
echo ====================================
echo New Adarsh School Website Setup
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed. Please install Python 3.8 or higher.
    echo Visit: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found!
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

echo Dependencies installed successfully!
echo.

REM Initialize database and create admin user
echo Initializing database and creating admin user...
python init_db.py

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo Starting the application...
echo.
echo Access the website at: http://127.0.0.1:5000
echo Admin panel at: http://127.0.0.1:5000/admin/login
echo.
echo Default Admin Credentials:
echo   Username: admin
echo   Password: admin123
echo.

python app.py
pause

@echo off
echo ============================================
echo    MiniDrive Quick Setup Script
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo [1/6] Checking Python installation...
python --version
echo.

echo [2/6] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created successfully
) else (
    echo Virtual environment already exists
)
echo.

echo [3/6] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo [4/6] Installing dependencies...
pip install -r requirements.txt
echo.

echo [5/6] Checking for .env file...
if not exist .env (
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo ============================================
    echo IMPORTANT: Please edit .env file and add your AWS credentials!
    echo ============================================
    echo.
    pause
) else (
    echo .env file already exists
)
echo.

echo [6/6] Testing AWS connectivity...
python test_aws.py
echo.

echo ============================================
echo Setup complete!
echo ============================================
echo.
echo To run the application:
echo   1. Ensure .env is configured with AWS credentials
echo   2. Run: python app.py
echo   3. Open browser: http://localhost:5000
echo.
pause

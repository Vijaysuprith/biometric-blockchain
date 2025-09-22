@echo off
echo ================================================
echo BIOMETRIC BLOCKCHAIN WEB APPLICATION
echo ================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found. Please install Python 3.7+ and try again.
    echo You can download Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found. Setting up the application...
echo.

REM Install dependencies
echo Installing dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install dependencies. Please check your Python installation.
    pause
    exit /b 1
)

REM Setup fingerprint database
echo Setting up fingerprint database...
python setup_fingerprints.py

REM Start the web application
echo.
echo Starting web application...
echo Server will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python start_web.py

pause

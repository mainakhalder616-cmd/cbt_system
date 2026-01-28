@echo off
TITLE Government Exam System Launcher
COLOR 0A

echo ==================================================
echo      STARTING EXAM SYSTEM (DO NOT CLOSE)
echo ==================================================

:: 1. Check if Python is available
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not found! 
    echo Please install Python and check "Add to PATH".
    pause
    exit
)

:: 2. Install requirements (Silent mode, only shows errors)
echo [INFO] Checking for required libraries...
pip install flask pandas openpyxl >nul 2>&1

:: 3. Open Browser automatically after 3 seconds
echo [INFO] Launching Browser...
timeout /t 3 >nul
start http://127.0.0.1:5000

:: 4. Run the App
echo [SUCCESS] System is running!
echo Press CTRL+C or close this window to stop the server.
echo.
python app.py

pause
@echo off
echo ===================================================
echo Starting Medical Billing System...
echo ===================================================

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Error: Python virtual environment "venv" was not found in this directory.
    echo Please make sure the venv folder exists.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Launching FastAPI server...
python -m uvicorn app.main:app --reload

pause

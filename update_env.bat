@echo off
setlocal enableextensions
cd /d "%~dp0"

echo [INFO] Setting up Python virtual environment and installing dependencies.

REM Create virtual environment if it doesn't exist
if not exist .venv\Scripts\activate.bat (
  echo [INFO] Python virtual environment not found. Creating...
  python -m venv .venv
  if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment. Please check your Python installation.
    pause
    exit /b 1
  )
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Update pip
echo [INFO] Updating pip...
python -m pip install --upgrade pip

REM Install requirements
echo [INFO] Installing dependencies from requirements.txt...
pip install -r requirements.txt

echo [SUCCESS] Environment update is complete.
pause

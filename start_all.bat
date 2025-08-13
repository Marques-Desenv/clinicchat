@echo off
setlocal enableextensions
cd /d "%~dp0"

echo ==============================
echo  ClinicChat - Start All Services
echo ==============================

REM Activate virtual environment if it exists
if exist .venv\Scripts\activate.bat (
  call .venv\Scripts\activate.bat
)

REM Set ports
set API_PORT=8000
set DASHBOARD_PORT=8080
set FRONTEND_PORT=3001

REM Start main API
echo [INFO] Starting Main API on port %API_PORT%...
start "ClinicChat API" python main.py

REM Start Dashboard Backend
echo [INFO] Starting Dashboard Backend on port %DASHBOARD_PORT%...
start "ClinicChat Dashboard" uvicorn web_interface:app --host 0.0.0.0 --port %DASHBOARD_PORT%

REM Start Frontend
if exist frontend (
  echo [INFO] Starting Frontend on port %FRONTEND_PORT%...
  start "ClinicChat Frontend" cmd /c "cd frontend && npm run dev -- -p %FRONTEND_PORT%"
)

echo [OK] All services are starting up.
endlocal

@echo off
setlocal enableextensions
cd /d "%~dp0"

echo ==============================
echo  ClinicChat - Start Services
echo ==============================

REM 1) Verificar/ativar venv
if not exist .venv\Scripts\activate.bat (
  echo [INFO] venv nao encontrado. Criando .venv...
  where py >nul 2>nul && (py -3 -m venv .venv) || (python -m venv .venv)
  if errorlevel 1 (
    echo [ERRO] Nao foi possivel criar o venv. Verifique a instalacao do Python.
    pause & exit /b 1
  )
)
call .venv\Scripts\activate.bat

REM 2) Atualizar dependencias Python
if exist requirements.txt (
  echo [INFO] Instalando/atualizando dependencias Python...
  python -m pip install --upgrade pip setuptools wheel >nul
  pip install -r requirements.txt
) else (
  echo [WARN] requirements.txt nao encontrado. Pulando instalacao de deps Python.
)

REM 3) Variaveis de ambiente
set DASHBOARD_PORT=8080
set API_PORT=8000
set FRONTEND_PORT=3001
set FRONTEND_ORIGIN=http://localhost:%FRONTEND_PORT%
set NEXT_PUBLIC_API_BASE=http://localhost:%DASHBOARD_PORT%

REM 4) Iniciar API principal (main.py)
echo [INFO] Iniciando API principal (main.py)...
start "ClinicChat API" cmd /k "cd /d %CD% && call .venv\Scripts\activate.bat && python main.py"

REM 5) Iniciar Dashboard FastAPI (web_interface.py via uvicorn)
echo [INFO] Iniciando Dashboard FastAPI (porta %DASHBOARD_PORT%)...
start "ClinicChat Dashboard" cmd /k "cd /d %%CD%% && call .venv\Scripts\activate.bat && set FRONTEND_ORIGIN=%%FRONTEND_ORIGIN%% && uvicorn web_interface:app --host 0.0.0.0 --port %%DASHBOARD_PORT%% --reload"

REM 6) Iniciar Frontend (Next.js) se existir pasta frontend
if exist frontend (
  echo [INFO] Preparando Frontend Next.js...
  where node >nul 2>nul || (
    echo [ERRO] Node.js nao encontrado no PATH. Instale o Node para rodar o frontend.
    goto open_browser
  )
  if not exist frontend\node_modules (
    echo [INFO] Instalando dependencias do frontend...
    start "NPM Install (frontend)" cmd /k "cd /d frontend && npm install"
    timeout /t 3 >nul
  )
  echo [INFO] Iniciando Frontend (porta %FRONTEND_PORT%)...
  start "ClinicChat Frontend" cmd /k "cd /d frontend && set NEXT_PUBLIC_API_BASE=%%NEXT_PUBLIC_API_BASE%% && npx next dev -p %%FRONTEND_PORT%%"
) else (
  echo [WARN] Pasta 'frontend' nao encontrada. Pulando frontend.
)

REM 7) (Opcional) Iniciar Cloudflare Tunnel
REM start "Cloudflared" cmd /k "cloudflared tunnel --config cloudflared\config.yml run"

:open_browser
REM 8) Abrir navegadores
start http://127.0.0.1:%DASHBOARD_PORT%
if exist frontend start http://127.0.0.1:%FRONTEND_PORT%/conversas

echo [OK] Servicos iniciados. Feche as janelas para encerrar cada processo.
endlocal

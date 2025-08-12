@echo off
setlocal enableextensions
cd /d "%~dp0"

echo [1/5] Verificando venv...
if not exist ".venv\Scripts\activate.bat" (
  echo      venv nao encontrado. Criando...
  where py >nul 2>nul && (py -3 -m venv .venv) || (python -m venv .venv)
  if errorlevel 1 (
    echo ERRO: Nao foi possivel criar o venv. Verifique a instalacao do Python.
    exit /b 1
  )
)

echo [2/5] Ativando venv...
call ".venv\Scripts\activate.bat"

echo [3/5] Atualizando pip/setuptools/wheel...
python -m pip install --upgrade pip setuptools wheel

echo [4/5] Instalando dependencias do requirements.txt...
if not exist "requirements.txt" (
  echo ERRO: Arquivo requirements.txt nao encontrado na raiz do projeto.
  exit /b 1
)
pip install -r requirements.txt

echo [5/5] Concluido. Ambiente atualizado.
echo.
echo Deixe esta janela aberta para manter o venv ativo.
pause
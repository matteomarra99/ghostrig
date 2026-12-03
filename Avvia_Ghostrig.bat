@echo off
title GHOSTRIG - PC Hardware & Gaming Upgrade Advisor
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato. Installa Python 3.10+ da python.org spuntando "Add Python to PATH".
    pause
    exit /b
)

if not exist ".venv\Scripts\ghostrig.exe" (
    echo Prima configurazione in corso, attendi qualche secondo...
    python -m venv .venv
    ".venv\Scripts\pip.exe" install -q .
)

".venv\Scripts\python.exe" -m ghostrig.cli
echo.
pause

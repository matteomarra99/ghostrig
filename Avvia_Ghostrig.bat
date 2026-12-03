@echo off
title GHOSTRIG - PC Hardware & Gaming Upgrade Advisor
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.10+ from python.org and check "Add Python to PATH".
    pause
    exit /b
)

if not exist ".venv\Scripts\ghostrig.exe" (
    echo First-time setup in progress, please wait a few seconds...
    python -m venv .venv
    ".venv\Scripts\pip.exe" install -q .
)

if not "%~1"=="" (
    ".venv\Scripts\python.exe" -m ghostrig.cli %*
    echo.
    pause
    exit /b
)

:menu
cls
echo ========================================================
echo       GHOSTRIG - PC Hardware ^& Upgrade Advisor
echo ========================================================
echo.
echo   Select a target gaming profile:
echo.
echo     [1] 1080p       - Full HD Gaming
echo     [2] 1440p       - QHD Gaming (Default)
echo     [3] 4K          - 2160p Ultra / GPU-Heavy
echo     [4] Competitive - High FPS / eSports (CPU-Heavy)
echo.
echo     [0] Exit
echo.
choice /c 12340 /n /m "Press a number [1-4] or [0] to exit: "

if errorlevel 5 exit /b
if errorlevel 4 set "RES=competitive" & goto run
if errorlevel 3 set "RES=4k" & goto run
if errorlevel 2 set "RES=1440p" & goto run
if errorlevel 1 set "RES=1080p" & goto run

:run
cls
echo Analyzing hardware for [%RES%] profile...
echo.
".venv\Scripts\python.exe" -m ghostrig.cli --target-res %RES%
echo.
pause
goto menu

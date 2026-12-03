@echo off
title URL Shortener - Flask
cd /d "%~dp0"

set PY=
where py >nul 2>nul
if %errorlevel%==0 set PY=py
if not defined PY (
    where python >nul 2>nul
    if %errorlevel%==0 set PY=python
)
if not defined PY (
    echo Python is not installed or not in PATH.
    echo Download it from https://www.python.org/downloads/ and tick "Add Python to PATH".
    pause
    exit /b 1
)

echo [1/2] Checking / installing requirements...
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install requirements. Check your internet connection.
    pause
    exit /b 1
)

echo [2/2] Starting server at http://127.0.0.1:5000  (press Ctrl+C to stop)
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
%PY% app.py
pause

@echo off
title Student Academy

cd /d "%~dp0"

start "Backend" cmd /k "python -m uvicorn main:app --host 127.0.0.1 --port 8000"

start "Website" cmd /k "python -m http.server 5500 --bind 127.0.0.1"

timeout /t 5 /nobreak >nul

start "" "http://127.0.0.1:5500/IS.html"

exit
@echo off
REM Inicia o servidor local e abre somente o painel admin
cd /d "%~dp0"
set PYTHONUTF8=1
start "Lerru Paris - Servidor" /min python servidor.py --no-browser
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8000/admin.html"
exit

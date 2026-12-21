@echo off
REM Inicia o servidor local da loja e abre o navegador
cd /d "%~dp0"
set PYTHONUTF8=1
start "Lerru Paris - Servidor" /min python servidor.py
exit

@echo off
REM Atalho elegante para abrir a Loja Lerru Paris
REM Clique 2x para executar

cd /d "%~dp0"
set PYTHONUTF8=1
start "Lerru Paris - Servidor" /min python servidor.py
exit

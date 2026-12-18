@echo off
chcp 65001 >nul
cls

REM Menu visual para escolher como abrir a Loja Lerru Paris

:menu
cls
echo.
echo     ╔════════════════════════════════════════╗
echo     ║  🌹 LOJA LERRU PARIS - MENU 🌹        ║
echo     ╚════════════════════════════════════════╝
echo.
echo   1) Abrir no navegador (rápido)
echo   2) Iniciar servidor Python (desenvolvimento)
echo   3) Ver instruções
echo   4) Sair
echo.
set /p opcao="Escolha uma opção (1-4): "

if "%opcao%"=="1" goto abrir_rapido
if "%opcao%"=="2" goto python_server
if "%opcao%"=="3" goto instrucoes
if "%opcao%"=="4" exit /b 0

goto menu

:abrir_rapido
cls
echo.
echo   ✓ Abrindo loja no navegador...
echo.
start "" "%~dp0index.html"
timeout /t 2 /nobreak
goto menu

:python_server
cls
echo.
echo   ✓ Iniciando servidor Python...
echo   ✓ Acesse: http://localhost:8000
echo.
python "%~dp0servidor.py"
goto menu

:instrucoes
cls
type "%~dp0QUICK-START.txt"
echo.
pause
goto menu

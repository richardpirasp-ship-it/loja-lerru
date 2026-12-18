@echo off
REM Atalho elegante para abrir a Loja Lerru Paris
REM Clique 2x para executar

cls
echo.
echo ════════════════════════════════════════
echo     🌹 Loja Lerru Paris 🌹
echo ════════════════════════════════════════
echo.

setlocal enabledelayedexpansion
set "pastaAtual=%~dp0"
set "caminhoIndex=%pastaAtual%index.html"

if exist "!caminhoIndex!" (
    echo ✓ Abrindo loja no navegador...
    echo.
    start "" "!caminhoIndex!"
    echo ✓ Pronto! A loja foi aberta.
    echo.
    echo Pressione qualquer tecla para fechar esta janela...
    pause >nul
) else (
    echo ✗ Erro: arquivo index.html não encontrado!
    echo Procurado em: !caminhoIndex!
    echo.
    pause
    exit /b 1
)

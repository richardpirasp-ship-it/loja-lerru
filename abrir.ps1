# Script PowerShell para abrir a Loja Lerru Paris
# Clique 2x para executar ou: powershell -ExecutionPolicy Bypass -File abrir.ps1

$pastaAtual = Split-Path -Parent $MyInvocation.MyCommand.Definition
$caminhoIndex = Join-Path $pastaAtual "index.html"

Write-Host "`n"
Write-Host "════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "    🌹 Loja Lerru Paris" -ForegroundColor Magenta
Write-Host "════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

if (Test-Path $caminhoIndex) {
    Write-Host "✓ Abrindo: $caminhoIndex" -ForegroundColor Green
    Start-Process $caminhoIndex
    Write-Host ""
    Write-Host "✓ Loja aberta no navegador!" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "✗ Erro: Arquivo index.html não encontrado!" -ForegroundColor Red
    Write-Host "Procurado em: $caminhoIndex" -ForegroundColor Yellow
}

Write-Host "Pressione qualquer tecla para fechar..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

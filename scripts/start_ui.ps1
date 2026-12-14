$ErrorActionPreference = "Stop"
Set-Location (Join-Path (Split-Path -Parent $PSScriptRoot) "frontend")
if (-not (Test-Path ".\node_modules")) {
    Write-Host "node_modules missing — running npm install..."
    npm install
}
Write-Host "UI → http://localhost:5173" -ForegroundColor Cyan
npm run dev

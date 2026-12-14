# One-shot local setup for SurfacePath (Windows PowerShell)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

Write-Host "== SurfacePath setup ==" -ForegroundColor Cyan

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python not found on PATH. Install Python 3.10+ first."
}

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example — edit SECRET_KEY (and set MOCK_NMAP=true for demos)." -ForegroundColor Yellow
} else {
    Write-Host ".env already exists"
}

if (-not (Test-Path "venv")) {
    Write-Host "Creating venv..."
    python -m venv venv
}

& .\venv\Scripts\python.exe -m pip install --upgrade pip
& .\venv\Scripts\pip.exe install -r requirements.txt

$env:PYTHONPATH = (Get-Location).Path
& .\venv\Scripts\alembic.exe upgrade head

Push-Location frontend
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error "npm not found. Install Node.js 20+ first."
}
npm install
Pop-Location

Write-Host ""
Write-Host "Setup complete." -ForegroundColor Green
Write-Host "Next: open 3 terminals and run:"
Write-Host "  .\scripts\start_api.ps1"
Write-Host "  .\scripts\start_worker.ps1"
Write-Host "  .\scripts\start_ui.ps1"
Write-Host "UI: http://localhost:5173   API docs: http://127.0.0.1:8000/docs"

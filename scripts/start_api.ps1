$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Error "venv missing. Run .\scripts\setup.ps1 first."
}
& .\venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
Write-Host "API → http://127.0.0.1:8000/docs" -ForegroundColor Cyan
python -m uvicorn backend.app.main:app --reload --port 8000

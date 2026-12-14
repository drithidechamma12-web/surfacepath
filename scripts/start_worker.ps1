$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Error "venv missing. Run .\scripts\setup.ps1 first."
}
& .\venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
Write-Host "Starting scan worker..." -ForegroundColor Cyan
python -m backend.scripts.run_worker

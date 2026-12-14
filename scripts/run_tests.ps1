param(
    [ValidateSet("all", "unit", "integration", "e2e", "regression", "backend")]
    [string]$Marker = "all"
)

$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONPATH = (Get-Location).Path

if (-not (Test-Path ".\venv\Scripts\pytest.exe")) {
    Write-Error "venv pytest not found. Create venv and pip install -r requirements.txt first."
}

Write-Host "Running SurfacePath tests (marker=$Marker)..." -ForegroundColor Cyan
if ($Marker -eq "all") {
    & .\venv\Scripts\pytest.exe -q
} else {
    & .\venv\Scripts\pytest.exe -m $Marker -q
}

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
Write-Host "OK" -ForegroundColor Green

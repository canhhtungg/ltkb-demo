$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Chua tim thay .venv. Hay chay '.\setup.ps1' truoc." -ForegroundColor Red
    exit 1
}

& $venvPython manage.py runserver @args

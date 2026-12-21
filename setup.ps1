$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host "=== Thiet lap du an TechSelect (LTKB) tren Windows ===" -ForegroundColor Cyan

$uvCmd = Get-Command uv -ErrorAction SilentlyContinue
$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    if ($uvCmd) {
        Write-Host "[1/5] Tao moi truong ao .venv bang uv..." -ForegroundColor Yellow
        uv venv .venv
    } else {
        Write-Host "[1/5] Tao moi truong ao .venv bang python -m venv..." -ForegroundColor Yellow
        python -m venv .venv
    }
} else {
    Write-Host "[1/5] Da tim thay moi truong ao .venv." -ForegroundColor Green
}

Write-Host "[2/5] Cai dat thu vien tu requirements.txt..." -ForegroundColor Yellow
if ($uvCmd) {
    uv pip install --python $venvPython -r requirements.txt
} else {
    & $venvPython -m pip install --upgrade pip
    & $venvPython -m pip install -r requirements.txt
}

if (-not (Test-Path (Join-Path $PSScriptRoot ".env"))) {
    Write-Host "[3/5] Tao file .env tu .env.example..." -ForegroundColor Yellow
    Copy-Item (Join-Path $PSScriptRoot ".env.example") (Join-Path $PSScriptRoot ".env")
} else {
    Write-Host "[3/5] File .env da ton tai, giu nguyen." -ForegroundColor Green
}

Write-Host "[4/5] Chay migrate cho ca 2 database (default & accounts)..." -ForegroundColor Yellow
& $venvPython manage.py migrate --database=default
& $venvPython manage.py migrate --database=accounts

Write-Host "[5/5] Nap du lieu mau (san pham, binh luan, tai khoan demo)..." -ForegroundColor Yellow
& $venvPython manage.py seed_data
& $venvPython manage.py seed_accounts

Write-Host ""
Write-Host "Hoan tat! Chay '.\run.ps1' de khoi dong server tai http://127.0.0.1:8000/" -ForegroundColor Green
Write-Host "Tai khoan demo: demo / Demo@12345" -ForegroundColor Cyan

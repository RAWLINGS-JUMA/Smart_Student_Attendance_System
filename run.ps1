# Runs migrations and starts the Smart Student Attendance System
Set-Location -Path $PSScriptRoot

# Activate virtual environment (supports venv or .venv)
if (Test-Path ".\venv\Scripts\Activate.ps1") {
    . ".\venv\Scripts\Activate.ps1"
} elseif (Test-Path ".\.venv\Scripts\Activate.ps1") {
    . ".\.venv\Scripts\Activate.ps1"
}

Write-Host "Applying migrations..." -ForegroundColor Cyan
python manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) {
    Write-Host "Migration failed. Check your .env database settings." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Starting Smart Student Attendance System..." -ForegroundColor Green
Write-Host "Open http://127.0.0.1:8000/ in your browser."
Write-Host "Press Ctrl+C to stop the server."
Write-Host ""
python manage.py runserver

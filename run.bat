@echo off
cd /d "%~dp0"

REM Activate virtual environment (supports venv or .venv)
if exist "venv\Scripts\activate.bat" (
    call "venv\Scripts\activate.bat"
) else if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

echo Applying migrations...
python manage.py migrate --noinput
if errorlevel 1 (
    echo.
    echo Migration failed. Check your .env database settings.
    pause
    exit /b 1
)

echo.
echo Starting Smart Student Attendance System...
echo Open http://127.0.0.1:8000/ in your browser.
echo Press Ctrl+C to stop the server.
echo.
python manage.py runserver

@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating virtual environment...
  python -m venv .venv || goto :error
)

echo [2/3] Installing dependencies...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt || goto :error

if not exist ".env" (
  echo [3/3] Creating .env from .env.example...
  copy /y ".env.example" ".env" >nul
  echo.
  echo   Fill CODINO_AI_API_KEY and CODINO_AI_MODEL in .env, then run this file again.
  echo   The server also starts without them, but the assistant stays disabled.
  echo.
)

echo Starting Codino AI on http://127.0.0.1:8000
echo Health: http://127.0.0.1:8000/health    Docs: http://127.0.0.1:8000/docs
".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --port 8000
goto :eof

:error
echo.
echo Setup failed. Make sure Python 3.11 or newer is installed and available as "python".
exit /b 1

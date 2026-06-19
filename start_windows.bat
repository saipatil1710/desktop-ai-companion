@echo off
echo.
echo  ╔══════════════════════════════════════╗
echo  ║     Desktop AI Agent - Starting      ║
echo  ╚══════════════════════════════════════╝
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install from python.org
    pause
    exit /b 1
)

:: Check API key
if "%GROQ_API_KEY%"=="" (
    echo [WARN] GROQ_API_KEY not set in environment.
    set /p GROQ_API_KEY="Enter your Anthropic API key: "
)

:: Install dependencies
echo [1/3] Installing Python dependencies...
cd backend
pip install -r requirements.txt -q

:: Start backend
echo [2/3] Starting backend server on port 8000...
start "Desktop AI Agent Backend" python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

timeout /t 2 /nobreak >nul

:: Open frontend
echo [3/3] Opening UI in browser...
cd ..\frontend
start "" index.html

echo.
echo  Agent is running! Browser should open automatically.
echo  Backend: http://localhost:8000
echo  Press Ctrl+C in the backend window to stop.
echo.

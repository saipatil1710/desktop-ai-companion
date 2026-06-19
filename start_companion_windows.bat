@echo off
title Companion - AI Agent Wake Word Listener
color 0A

echo.
echo  ╔══════════════════════════════════════════════╗
echo  ║         🤖  COMPANION  AI  AGENT  🤖         ║
echo  ║                                              ║
echo  ║   Say "Hey Companion" to wake me up          ║
echo  ╚══════════════════════════════════════════════╝
echo.

:: Set API key if not already set
set GROQ_API_KEY=gsk_abc123yourkeyheregsk_nsOTR4cPK1ZLeSpkrycDWGdyb3FYzzU7X9PY5KRNJ8xzvN68crjT

:: Install dependencies
echo [1/3] Installing dependencies...
pip install SpeechRecognition pyaudio -q
echo       Done.

:: Start backend in a separate window (if not already running)
echo [2/3] Starting backend server...
start "Companion Backend" cmd /k "cd /d %~dp0backend && set GROQ_API_KEY=%GROQ_API_KEY% && python -m uvicorn main:app --port 8000"
timeout /t 3 /nobreak >nul

:: Start wake word listener
echo [3/3] Starting wake word listener...
echo.
python "%~dp0companion.py"

pause

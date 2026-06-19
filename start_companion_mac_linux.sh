#!/bin/bash
set -e

echo ""
echo "  ╔══════════════════════════════════════════════╗"
echo "  ║         🤖  COMPANION  AI  AGENT  🤖         ║"
echo "  ║                                              ║"
echo "  ║   Say \"Hey Companion\" to wake me up          ║"
echo "  ╚══════════════════════════════════════════════╝"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -z "$GROQ_API_KEY" ]; then
    read -p "Enter your Groq API key: " GROQ_API_KEY
    export GROQ_API_KEY
fi

# Install deps
echo "[1/3] Installing dependencies..."
pip3 install SpeechRecognition pyaudio -q

# Start backend
echo "[2/3] Starting backend server..."
cd "$SCRIPT_DIR/backend"
python3 -m uvicorn main:app --port 8000 &
BACKEND_PID=$!
sleep 3

# Start companion
echo "[3/3] Starting wake word listener..."
echo ""
cd "$SCRIPT_DIR"
python3 companion.py

trap "kill $BACKEND_PID 2>/dev/null; echo 'Stopped.'" INT

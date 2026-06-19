#!/bin/bash
set -e

echo ""
echo "  ╔══════════════════════════════════════╗"
echo "  ║     Desktop AI Agent - Starting      ║"
echo "  ╚══════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] Python 3 not found. Install from python.org"
    exit 1
fi

# Check API key
if [ -z "$GROQ_API_KEY" ]; then
    echo "[WARN] GROQ_API_KEY not set."
    read -p "Enter your Anthropic API key: " GROQ_API_KEY
    export GROQ_API_KEY
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Install dependencies
echo "[1/3] Installing Python dependencies..."
cd "$SCRIPT_DIR/backend"
pip3 install -r requirements.txt -q

# Start backend in background
echo "[2/3] Starting backend server on port 8000..."
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
sleep 2

# Open frontend
echo "[3/3] Opening UI..."
if command -v xdg-open &>/dev/null; then
    xdg-open "$SCRIPT_DIR/frontend/index.html"
elif command -v open &>/dev/null; then
    open "$SCRIPT_DIR/frontend/index.html"
else
    echo "Open this file in your browser: $SCRIPT_DIR/frontend/index.html"
fi

echo ""
echo "  Agent is running!"
echo "  Backend: http://localhost:8000"
echo "  Press Ctrl+C to stop."
echo ""

trap "kill $BACKEND_PID 2>/dev/null; echo '  Stopped.'" INT
wait $BACKEND_PID

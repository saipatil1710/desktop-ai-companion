# Desktop AI Agent

> An agentic AI system that understands natural language commands and executes them directly on your computer — opening apps, creating files, typing text, running scripts, and more.

Built with **Python + FastAPI + Anthropic Claude + WebSockets** and a custom terminal-style UI.

---

## What it does

Type a natural language command like:

```
"Open Excel and create a table with Name, Age, Department, Salary columns and add 5 employees"
```

The agent will:
1. Plan the steps using Claude llama-3.3-70b-versatile
2. Call tools in sequence (open app → create file → run script)
3. Show you a live log of every action taken
4. Complete the task autonomously

---

## Features

| Feature | Description |
|---|---|
| Natural language control | Describe tasks in plain English |
| Multi-step agentic loop | Claude plans and executes sequences of actions |
| Live WebSocket UI | See every tool call and result in real time |
| 8 automation tools | open_application, type_text, press_keys, mouse_click, run_command, create_file, screenshot, wait |
| Cross-platform | Windows, macOS, Linux |
| Quick commands | Pre-built prompts for common tasks |
| Session tracking | Tracks turns, tools used, OS |

---

## Tech Stack

```
Frontend        →  Vanilla HTML/CSS/JS (no framework needed)
                   WebSocket client, terminal-style UI

Backend         →  Python 3.10+
                   FastAPI  (HTTP + WebSocket server)
                   Groq SDK  (Claude llama-3.3-70b-versatile with tool use)
                   PyAutoGUI  (mouse, keyboard automation)
                   subprocess  (shell commands)

AI Model        →  Claude llama-3.3-70b-versatile (agentic tool use loop)

Communication   →  WebSocket (bidirectional, real-time)
```

---

## Architecture

```
User types prompt
      │
      ▼
WebSocket (browser → FastAPI)
      │
      ▼
Claude llama-3.3-70b-versatile (tool use)
      │
      ├─ Decides which tools to call
      ├─ Returns tool_use blocks
      │
      ▼
DesktopAgent.execute_tool()
      │
      ├─ open_application  →  subprocess / os.startfile
      ├─ type_text         →  pyautogui.typewrite()
      ├─ press_keys        →  pyautogui.hotkey()
      ├─ mouse_click       →  pyautogui.click()
      ├─ run_command       →  subprocess.run()
      ├─ create_file       →  pathlib.Path.write_text()
      └─ screenshot        →  pyautogui.screenshot()
      │
      ▼
Tool results sent back to Claude
(loop continues until stop_reason == "end_turn")
      │
      ▼
WebSocket → Browser (live log update)
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Anthropic API key (get one at [console.groq.com](https://console.groq.com))

### Install & Run

**Windows:**
```bash
# Set your API key
set GROQ_API_KEY=sk-ant-...

# Double-click start_windows.bat  OR run:
cd backend && pip install -r requirements.txt
python -m uvicorn main:app --port 8000
```

**macOS / Linux:**
```bash
export GROQ_API_KEY=sk-ant-...
chmod +x start_mac_linux.sh
./start_mac_linux.sh
```

Then open `frontend/index.html` in your browser.

---

## Example prompts

```
Create an Excel file at ~/Desktop/budget.xlsx with columns:
Month, Income, Expenses, Savings — add data for Jan-Jun 2025

Open Notepad and write a Python hello world program, then save it

Create a CSV of 10 random employees with Name, Age, Department, 
City, Salary columns at ~/Desktop/employees.csv

List all files on my Desktop and tell me which are the largest

Take a screenshot and describe what's currently on my screen

Open Chrome and go to github.com

Run a Python script that generates a Fibonacci sequence up to 1000
```

---

## Project structure

```
desktop-ai-agent/
├── backend/
│   ├── main.py          # FastAPI server, WebSocket handler, Claude loop
│   ├── agent.py         # Tool execution layer (OS automation)
│   └── requirements.txt
├── frontend/
│   └── index.html       # Terminal-style UI (single file, no build step)
├── start_windows.bat    # One-click start for Windows
├── start_mac_linux.sh   # One-click start for Mac/Linux
└── README.md
```

---

## How the agentic loop works

```python
# Simplified version of the core loop in main.py

while True:
    response = claude.messages.create(
        model="llama-3.3-70b-versatile",
        tools=TOOLS,           # 8 desktop automation tools
        messages=history       # full conversation context
    )

    if response.stop_reason == "end_turn":
        break                  # Claude is done

    if response.stop_reason == "tool_use":
        for tool_call in response.content:
            result = await agent.execute_tool(
                tool_call.name,
                tool_call.input
            )
            # Send result back to Claude
            history.append(tool_result(result))
        # Loop: Claude sees results, decides next action
```

This is the standard **ReAct pattern** (Reason + Act) used in production AI agents.

---

## Portfolio talking points

- **AI Agents & Tool Use** — implemented the full agentic loop with Claude's native tool use API
- **Real-time systems** — WebSocket for live bidirectional communication
- **OS-level automation** — cross-platform application control with pyautogui
- **System design** — clean separation between AI reasoning layer and execution layer
- **Production patterns** — error handling, async execution, conversation history management

---

## Extending the project

Ideas to make it even more impressive:

- Add a **memory system** (SQLite) to remember past tasks
- Add **vision** — pass screenshots back to Claude to verify task completion
- Build a **task scheduler** — run automations on a cron-like schedule
- Add **voice input** using the Web Speech API
- Package as an **Electron app** for a native desktop experience
- Add **task templates** that users can save and replay

---

## Safety note

This agent has real access to your computer. Only run prompts you trust.
The `pyautogui.FAILSAFE = True` setting means moving your mouse to the top-left corner will immediately stop any automation.

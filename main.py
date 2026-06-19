import os
import json
import asyncio
import platform
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
from agent import DesktopAgent

app = FastAPI(title="Desktop AI Agent")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

client = Groq(api_key="Your-API-Key")
agent = DesktopAgent()
MODEL = "openai/gpt-oss-120b"

# ── Output directory ──────────────────────────────────────────────────────────
OUTPUT_DIR = Path.home() / "Desktop" / "AI_Agent_Output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── System prompt (kept SHORT to avoid tool-call formatting errors) ───────────
SYSTEM_PROMPT = f"""You are a Desktop Automation Agent on {platform.system()}. Output dir: {OUTPUT_DIR}

UNDERSTAND CASUAL ENGLISH — map intent to action:
- "open youtube/instagram/google/any website" → open_application with app_name="chrome", file_path="https://youtube.com"
- "open excel/word/powerpoint/notepad/calculator/paint/vscode/spotify/any app" → open_application
- "open internet/browser/chrome/web" → open_application app_name="chrome"
- "make excel/spreadsheet/xlsx" → create_file file_type="python" using openpyxl, save to {OUTPUT_DIR}
- "make word doc/document/docx" → create_file file_type="python" using python-docx
- "make ppt/slides/presentation/pptx" → create_file file_type="python" using python-pptx
- "screenshot/capture screen/take photo of screen" → screenshot tool
- "list files/show files/what's on desktop" → run_command dir or ls

FILE CREATION RULES:
1. For xlsx/docx/pptx/pdf: ALWAYS file_type="python", write full Python script in content field
2. Script must import library AND save file to {OUTPUT_DIR}
3. For csv/txt: file_type="csv" or "text", put data directly in content
4. After creating file, call open_application with the file_path to open it
5. Install libs if needed: pip install openpyxl python-docx python-pptx

OPENING WEBSITES: use open_application with app_name="chrome" and file_path set to the full URL like "https://youtube.com"
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Opens any application or file. Understands: 'excel', 'word', 'powerpoint', 'notepad', 'chrome', 'browser', 'vscode', 'explorer', 'calculator', 'paint'. Can also open a specific file path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "App to open (e.g. 'excel', 'chrome', 'notepad', 'explorer')"},
                    "file_path": {"type": "string", "description": "Optional: full path of a file to open"}
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "type_text",
            "description": "Types text at the current cursor position in any active window",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to type"},
                    "delay": {"type": "number", "description": "Delay between keystrokes (default 0.03)"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "press_keys",
            "description": "Press keyboard keys or shortcuts like ctrl+s, ctrl+c, alt+f4, enter, tab, escape",
            "parameters": {
                "type": "object",
                "properties": {
                    "keys": {"type": "string", "description": "Key combo (e.g. 'ctrl+s', 'enter', 'alt+f4')"},
                    "repeat": {"type": "integer", "description": "How many times to press (default 1)"}
                },
                "required": ["keys"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mouse_click",
            "description": "Click the mouse at specific screen coordinates",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "integer", "description": "X coordinate on screen"},
                    "y": {"type": "integer", "description": "Y coordinate on screen"},
                    "button": {"type": "string", "enum": ["left", "right", "double"], "description": "Which button (default: left)"}
                },
                "required": ["x", "y"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run any Windows/Mac/Linux shell command. Use to install packages, run scripts, check system info, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The shell command to run"},
                    "wait": {"type": "boolean", "description": "Wait for it to finish before continuing (default true)"}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": (
                "Create any file type. For complex formats (xlsx, docx, pptx, pdf), set file_type='python' "
                "and write a complete Python script that generates the file, then the script runs automatically. "
                f"Always save output files inside: {OUTPUT_DIR}"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Where to save the file"},
                    "content": {"type": "string", "description": "File content or Python script code"},
                    "file_type": {
                        "type": "string",
                        "enum": ["text", "csv", "python", "json", "html", "markdown"],
                        "description": "text/csv/json/html/markdown = write directly. python = write & execute the script."
                    }
                },
                "required": ["file_path", "content", "file_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "screenshot",
            "description": "Take a screenshot of the screen. Saves it automatically to the output folder.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Optional custom filename (without extension)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "wait",
            "description": "Wait for a number of seconds (useful after opening apps to let them load)",
            "parameters": {
                "type": "object",
                "properties": {
                    "seconds": {"type": "number", "description": "Seconds to wait"}
                },
                "required": ["seconds"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_output_folder",
            "description": "Opens the AI Agent Output folder in File Explorer so the user can see all created files",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    conversation_history = []

    # Tell frontend the output directory
    await websocket.send_json({
        "type": "output_dir",
        "path": str(OUTPUT_DIR)
    })

    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            user_message = payload.get("message", "")
            conversation_history.append({"role": "user", "content": user_message})
            await websocket.send_json({"type": "status", "message": "Thinking..."})
            await run_agent_loop(websocket, conversation_history)

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})


async def run_agent_loop(websocket: WebSocket, conversation_history: list):
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=4096,
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history,
            tools=TOOLS,
            tool_choice="auto"
        )

        msg = response.choices[0].message
        stop_reason = response.choices[0].finish_reason

        if msg.content:
            await websocket.send_json({"type": "assistant_text", "message": msg.content})

        assistant_entry = {"role": "assistant", "content": msg.content or ""}
        if msg.tool_calls:
            assistant_entry["tool_calls"] = [
                {"id": tc.id, "type": "function",
                 "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                for tc in msg.tool_calls
            ]

        conversation_history.append(assistant_entry)

        if not msg.tool_calls or stop_reason == "stop":
            break

        for tc in msg.tool_calls:
            tool_name = tc.function.name
            try:
                tool_input = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                tool_input = {}

            await websocket.send_json({"type": "tool_call", "tool": tool_name, "input": tool_input})
            await websocket.send_json({"type": "executing", "tool": tool_name, "message": f"Running: {tool_name}..."})

            result = await agent.execute_tool(tool_name, tool_input)

            await websocket.send_json({
                "type": "tool_result",
                "tool": tool_name,
                "result": result.get("output", ""),
                "success": result.get("success", True),
                "file_path": result.get("file_path", "")
            })

            conversation_history.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result)
            })

    await websocket.send_json({"type": "done"})


@app.get("/health")
async def health():
    return {"status": "ok", "model": MODEL, "output_dir": str(OUTPUT_DIR)}

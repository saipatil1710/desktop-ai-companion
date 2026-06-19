# 🤖 Desktop AI Agent (Companion)

> A voice-and-text controlled AI assistant that understands plain English and performs real tasks on your computer — opening apps, creating Excel/Word/PowerPoint files, taking screenshots, running commands, and more.

Say **"Hey Companion"**, speak your command, and watch it happen.

---

## ✨ Features

- 🗣️ **Voice control** — click the mic or say the wake word, just talk normally
- 🔊 **"Hey Companion" wake word** — runs in the background, opens itself when called
- 🧠 **Understands casual English** — no need for exact commands or specific syntax
- 📊 **Creates real files** — Excel, Word, PowerPoint, CSV, PDF — opens them automatically
- 🌐 **Opens any app or website** — "open YouTube", "open Excel", "open calculator"
- 📸 **Screenshots** — saved automatically to a fixed, easy-to-find folder
- 💻 **Live execution log** — see every step the AI takes, in real time
- 🆓 **100% free** — built on Groq's free tier, no paid API required

---

## 🏗️ How It Works

```
You speak/type a command
        │
        ▼
Browser UI (frontend/index.html)
        │  WebSocket
        ▼
FastAPI backend (backend/main.py)
        │  calls Groq API
        ▼
LLM decides which tool(s) to call
        │
        ▼
Execution layer (backend/agent.py)
        │  runs on your OS
        ▼
File created / app opened / screenshot taken
        │
        ▼
Result streamed back to browser in real time
```

| Layer | File | Job |
|---|---|---|
| **Wake word listener** | `companion.py` | Listens for "Hey Companion", opens the UI |
| **Frontend UI** | `frontend/index.html` | Chat-style control panel + voice input |
| **Backend brain** | `backend/main.py` | Talks to Groq, runs the AI reasoning loop |
| **Execution layer** | `backend/agent.py` | Actually performs actions on your computer |

---

## 📋 Prerequisites

- **Python 3.10+** → [python.org/downloads](https://python.org/downloads) (check "Add to PATH" during install)
- **Google Chrome** (required for voice — Web Speech API only works in Chrome)
- **Free Groq API key** → [console.groq.com/keys](https://console.groq.com/keys)
- **Microphone** (for voice features)

---

## 🚀 Quick Start (Windows)

### 1. Get your free Groq API key
Go to [console.groq.com/keys](https://console.groq.com/keys) → sign up → **Create API Key** → copy it (starts with `gsk_...`)

### 2. Set your API key permanently
Open `backend/main.py`, find this line:
```python
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
```
Replace with your actual key so it never asks again:
```python
client = Groq(api_key=os.environ.get("GROQ_API_KEY", "gsk_your_actual_key_here"))
```

### 3. Run it

**Option A — Manual control (text + voice, no wake word):**
```
double-click start_windows.bat
```

**Option B — Full hands-free mode (wake word "Hey Companion"):**
```
double-click start_companion_windows.bat
```
This starts the backend + a background listener for "Hey Companion".

### 4. Talk to it
- Manual mode: open `frontend/index.html`, type or click 🎤 and speak
- Companion mode: say **"Hey Companion"** anywhere → it opens and starts listening

---

## 🔁 Auto-Start on Boot (Companion Mode)

To make Companion start automatically every time you turn on your PC:

1. Press `Win + R`, type `shell:startup`, press Enter
2. Right-click inside the folder → **New → Shortcut**
3. Point it to `start_companion_windows.bat`
4. Name it `Companion AI` → Finish

Now it launches silently on every boot and listens for the wake word in the background.

---

## 🗣️ Example Commands

| You say / type | What happens |
|---|---|
| "Open YouTube" | Opens Chrome → youtube.com |
| "Make an Excel file with 5 employees" | Creates `.xlsx` with sample data, opens it |
| "Write a Word document about AI" | Creates `.docx`, opens it |
| "Make a PowerPoint about climate change" | Creates `.pptx` with slides |
| "Take a screenshot" | Saves PNG to output folder |
| "Open the output folder" | Opens File Explorer to where files are saved |
| "List my desktop files" | Runs `dir`/`ls`, shows results |
| "Open Excel" / "Open Word" / "Open Notepad" | Launches the app directly |

You don't need exact wording — casual phrasing like *"hey can you open my browser and go to youtube"* works fine.

---

## 📂 Where Are My Files?

Every file the agent creates is saved to:
```
C:\Users\<YourName>\Desktop\AI_Agent_Output\
```
Screenshots go in a subfolder:
```
C:\Users\<YourName>\Desktop\AI_Agent_Output\screenshots\
```

Click **"Open Files ↗"** in the top bar of the UI anytime to jump straight there.

---

## 📁 Project Structure

```
desktop-ai-agent/
├── backend/
│   ├── main.py                      # FastAPI server + AI reasoning loop
│   ├── agent.py                     # OS automation (the "hands")
│   └── requirements.txt
├── frontend/
│   └── index.html                   # UI with chat log + voice mic button
├── companion.py                     # "Hey Companion" wake word listener
├── start_windows.bat                # Manual mode launcher
├── start_companion_windows.bat      # Wake-word mode launcher
├── start_mac_linux.sh
├── start_companion_mac_linux.sh
└── README.md
```

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| **"Connection error" in UI** | Backend isn't running. Check the "Companion Backend" CMD window for the actual error and read it. |
| **`model_decommissioned` error** | Groq retired that model. Update `MODEL = "..."` in `main.py` to a current model — check [console.groq.com/docs/models](https://console.groq.com/docs/models) |
| **`tool_use_failed` / 400 errors** | The model is struggling with tool calls. Try a model from Groq's docs marked for tool use, and keep the system prompt short. |
| **Asks for API key every time** | Hardcode it directly in `main.py` (see Step 2 above) instead of relying on the environment variable. |
| **Voice doesn't work** | Voice only works in **Google Chrome**. Also check the browser allowed microphone access (click the 🔒 icon in the address bar). |
| **`pip install pyaudio` fails on Windows** | Run: `pip install pipwin` then `pipwin install pyaudio` |
| **`ModuleNotFoundError`** | Run `pip install -r requirements.txt` from inside the `backend` folder |
| **Excel/Word file has code inside it instead of data** | Already patched in `agent.py` — binary formats are forced through `file_type="python"` automatically. Make sure you're using the latest `agent.py`. |
| **Wake word not detected** | Speak clearly and close to the mic. Background noise can interfere — `companion.py` calibrates for 2 seconds on startup, stay quiet during that. |

---

## 🔐 Security Note

- Your Groq API key is hardcoded in `main.py` for convenience — **do not share this file publicly** (e.g. GitHub) without removing the key first, or someone else could use your free quota.
- This agent has real control over your computer. Only run commands you trust.

---

## 🧩 Tech Stack

`Python` · `FastAPI` · `WebSocket` · `Groq API (LLaMA / GPT-OSS)` · `PyAutoGUI` · `SpeechRecognition` · `Web Speech API` · `openpyxl` · `python-docx` · `python-pptx`

---

## 📈 Possible Future Upgrades

- Picture recognition — let the model "see" the screen via screenshots
- Persistent memory across sessions (remember past tasks)
- Custom wake word training (offline, no internet needed)
- Package as a proper installable `.exe` with system tray icon

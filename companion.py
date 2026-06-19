"""
╔══════════════════════════════════════════════════════╗
║           COMPANION - Wake Word Listener             ║
║   Say "Hey Companion" to activate the AI Agent       ║
╚══════════════════════════════════════════════════════╝

How it works:
1. Runs silently in the background
2. Listens for the wake word "Hey Companion"
3. When heard → plays a chime, opens browser with AI Agent UI
4. Browser auto-starts voice recording so you can speak your command
5. Goes back to listening after each command

Requirements (auto-installed on first run):
  pip install speechrecognition pyaudio pvporcupine playsound
"""

import os
import sys
import time
import threading
import subprocess
import webbrowser
import platform
import struct
import wave
import tempfile

# ── Console colors ────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

AGENT_URL = "http://localhost:5500/frontend/index.html"   # served via live-server or file://
AGENT_FILE = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
BACKEND_URL = "http://localhost:8000/health"

OS = platform.system()   # 'Windows', 'Darwin', 'Linux'

# ── Wake word variants to listen for ─────────────────────────────────────────
WAKE_WORDS = [
    "hey companion",
    "hey, companion",
    "hi companion",
    "ok companion",
    "okay companion",
    "hello companion",
    "companion",        # fallback — just saying "companion" alone
]

def banner():
    print(f"""
{CYAN}{BOLD}
  ╔══════════════════════════════════════════════╗
  ║         🤖  COMPANION  AI  AGENT  🤖         ║
  ║                                              ║
  ║   Say  {GREEN}"Hey Companion"{CYAN}  to wake me up        ║
  ║   I'll open and start listening for you      ║
  ╚══════════════════════════════════════════════╝
{RESET}""")

def log(msg, color=RESET):
    ts = time.strftime("%H:%M:%S")
    print(f"{color}[{ts}] {msg}{RESET}")

def install_deps():
    """Auto-install required packages."""
    packages = ["SpeechRecognition", "pyaudio"]
    for pkg in packages:
        try:
            if pkg == "SpeechRecognition":
                import speech_recognition
            elif pkg == "pyaudio":
                import pyaudio
        except ImportError:
            log(f"Installing {pkg}...", YELLOW)
            subprocess.run([sys.executable, "-m", "pip", "install", pkg, "-q"], check=True)

def play_chime(kind="activate"):
    """Play a short audio chime using only built-in tools (no extra library)."""
    try:
        if OS == "Windows":
            import winsound
            if kind == "activate":
                winsound.Beep(880, 120)
                time.sleep(0.05)
                winsound.Beep(1100, 180)
            else:  # deactivate
                winsound.Beep(600, 200)
        elif OS == "Darwin":
            os.system("afplay /System/Library/Sounds/Glass.aiff &")
        else:
            os.system("paplay /usr/share/sounds/freedesktop/stereo/bell.oga 2>/dev/null || "
                      "aplay /usr/share/sounds/alsa/Front_Left.wav 2>/dev/null || true")
    except Exception:
        pass  # chime is optional

def open_agent():
    """Open the agent UI in the default browser."""
    try:
        # Try to open as file:// URL directly
        file_url = f"file:///{AGENT_FILE.replace(os.sep, '/')}"
        # Add ?voice=1 so the frontend knows to auto-start mic
        file_url += "?voice=1"
        webbrowser.open(file_url)
        log("Opened Companion UI in browser", GREEN)
    except Exception as e:
        log(f"Could not open browser: {e}", RED)

def check_backend():
    """Check if the FastAPI backend is running."""
    try:
        import urllib.request
        urllib.request.urlopen(BACKEND_URL, timeout=2)
        return True
    except Exception:
        return False

def start_backend_if_needed():
    """Start the uvicorn backend if it's not running."""
    if check_backend():
        return True

    log("Backend not running. Starting it now...", YELLOW)
    backend_dir = os.path.join(os.path.dirname(__file__), "backend")

    if OS == "Windows":
        subprocess.Popen(
            f'start "Companion Backend" cmd /k "cd /d {backend_dir} && python -m uvicorn main:app --port 8000"',
            shell=True
        )
    elif OS == "Darwin":
        subprocess.Popen(
            f'cd "{backend_dir}" && python3 -m uvicorn main:app --port 8000',
            shell=True
        )
    else:
        subprocess.Popen(
            f'cd "{backend_dir}" && python3 -m uvicorn main:app --port 8000',
            shell=True
        )

    # Wait up to 8 seconds for backend to start
    for i in range(8):
        time.sleep(1)
        if check_backend():
            log("Backend started successfully!", GREEN)
            return True
        log(f"Waiting for backend... ({i+1}/8)", YELLOW)

    log("Backend may not have started. Open manually: cd backend && python -m uvicorn main:app --port 8000", RED)
    return False


class CompanionListener:
    def __init__(self):
        import speech_recognition as sr
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.active = False
        self.running = True

        # Adjust mic for ambient noise once at startup
        log("Calibrating microphone for background noise...", YELLOW)
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        log("Microphone ready!", GREEN)

    def contains_wake_word(self, text: str) -> bool:
        """Check if the recognized text contains any wake word variant."""
        text = text.lower().strip()
        for ww in WAKE_WORDS:
            if ww in text:
                return True
        return False

    def listen_for_wake_word(self):
        """Continuously listen for the wake word."""
        import speech_recognition as sr

        log(f'Listening for wake word  →  Say {BOLD}"Hey Companion"{RESET}', CYAN)

        while self.running:
            try:
                with self.mic as source:
                    # Short timeout — just listening for the wake word
                    audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=4)

                try:
                    text = self.recognizer.recognize_google(audio, language="en-IN").lower()
                    log(f'Heard: "{text}"', YELLOW)

                    if self.contains_wake_word(text):
                        self.on_wake_word_detected()

                except sr.UnknownValueError:
                    pass  # silence or unrecognised — keep listening
                except sr.RequestError as e:
                    log(f"Speech API error: {e}", RED)
                    time.sleep(2)

            except sr.WaitTimeoutError:
                pass  # no speech detected in 3s — normal, keep looping
            except Exception as e:
                log(f"Listener error: {e}", RED)
                time.sleep(1)

    def on_wake_word_detected(self):
        """Called when wake word is heard."""
        log(f"\n{BOLD}🎤  Wake word detected!  Opening Companion...{RESET}", GREEN)

        play_chime("activate")

        # Make sure backend is up
        start_backend_if_needed()

        # Open the browser UI (with ?voice=1 to auto-trigger mic)
        open_agent()

        log('Companion is open. Speak your command in the browser.', GREEN)
        log(f'─' * 50, CYAN)
        log(f'Listening for next wake word  →  Say {BOLD}"Hey Companion"{RESET}', CYAN)

    def run(self):
        """Main entry point."""
        banner()
        install_deps()

        # Check/start backend
        if not check_backend():
            log("Backend server not detected. Starting...", YELLOW)
            start_backend_if_needed()
        else:
            log("Backend is running ✓", GREEN)

        # Start listening loop
        try:
            self.listen_for_wake_word()
        except KeyboardInterrupt:
            log("\nCompanion stopped. Goodbye!", YELLOW)
            self.running = False


if __name__ == "__main__":
    # Make sure GROQ_API_KEY is set
    if not os.environ.get("GROQ_API_KEY"):
        print(f"\n{YELLOW}⚠  GROQ_API_KEY not set in environment.{RESET}")
        key = input("  Enter your Groq API key: ").strip()
        if key:
            os.environ["GROQ_API_KEY"] = key
        else:
            print(f"{RED}No API key provided. Exiting.{RESET}")
            sys.exit(1)

    listener = CompanionListener()
    listener.run()

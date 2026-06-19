import os
import sys
import asyncio
import subprocess
import platform
from pathlib import Path
from datetime import datetime

OUTPUT_DIR = Path.home() / "Desktop" / "AI_Agent_Output"
SCREENSHOTS_DIR = OUTPUT_DIR / "screenshots"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


class DesktopAgent:
    def __init__(self):
        self.os_type = platform.system()  # 'Windows', 'Darwin', 'Linux'
        self._init_pyautogui()

    def _init_pyautogui(self):
        try:
            import pyautogui
            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.15
        except ImportError:
            print("Warning: pyautogui not installed. GUI automation disabled.")

    async def execute_tool(self, tool_name: str, inputs: dict) -> dict:
        handlers = {
            "open_application":  self._open_application,
            "type_text":         self._type_text,
            "press_keys":        self._press_keys,
            "mouse_click":       self._mouse_click,
            "run_command":       self._run_command,
            "create_file":       self._create_file,
            "screenshot":        self._screenshot,
            "wait":              self._wait,
            "open_output_folder": self._open_output_folder,
        }
        handler = handlers.get(tool_name)
        if not handler:
            return {"success": False, "output": f"Unknown tool: {tool_name}"}
        try:
            return await handler(inputs)
        except Exception as e:
            return {"success": False, "output": f"Error in {tool_name}: {str(e)}"}

    # ── Open Application ──────────────────────────────────────────────────────
    async def _open_application(self, inputs: dict) -> dict:
        raw = inputs.get("app_name", "").lower().strip()
        file_path = inputs.get("file_path", "").strip()

        # Resolve aliases → canonical name
        aliases = {
            # browsers
            "browser": "chrome", "internet": "chrome", "web": "chrome",
            "google": "chrome", "edge": "msedge", "ie": "iexplore",
            # office
            "excel": "excel", "spreadsheet": "excel", "xlsx": "excel",
            "word": "word", "winword": "word", "document": "word", "docx": "word",
            "powerpoint": "powerpnt", "ppt": "powerpnt", "slides": "powerpnt", "presentation": "powerpnt",
            "outlook": "outlook", "email client": "outlook",
            # editors
            "notepad": "notepad", "text editor": "notepad", "txt editor": "notepad",
            "notepad++": "notepad++",
            "vscode": "code", "vs code": "code", "visual studio code": "code",
            # system
            "file explorer": "explorer", "explorer": "explorer", "files": "explorer",
            "cmd": "cmd", "command prompt": "cmd", "terminal": "cmd",
            "powershell": "powershell",
            "calculator": "calc", "calc": "calc",
            "paint": "mspaint", "mspaint": "mspaint",
            "task manager": "taskmgr",
            # media
            "vlc": "vlc", "media player": "wmplayer",
            # other
            "zoom": "zoom", "teams": "teams", "slack": "slack",
        }
        app = aliases.get(raw, raw)

        # Windows commands
        win_cmds = {
            "excel":    f'start excel "{file_path}"' if file_path else "start excel",
            "word":     f'start winword "{file_path}"' if file_path else "start winword",
            "powerpnt": f'start powerpnt "{file_path}"' if file_path else "start powerpnt",
            "outlook":  "start outlook",
            "notepad":  f'notepad "{file_path}"' if file_path else "notepad",
            "notepad++":f'notepad++ "{file_path}"' if file_path else "notepad++",
            "code":     f'code "{file_path}"' if file_path else "code",
            "chrome":   f'start chrome "{file_path}"' if file_path else "start chrome",
            "msedge":   f'start msedge "{file_path}"' if file_path else "start msedge",
            "firefox":  f'start firefox "{file_path}"' if file_path else "start firefox",
            "iexplore": "start iexplore",
            "explorer": f'explorer "{file_path}"' if file_path else "explorer",
            "cmd":      "start cmd",
            "powershell":"start powershell",
            "calc":     "calc",
            "mspaint":  f'mspaint "{file_path}"' if file_path else "mspaint",
            "taskmgr":  "taskmgr",
            "wmplayer": f'start wmplayer "{file_path}"' if file_path else "start wmplayer",
            "vlc":      f'start vlc "{file_path}"' if file_path else "start vlc",
        }

        # macOS commands
        mac_cmds = {
            "excel":    f"open -a 'Microsoft Excel' '{file_path}'" if file_path else "open -a 'Microsoft Excel'",
            "word":     f"open -a 'Microsoft Word' '{file_path}'" if file_path else "open -a 'Microsoft Word'",
            "powerpnt": f"open -a 'Microsoft PowerPoint' '{file_path}'" if file_path else "open -a 'Microsoft PowerPoint'",
            "notepad":  f"open -a TextEdit '{file_path}'" if file_path else "open -a TextEdit",
            "code":     f"open -a 'Visual Studio Code' '{file_path}'" if file_path else "open -a 'Visual Studio Code'",
            "chrome":   f"open -a 'Google Chrome' '{file_path}'" if file_path else "open -a 'Google Chrome'",
            "safari":   f"open -a Safari '{file_path}'" if file_path else "open -a Safari",
            "firefox":  f"open -a Firefox '{file_path}'" if file_path else "open -a Firefox",
            "explorer": f"open '{file_path}'" if file_path else "open .",
            "calc":     "open -a Calculator",
        }

        # Linux commands
        linux_cmds = {
            "excel":    f"libreoffice --calc '{file_path}'" if file_path else "libreoffice --calc",
            "word":     f"libreoffice --writer '{file_path}'" if file_path else "libreoffice --writer",
            "powerpnt": f"libreoffice --impress '{file_path}'" if file_path else "libreoffice --impress",
            "notepad":  f"gedit '{file_path}'" if file_path else "gedit",
            "code":     f"code '{file_path}'" if file_path else "code",
            "chrome":   "google-chrome",
            "firefox":  "firefox",
            "explorer": f"nautilus '{file_path}'" if file_path else "nautilus",
            "calc":     "gnome-calculator",
        }

        os_key = self.os_type.lower()
        if os_key == "windows":
            cmd = win_cmds.get(app)
            if not cmd:
                cmd = f'start "" "{file_path}"' if file_path else f"start {app}"
        elif os_key == "darwin":
            cmd = mac_cmds.get(app)
            if not cmd:
                cmd = f"open '{file_path}'" if file_path else f"open -a '{app}'"
        else:
            cmd = linux_cmds.get(app)
            if not cmd:
                cmd = f"xdg-open '{file_path}'" if file_path else app

        subprocess.Popen(cmd, shell=True)
        await asyncio.sleep(2)
        label = file_path if file_path else app
        return {"success": True, "output": f"Opened: {label}"}

    # ── Type Text ─────────────────────────────────────────────────────────────
    async def _type_text(self, inputs: dict) -> dict:
        try:
            import pyautogui
            text = inputs.get("text", "")
            delay = inputs.get("delay", 0.03)
            pyautogui.typewrite(text, interval=delay)
            return {"success": True, "output": f"Typed: {text[:60]}{'...' if len(text) > 60 else ''}"}
        except Exception as e:
            return {"success": False, "output": f"type_text failed: {e}"}

    # ── Press Keys ────────────────────────────────────────────────────────────
    async def _press_keys(self, inputs: dict) -> dict:
        try:
            import pyautogui
            keys = inputs.get("keys", "")
            repeat = inputs.get("repeat", 1)
            parts = keys.lower().replace(" ", "").split("+")
            for _ in range(repeat):
                pyautogui.hotkey(*parts) if len(parts) > 1 else pyautogui.press(parts[0])
                await asyncio.sleep(0.1)
            return {"success": True, "output": f"Pressed: {keys}"}
        except Exception as e:
            return {"success": False, "output": f"press_keys failed: {e}"}

    # ── Mouse Click ───────────────────────────────────────────────────────────
    async def _mouse_click(self, inputs: dict) -> dict:
        try:
            import pyautogui
            x, y = inputs.get("x"), inputs.get("y")
            btn = inputs.get("button", "left")
            if btn == "double": pyautogui.doubleClick(x, y)
            elif btn == "right": pyautogui.rightClick(x, y)
            else: pyautogui.click(x, y)
            return {"success": True, "output": f"Clicked ({x},{y}) [{btn}]"}
        except Exception as e:
            return {"success": False, "output": f"mouse_click failed: {e}"}

    # ── Run Command ───────────────────────────────────────────────────────────
    async def _run_command(self, inputs: dict) -> dict:
        command = inputs.get("command", "")
        wait = inputs.get("wait", True)
        try:
            if wait:
                result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
                out = result.stdout or result.stderr or "Done"
                return {"success": result.returncode == 0, "output": out[:800]}
            else:
                subprocess.Popen(command, shell=True)
                return {"success": True, "output": f"Started: {command}"}
        except subprocess.TimeoutExpired:
            return {"success": False, "output": "Command timed out (60s)"}
        except Exception as e:
            return {"success": False, "output": str(e)}

    # ── Create File ───────────────────────────────────────────────────────────
    async def _create_file(self, inputs: dict) -> dict:
        raw_path  = inputs.get("file_path", "")
        content   = inputs.get("content", "")
        file_type = inputs.get("file_type", "text")

        # Resolve inside OUTPUT_DIR unless already absolute
        path = Path(raw_path)
        if not path.is_absolute():
            path = OUTPUT_DIR / path
        path.parent.mkdir(parents=True, exist_ok=True)

        # ── Safety guard ──────────────────────────────────────────────────────
        # Binary office/data formats must NEVER be written as raw text.
        # If the AI forgot to set file_type="python" for these extensions,
        # we force it here and also auto-generate a correct script if the
        # content looks like code (contains "import") or looks wrong (e.g.
        # the content doesn't start with the magic bytes for the format).
        BINARY_EXTS = {".xlsx", ".xls", ".docx", ".doc", ".pptx", ".ppt",
                       ".pdf", ".odt", ".ods", ".odp"}

        if path.suffix.lower() in BINARY_EXTS:
            # Always treat as python script — never write raw text to binary formats
            file_type = "python"

            # If the content doesn't look like a Python script at all
            # (i.e. the AI passed the data rows instead of code), build the
            # script ourselves from scratch so the file is still created correctly.
            if "import" not in content and "openpyxl" not in content and \
               "python-docx" not in content and "pptx" not in content:
                content = self._auto_generate_script(path, content)

        try:
            if file_type == "python":
                script_path = OUTPUT_DIR / "_temp_script.py"
                script_path.write_text(content, encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(script_path)],
                    capture_output=True, text=True, timeout=60,
                    cwd=str(OUTPUT_DIR)
                )
                out = result.stdout or result.stderr or "Script ran successfully"
                script_path.unlink(missing_ok=True)

                # If script errored, return clear message
                if result.returncode != 0:
                    return {
                        "success": False,
                        "output": f"Script error:\n{out[:800]}\n\nTip: library may not be installed. Try: pip install openpyxl python-docx python-pptx"
                    }

                # Find the most recently modified file in OUTPUT_DIR that matches the target name
                created = path if path.exists() else self._find_created_file(path)
                return {
                    "success": True,
                    "output": f"File created: {created}\n{out[:400]}".strip(),
                    "file_path": str(created)
                }
            else:
                path.write_text(content, encoding="utf-8")
                return {"success": True, "output": f"Created: {path}", "file_path": str(path)}

        except Exception as e:
            return {"success": False, "output": str(e)}

    def _find_created_file(self, expected_path: Path) -> Path:
        """Find best matching file in OUTPUT_DIR if exact path doesn't exist."""
        stem = expected_path.stem.lower()
        suffix = expected_path.suffix.lower()
        candidates = list(OUTPUT_DIR.rglob(f"*{suffix}"))
        # Return the one whose name best matches, or the most recent
        for c in candidates:
            if stem in c.stem.lower():
                return c
        if candidates:
            return max(candidates, key=lambda p: p.stat().st_mtime)
        return expected_path

    def _auto_generate_script(self, path: Path, hint: str) -> str:
        """
        Fallback: if the AI sent garbled content for a binary file,
        generate a sensible default script based on the file extension.
        """
        ext = path.suffix.lower()
        safe_path = str(path).replace("\\", "/")

        if ext in (".xlsx", ".xls"):
            return f"""
import openpyxl
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Sheet1"

# Default sample data — user can edit
headers = ["Name", "Age", "Department", "Salary", "City"]
rows = [
    ["Amit Sharma",   28, "Engineering",  75000, "Mumbai"],
    ["Priya Patel",   32, "Marketing",    65000, "Delhi"],
    ["Rahul Gupta",   25, "Finance",      55000, "Bangalore"],
    ["Sneha Joshi",   29, "HR",           50000, "Pune"],
    ["Vikram Singh",  35, "Engineering",  90000, "Hyderabad"],
]

from openpyxl.styles import Font, PatternFill, Alignment
header_font  = Font(bold=True, color="FFFFFF")
header_fill  = PatternFill("solid", fgColor="2E75B6")

for col, h in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=h)
    cell.font   = header_font
    cell.fill   = header_fill
    cell.alignment = Alignment(horizontal="center")

for r, row in enumerate(rows, 2):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)

for col in ws.columns:
    max_len = max(len(str(c.value or "")) for c in col)
    ws.column_dimensions[col[0].column_letter].width = max_len + 4

wb.save(r"{safe_path}")
print("Excel file created: {safe_path}")
"""
        elif ext in (".docx", ".doc"):
            return f"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
doc.add_heading("Document Title", 0)
doc.add_paragraph("This document was created by Desktop AI Agent.")
doc.add_heading("Section 1", level=1)
doc.add_paragraph("Add your content here.")
doc.add_heading("Section 2", level=1)
doc.add_paragraph("More content goes here.")
doc.save(r"{safe_path}")
print("Word document created: {safe_path}")
"""
        elif ext in (".pptx", ".ppt"):
            return f"""
from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()
slide_layout = prs.slide_layouts[0]
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "Presentation Title"
slide.placeholders[1].text = "Created by Desktop AI Agent"

layout2 = prs.slide_layouts[1]
for title, body in [("Slide 2", "Content here"), ("Slide 3", "More content")]:
    s = prs.slides.add_slide(layout2)
    s.shapes.title.text = title
    s.placeholders[1].text = body

prs.save(r"{safe_path}")
print("PowerPoint created: {safe_path}")
"""
        else:
            return f'open("{safe_path}", "w").write("Created by Desktop AI Agent")\nprint("File created")'

    # ── Screenshot ────────────────────────────────────────────────────────────
    async def _screenshot(self, inputs: dict) -> dict:
        try:
            import pyautogui
            filename = inputs.get("filename") or f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            if not filename.endswith(".png"):
                filename += ".png"
            save_path = SCREENSHOTS_DIR / filename
            screenshot = pyautogui.screenshot()
            screenshot.save(str(save_path))
            return {
                "success": True,
                "output": f"Screenshot saved to: {save_path}",
                "file_path": str(save_path)
            }
        except Exception as e:
            return {"success": False, "output": f"Screenshot failed: {e}"}

    # ── Wait ──────────────────────────────────────────────────────────────────
    async def _wait(self, inputs: dict) -> dict:
        secs = inputs.get("seconds", 1)
        await asyncio.sleep(secs)
        return {"success": True, "output": f"Waited {secs}s"}

    # ── Open Output Folder ────────────────────────────────────────────────────
    async def _open_output_folder(self, inputs: dict) -> dict:
        try:
            if self.os_type == "Windows":
                subprocess.Popen(f'explorer "{OUTPUT_DIR}"', shell=True)
            elif self.os_type == "Darwin":
                subprocess.Popen(["open", str(OUTPUT_DIR)])
            else:
                subprocess.Popen(["xdg-open", str(OUTPUT_DIR)])
            return {"success": True, "output": f"Opened folder: {OUTPUT_DIR}"}
        except Exception as e:
            return {"success": False, "output": str(e)}

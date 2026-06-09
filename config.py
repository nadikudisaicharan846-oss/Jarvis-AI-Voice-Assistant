"""
config.py - Central configuration for JARVIS AI Assistant
"""
import os
from dotenv import load_dotenv


class Config:
    BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
    load_dotenv(os.path.join(BASE_DIR, ".env"))

    # ─── API Keys ──────────────────────────────────────────────
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # ─── User / Assistant Identity ─────────────────────────────
    USER_NAME: str     = os.getenv("USER_NAME", "Sir")
    ASSISTANT_NAME: str = "Jarvis"

    # ─── Voice / Speech Settings ───────────────────────────────
    VOICE_RATE: int     = int(os.getenv("VOICE_RATE", "175"))
    VOICE_VOLUME: float = float(os.getenv("VOICE_VOLUME", "1.0"))
    VOICE_INDEX: int    = int(os.getenv("VOICE_INDEX", "0"))   # 0=default, 1=alt voice

    # ─── Wake Word ─────────────────────────────────────────────
    WAKE_WORD: str = "hey jarvis"

    # ─── Paths ─────────────────────────────────────────────────
    SCREENSHOTS_DIR: str = os.path.join(BASE_DIR, "screenshots")
    MEMORY_DB: str       = os.path.join(BASE_DIR, "memory", "jarvis_memory.db")
    ASSETS_DIR: str      = os.path.join(BASE_DIR, "assets")

    # ─── AI Settings ───────────────────────────────────────────
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    MAX_HISTORY: int  = 20          # max conversation turns kept in memory

    # ─── Speech Recognition ────────────────────────────────────
    ENERGY_THRESHOLD: int = 300
    PAUSE_THRESHOLD: float = 0.8
    LISTEN_TIMEOUT: int   = 5       # seconds to wait for speech start
    PHRASE_TIMEOUT: int   = 10      # max phrase length in seconds

    # ─── UI ────────────────────────────────────────────────────
    WINDOW_WIDTH: int  = 1100
    WINDOW_HEIGHT: int = 700
    WINDOW_TITLE: str  = "J.A.R.V.I.S — Just A Rather Very Intelligent System"

    # ─── System Apps (Windows paths) ───────────────────────────
    APP_PATHS = {
        "chrome":   r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "vscode":   r"C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "spotify":  r"C:\Users\{user}\AppData\Roaming\Spotify\Spotify.exe",
        "notepad":  "notepad.exe",
        "calculator": "calc.exe",
        "explorer": "explorer.exe",
        "paint":    "mspaint.exe",
        "wordpad":  "wordpad.exe",
        "cmd":      "cmd.exe",
        "powershell": "powershell.exe",
        "taskmgr":  "taskmgr.exe",
    }

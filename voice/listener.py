"""
voice/listener.py — Background listener thread.

Flow:
  1. Continuously listen for audio via SpeechRecognition.
  2. If wake word detected → set active mode.
  3. In active mode → transcribe command → route to handler.
  4. Handle command (automation or AI response).
  5. Speak response via Speaker.
"""
from ai.gemini_client import GeminiClient
from memory.memory_manager import MemoryManager
from pydoc import text
import threading
import queue
import time
import speech_recognition as sr

from config import Config
from voice.wake_word import is_wake_word, strip_wake_word
from voice.speaker import Speaker


class ListenerThread(threading.Thread):
    """Background thread that listens, wakes, and dispatches commands."""

    def __init__(self, signals):
        super().__init__(daemon=True)

        self._memory = MemoryManager()
        self._ai = GeminiClient()

        self.signals  = signals
        self.speaker  = Speaker()
        self._active  = False
        self._running = True
        self._cmd_q   = queue.Queue()

        self._recognizer = sr.Recognizer()
        self._recognizer.energy_threshold = Config.ENERGY_THRESHOLD
        self._recognizer.pause_threshold = Config.PAUSE_THRESHOLD
        self._recognizer.dynamic_energy_threshold = True

    # ── thread entry ─────────────────────────────────────────────────────────
    def run(self):
        print("Listener started...")
        self._load_modules()
        self._listen_loop()

    def _load_modules(self):
        from automation.apps   import AppLauncher
        from automation.system import SystemController
        from automation.browser import BrowserController
        from ai.gemini_client  import GeminiClient
        from memory.memory_manager import MemoryManager

        self._memory     = MemoryManager()
        self._apps       = AppLauncher()
        self._system     = SystemController()
        self._browser    = BrowserController()
        self._ai         = GeminiClient()

    # ── main listen loop ─────────────────────────────────────────────────────
    def _listen_loop(self):
        self._set_status("standby")
        while self._running:
            # Check for text commands from UI
            try:
                cmd = self._cmd_q.get_nowait()
                self.handle_command(cmd)
            except queue.Empty:
                pass

            # Mic listening
            try:
                with sr.Microphone() as src:
                    self._recognizer.adjust_for_ambient_noise(src, duration=0.3)
                    self.signals.wave_active.emit(True)
                    audio = self._recognizer.listen(
                        src,
                        timeout=Config.LISTEN_TIMEOUT,
                        phrase_time_limit=Config.PHRASE_TIMEOUT,
                    )
                self.signals.wave_active.emit(False)
                text = self._recognizer.recognize_google(audio)
                print("HEARD:", text)
                print("CALLING HANDLE_COMMAND")
                self.handle_command(text)
                self._process_raw_text(text)
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except sr.RequestError as exc:
                print(f"[Listener] SR request error: {exc}")
                time.sleep(2)
            except Exception as exc:
                print(f"[Listener] Unexpected: {exc}")
                time.sleep(1)

    # ── raw text from mic ─────────────────────────────────────────────────────
    def _process_raw_text(self, text: str):
        self.signals.transcript_ready.emit(f"🎙 \"{text}\"")

        if is_wake_word(text):
            self._active = True
            command = strip_wake_word(text)
            if command:
                self.handle_command(command)
            else:
                self._greet()
        elif self._active:
            self.handle_command(text)

    # ── command dispatch ──────────────────────────────────────────────────────
    def handle_command(self, text: str):
        """Route a text command to the right handler. Called from any thread."""
        if not text:
            return
        # print("USER EMIT 2")
        # self.signals.user_message.emit(text)
        self._set_status("processing")
        self.signals.orb_state.emit("processing")

        try:
            response = self._route(text.lower().strip(), text)
        except Exception as exc:
            response = f"I encountered an error: {exc}"
            print(f"[handle_command] {exc}")
        print("RESPONSE:", response)

        if response:
             print("SPEAKING NOW")
             # self.speaker.speak("Testing voice output")
             self._respond(response)
            
            
        self._set_status("standby")
        self.signals.orb_state.emit("idle")

    def _route(self, low: str, original: str) -> str:
        # ── Time / Date ──
        if any(k in low for k in ("what time", "tell time", "current time")):
            return self._system.get_time()

        if any(k in low for k in ("what date", "today's date", "what's the date", "current date")):
            return self._system.get_date()

        # ── Screenshot ──
        if "screenshot" in low or "take a screenshot" in low:
            from vision.screenshot import take_screenshot
            path = take_screenshot()
            return f"Screenshot saved to {path}"

        # ── System info ──
        if any(k in low for k in ("cpu", "processor usage", "cpu usage")):
            return self._system.get_cpu()

        if any(k in low for k in ("ram", "memory usage", "memory")):
            return self._system.get_ram()

        if any(k in low for k in ("battery", "power")):
            return self._system.get_battery()

        if any(k in low for k in ("internet", "network", "connection", "wifi")):
            return self._system.get_network()

        # ── Volume ──
        if "volume up" in low or "increase volume" in low:
            self._system.volume_up()
            return "Volume increased."

        if "volume down" in low or "decrease volume" in low:
            self._system.volume_down()
            return "Volume decreased."

        if "mute" in low:
            self._system.mute()
            return "Muted."

        # ── Power ──
        if "shutdown" in low and "pc" in low:
            self._respond("Shutting down the computer in 10 seconds.")
            self._system.shutdown()
            return None

        if "restart" in low and "pc" in low:
            self._respond("Restarting the computer in 10 seconds.")
            self._system.restart()
            return None

        if "lock" in low and ("computer" in low or "pc" in low or "screen" in low):
            self._system.lock()
            return "Computer locked."

        # ── Open apps ──
        for app in ("chrome", "firefox", "edge", "brave"):
            if f"open {app}" in low or f"launch {app}" in low:
                return self._apps.open_browser(app)

        if any(k in low for k in ("open vscode", "open vs code", "open visual studio code", "launch vscode")):
            return self._apps.open_app("vscode")

        if any(k in low for k in ("open spotify", "launch spotify", "play spotify")):
            return self._apps.open_app("spotify")

        if any(k in low for k in ("open notepad", "launch notepad")):
            return self._apps.open_app("notepad")

        if any(k in low for k in ("open calculator", "launch calculator", "open calc")):
            return self._apps.open_app("calculator")

        if any(k in low for k in ("open file explorer", "open explorer", "open files")):
            return self._apps.open_app("explorer")

        if any(k in low for k in ("open task manager", "task manager")):
            return self._apps.open_app("taskmgr")

        if any(k in low for k in ("open paint", "launch paint")):
            return self._apps.open_app("paint")

        if any(k in low for k in ("open command prompt", "open cmd", "launch cmd")):
            return self._apps.open_app("cmd")

        if any(k in low for k in ("open powershell", "launch powershell")):
            return self._apps.open_app("powershell")

        # ── YouTube ──
        if "open youtube" in low or "launch youtube" in low:
            return self._browser.open_url("https://youtube.com", "YouTube")

        # ── Google ──
        if "search google for" in low or "google" in low and "search" in low:
            query = low.replace("search google for", "").replace("google search", "").replace("search google", "").strip()
            if query:
                return self._browser.google_search(query)

        # ── General web search ──
        if low.startswith("search for ") or low.startswith("search "):
            query = low.replace("search for ", "").replace("search ", "", 1).strip()
            return self._browser.google_search(query)

        if "open " in low:
            app_name = low.replace("open ", "", 1).replace("launch ", "", 1).strip()
            result = self._apps.open_app(app_name)
            if result:
                return result

        # ── AI fallback ──
        self.signals.orb_state.emit("processing")
        self._memory.add_message("user", str(text))
        history = self._memory.get_history()
        reply   = self._ai.chat(original, history)
        # print("AI RESPONSE:", reply)
        self.speaker.speak(reply)
        # print("SPEAK CALLED")
        self._memory.add_message("assistant", str(reply))
        return reply

    # ── helpers ───────────────────────────────────────────────────────────────
    def _greet(self):
        from config import Config
        msg = f"Hello {Config.USER_NAME}, I'm online. How can I assist you?"
        self._respond(msg)

    def _respond(self, text: str):
        self.signals.jarvis_message.emit(text)
        self._set_status("speaking")
        self.signals.orb_state.emit("speaking")
        self.signals.wave_active.emit(True)
        # self.speaker.speak(text)
        self.signals.wave_active.emit(False)

    def _set_status(self, status: str):
        self.signals.status_changed.emit(status)
        if status == "listening":
            self.signals.orb_state.emit("listening")
        elif status == "standby":
            self.signals.orb_state.emit("idle")

    def force_listen(self):
        """Called by mic button — puts listener in active mode immediately."""
        self._active = True
        self._greet()

    def stop(self):
        self._running = False

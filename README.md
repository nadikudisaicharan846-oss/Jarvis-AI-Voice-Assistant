# J.A.R.V.I.S — Just A Rather Very Intelligent System
### Advanced AI Desktop Assistant · Python 3.12 · PyQt6 · Google Gemini

---

## ✨ Features

| Feature | Details |
|---|---|
| **Wake Word** | Say *"Hey Jarvis"* to activate |
| **Voice Commands** | Open apps, search, screenshots, system stats |
| **AI Chat** | Powered by Google Gemini 1.5 Flash |
| **Futuristic UI** | Animated orb, audio wave, neon-blue theme |
| **Memory** | SQLite conversation history + preferences |
| **System Control** | Volume, shutdown, restart, lock screen |
| **Screenshot** | *"Jarvis, take a screenshot"* |

---

## 🗂️ Project Structure

```
jarvis/
├── main.py                 ← Entry point
├── config.py               ← All configuration
├── requirements.txt
├── .env.example            ← Copy to .env and add your API key
│
├── ui/
│   ├── main_window.py      ← PyQt6 main window
│   ├── widgets.py          ← OrbWidget, AudioWaveWidget, StatCard
│   └── styles.py           ← QSS (CSS) stylesheet
│
├── voice/
│   ├── listener.py         ← Background mic listener thread
│   ├── speaker.py          ← pyttsx3 TTS
│   └── wake_word.py        ← "Hey Jarvis" detection
│
├── ai/
│   └── gemini_client.py    ← Google Gemini API wrapper
│
├── automation/
│   ├── apps.py             ← Application launcher
│   ├── system.py           ← CPU/RAM/battery/volume/power
│   └── browser.py          ← Web browser & search
│
├── memory/
│   └── memory_manager.py   ← SQLite persistence
│
├── vision/
│   └── screenshot.py       ← Full-screen capture
│
├── utils/
│   └── helpers.py          ← Utility functions
│
├── screenshots/            ← Auto-created; saved screenshots
└── assets/                 ← Icons, sounds (optional)
```

---

## ⚙️ Prerequisites

- **Windows 10/11** (Linux/macOS partially supported)
- **Python 3.12+**  →  https://python.org/downloads
- **Microphone** connected and working
- **Google Gemini API key** (free)  →  https://aistudio.google.com/apikey

---

## 🚀 Quick Start

### 1. Clone / Download

```bat
cd Desktop
:: unzip or git clone into jarvis\
```

### 2. Create a Virtual Environment

```bat
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bat
pip install -r requirements.txt
```

> **PyAudio on Windows:** if `pip install PyAudio` fails, install the wheel directly:
> ```bat
> pip install pipwin
> pipwin install pyaudio
> ```

### 4. Configure Your API Key

```bat
copy .env.example .env
notepad .env
```
Paste your Gemini API key after `GEMINI_API_KEY=`.

### 5. Run JARVIS

```bat
python main.py
```

---

## 🎙️ Voice Commands Reference

### System
| Say | Action |
|---|---|
| *"Hey Jarvis"* | Wake up the assistant |
| *"What time is it?"* | Current time |
| *"What's the date?"* | Today's date |
| *"CPU usage"* | Processor usage |
| *"Battery status"* | Battery percentage |
| *"Take a screenshot"* | Saves PNG to `screenshots/` |
| *"Volume up / down"* | Adjust system volume |
| *"Shutdown PC"* | Shuts down in 10 s |
| *"Restart PC"* | Restarts in 10 s |
| *"Lock the computer"* | Locks screen |

### Apps
| Say | Opens |
|---|---|
| *"Open Chrome"* | Google Chrome |
| *"Open Notepad"* | Notepad |
| *"Open Calculator"* | Calc |
| *"Open VS Code"* | Visual Studio Code |
| *"Open Spotify"* | Spotify |
| *"Open File Explorer"* | Windows Explorer |
| *"Open Task Manager"* | Task Manager |

### Web
| Say | Action |
|---|---|
| *"Open YouTube"* | YouTube in browser |
| *"Search Google for Python tutorials"* | Google search |
| *"Search for AI news"* | Google search |

### AI Chat
Anything not matched above is sent to **Gemini AI**:
- *"Explain recursion to me"*
- *"Write a Python function to reverse a string"*
- *"Tell me a joke"*
- *"What is the capital of France?"*

---

## 🖱️ UI Controls

| Control | Description |
|---|---|
| **Orb** (click) | Toggle mic listening |
| **🎙 Mic** button | Manual mic toggle |
| **Text input** | Type commands directly |
| **Command chips** | Click to run sample commands |
| **✕ Clear** | Clear chat history |

---

## 🔧 Troubleshooting

| Problem | Fix |
|---|---|
| `PyAudio` install fails | Use `pipwin install pyaudio` |
| Mic not detected | Check Windows sound settings → Input device |
| No voice output | Run `python -c "import pyttsx3; e=pyttsx3.init(); e.say('test'); e.runAndWait()"` |
| Gemini errors | Verify `GEMINI_API_KEY` in `.env`; check quota |
| App won't open | Edit `APP_PATHS` in `config.py` with your actual paths |

---

## 🛣️ Roadmap / Future Improvements

- [ ] Pvporcupine wake word (always-on, no transcription until wake)
- [ ] Face recognition login with OpenCV
- [ ] `edge-tts` for higher quality Microsoft voices
- [ ] Reminder system with desktop notifications
- [ ] Plugin / skill system for extensibility
- [ ] Custom hotkey to toggle listening
- [ ] Dark / light theme switcher
- [ ] Settings GUI panel

---

## 📝 License
MIT — free to use, modify, and distribute.

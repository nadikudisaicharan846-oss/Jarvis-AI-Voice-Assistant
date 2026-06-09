@echo off
echo ============================================
echo   JARVIS AI Assistant — Auto Installer
echo ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Download from https://python.org
    pause
    exit /b 1
)

:: Create venv
echo [1/4] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate

:: Upgrade pip
echo [2/4] Upgrading pip...
python -m pip install --upgrade pip >nul

:: Install requirements
echo [3/4] Installing dependencies...
pip install -r requirements.txt

:: Handle PyAudio fallback
python -c "import pyaudio" >nul 2>&1
if errorlevel 1 (
    echo [INFO] PyAudio standard install failed. Trying pipwin...
    pip install pipwin >nul
    pipwin install pyaudio
)

:: Setup .env
if not exist .env (
    echo [4/4] Creating .env from template...
    copy .env.example .env
    echo.
    echo [ACTION REQUIRED] Open .env with Notepad and add your Gemini API key!
    echo Get it free at: https://aistudio.google.com/apikey
    notepad .env
) else (
    echo [4/4] .env already exists. Skipping.
)

echo.
echo ============================================
echo   Installation complete!
echo   Run: python main.py
echo ============================================
pause

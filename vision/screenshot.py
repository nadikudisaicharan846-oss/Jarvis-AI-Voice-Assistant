"""
vision/screenshot.py — Screenshot capture utility.
"""
import os
from datetime import datetime
from config import Config

try:
    import pyautogui
    HAS_PYAUTOGUI = True
except ImportError:
    HAS_PYAUTOGUI = False

try:
    from PIL import ImageGrab
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def take_screenshot() -> str:
    """
    Capture the full screen and save it to the screenshots folder.
    Returns the absolute path of the saved file.
    """
    os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(Config.SCREENSHOTS_DIR, f"jarvis_{ts}.png")

    if HAS_PYAUTOGUI:
        img = pyautogui.screenshot()
        img.save(path)
    elif HAS_PIL:
        img = ImageGrab.grab()
        img.save(path)
    else:
        raise RuntimeError(
            "Install pyautogui or Pillow to enable screenshot capture."
        )

    return path

"""
voice/wake_word.py — Lightweight keyword-based wake-word detection.

No paid API needed: we listen for "hey jarvis" in the transcribed text.
Optionally uses pvporcupine if the key is provided in .env.
"""
from config import Config


def is_wake_word(text: str) -> bool:
    """Return True if *text* contains the wake word."""
    if not text:
        return False
    cleaned = text.lower().strip()
    wake = Config.WAKE_WORD.lower()

    # Direct match
    if wake in cleaned:
        return True

    # Fuzzy alternatives people commonly say
    aliases = [
        "hey jarvis", "hi jarvis", "okay jarvis", "ok jarvis",
        "jarvis wake up", "jarvis", "hello jarvis",
    ]
    return any(a in cleaned for a in aliases)


def strip_wake_word(text: str) -> str:
    """Remove the wake word prefix so only the command remains."""
    lower = text.lower().strip()
    prefixes = [
        "hey jarvis,", "hey jarvis", "hi jarvis,", "hi jarvis",
        "okay jarvis,", "okay jarvis", "ok jarvis,", "ok jarvis",
        "hello jarvis,", "hello jarvis", "jarvis,", "jarvis",
    ]
    for p in prefixes:
        if lower.startswith(p):
            return text[len(p):].strip()
    return text.strip()

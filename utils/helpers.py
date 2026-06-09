"""
utils/helpers.py — General helper functions for JARVIS.
"""
import os
from config import Config


def setup_directories():
    """Create all required directories on first run."""
    dirs = [
        Config.SCREENSHOTS_DIR,
        Config.ASSETS_DIR,
        os.path.dirname(Config.MEMORY_DB),
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def get_system_stats() -> dict:
    """Thin wrapper used by the UI stats timer."""
    from automation.system import get_system_stats_raw
    return get_system_stats_raw()


def sanitize_text(text: str) -> str:
    """Strip leading/trailing whitespace and collapse internal spaces."""
    import re
    return re.sub(r"\s+", " ", text).strip()


def truncate(text: str, max_len: int = 200) -> str:
    """Truncate *text* to *max_len* characters with an ellipsis."""
    return text[:max_len] + "…" if len(text) > max_len else text


def format_bytes(n: int) -> str:
    """Human-readable byte size."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"

"""
main.py — JARVIS AI Desktop Assistant entry point.

Run:
    python main.py
"""
import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore    import Qt
from PyQt6.QtGui     import QIcon

from ui.main_window import JarvisMainWindow
from utils.helpers  import setup_directories


def main():
    # ── Prepare filesystem ──
    setup_directories()

    # ── Create Qt application ──
    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS")
    app.setApplicationDisplayName("J.A.R.V.I.S")
    app.setOrganizationName("Anthropic Demo")

    # High-DPI support
    # (Qt6 enables this by default, but kept explicit for clarity)

    # Optional app icon
    icon_path = os.path.join(os.path.dirname(__file__), "assets", "jarvis_icon.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    # ── Launch main window ──
    window = JarvisMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

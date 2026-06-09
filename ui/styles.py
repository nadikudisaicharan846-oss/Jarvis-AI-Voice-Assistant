"""
ui/styles.py - Futuristic QSS stylesheet for JARVIS
"""

MAIN_STYLE = """
/* ── Base ─────────────────────────────────────────── */
QMainWindow, QWidget {
    background-color: #050510;
    color: #dff6ff;
    font-family: 'Segoe UI', 'Arial', sans-serif;
}

/* ── Scrollbars ───────────────────────────────────── */
QScrollBar:vertical {
    background: #07091a;
    width: 5px;
    border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #00c8f0;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical { height: 0px; }

QScrollBar:horizontal {
    background: #07091a;
    height: 5px;
    border-radius: 3px;
}
QScrollBar::handle:horizontal {
    background: #00c8f0;
    border-radius: 3px;
}
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal { width: 0px; }

/* ── Chat Display ─────────────────────────────────── */
QTextEdit#chatDisplay {
    background-color: rgba(0, 8, 25, 0.85);
    border: 1px solid rgba(0, 200, 240, 0.18);
    border-radius: 14px;
    padding: 18px;
    color: #dff6ff;
    font-size: 14px;
    line-height: 1.7;
    selection-background-color: #00c8f0;
}

/* ── Text Input ───────────────────────────────────── */
QLineEdit#inputField {
    background-color: rgba(0, 15, 35, 0.9);
    border: 1px solid rgba(0, 200, 240, 0.35);
    border-radius: 24px;
    padding: 12px 22px;
    color: #dff6ff;
    font-size: 14px;
    selection-background-color: #00c8f0;
}
QLineEdit#inputField:focus {
    border: 1.5px solid #00c8f0;
    background-color: rgba(0, 20, 50, 0.95);
}
QLineEdit#inputField::placeholder {
    color: rgba(0, 200, 240, 0.35);
}

/* ── Buttons ──────────────────────────────────────── */
QPushButton#sendBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0055cc, stop:1 #00c8f0);
    border: none;
    border-radius: 22px;
    color: white;
    font-size: 14px;
    font-weight: bold;
    padding: 10px 22px;
    min-width: 80px;
}
QPushButton#sendBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0066ee, stop:1 #20d8ff);
}
QPushButton#sendBtn:pressed {
    background: #003399;
}

QPushButton#micBtn {
    background: transparent;
    border: 2px solid rgba(0, 200, 240, 0.4);
    border-radius: 22px;
    color: #00c8f0;
    font-size: 13px;
    padding: 10px 18px;
}
QPushButton#micBtn:hover {
    border-color: #00c8f0;
    background: rgba(0, 200, 240, 0.08);
}
QPushButton#micBtn:pressed {
    background: rgba(0, 200, 240, 0.2);
}

QPushButton#clearBtn {
    background: transparent;
    border: 1px solid rgba(255, 60, 80, 0.4);
    border-radius: 18px;
    color: rgba(255, 100, 120, 0.8);
    font-size: 12px;
    padding: 6px 14px;
}
QPushButton#clearBtn:hover {
    border-color: #ff3c50;
    color: #ff3c50;
    background: rgba(255, 60, 80, 0.08);
}

/* ── Labels ───────────────────────────────────────── */
QLabel#titleLabel {
    color: #00c8f0;
    font-size: 26px;
    font-weight: bold;
    letter-spacing: 10px;
}
QLabel#subtitleLabel {
    color: rgba(0, 200, 240, 0.4);
    font-size: 10px;
    letter-spacing: 5px;
}
QLabel#statusLabel {
    color: #00c8f0;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 3px;
    padding: 4px 12px;
    border: 1px solid rgba(0, 200, 240, 0.3);
    border-radius: 10px;
    background: rgba(0, 200, 240, 0.06);
}
QLabel#transcriptLabel {
    color: rgba(200, 240, 255, 0.7);
    font-size: 13px;
    font-style: italic;
    padding: 6px 14px;
}
QLabel#statTitle {
    color: rgba(0, 200, 240, 0.5);
    font-size: 10px;
    letter-spacing: 2px;
}
QLabel#statValue {
    color: #00c8f0;
    font-size: 18px;
    font-weight: bold;
}

/* ── Frames ───────────────────────────────────────── */
QFrame#statsFrame {
    background-color: rgba(0, 8, 25, 0.6);
    border: 1px solid rgba(0, 200, 240, 0.12);
    border-radius: 12px;
    padding: 8px;
}
QFrame#divider {
    background-color: rgba(0, 200, 240, 0.15);
    max-height: 1px;
}
QFrame#headerFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(0, 50, 100, 0.3),
        stop:0.5 rgba(0, 200, 240, 0.05),
        stop:1 rgba(0, 50, 100, 0.3));
    border-bottom: 1px solid rgba(0, 200, 240, 0.2);
}
QFrame#commandsFrame {
    background: rgba(0, 8, 25, 0.6);
    border: 1px solid rgba(0, 200, 240, 0.1);
    border-radius: 10px;
}

/* ── ProgressBar ──────────────────────────────────── */
QProgressBar {
    background-color: rgba(0, 200, 240, 0.08);
    border: 1px solid rgba(0, 200, 240, 0.2);
    border-radius: 4px;
    max-height: 6px;
    text-align: center;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0044aa, stop:1 #00c8f0);
    border-radius: 4px;
}

/* ── Tooltip ──────────────────────────────────────── */
QToolTip {
    background-color: #0a1030;
    color: #00c8f0;
    border: 1px solid rgba(0, 200, 240, 0.4);
    border-radius: 6px;
    padding: 5px;
    font-size: 12px;
}
"""

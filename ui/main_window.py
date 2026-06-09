"""
ui/main_window.py — Main JARVIS PyQt6 window
"""
import threading
from datetime import datetime
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel,
    QFrame, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject, pyqtSlot
from PyQt6.QtGui import QFont, QTextCursor
from ui.widgets import OrbWidget, AudioWaveWidget, StatCard, CommandChip
from ui.styles import MAIN_STYLE


# ─── Signal bridge (thread-safe UI updates) ───────────────────────────────────
class JarvisSignals(QObject):
    user_message     = pyqtSignal(str)
    jarvis_message   = pyqtSignal(str)
    status_changed   = pyqtSignal(str)
    transcript_ready = pyqtSignal(str)
    stats_updated    = pyqtSignal(dict)
    orb_state        = pyqtSignal(str)
    wave_active      = pyqtSignal(bool)


# ─── Main Window ─────────────────────────────────────────────────────────────
class JarvisMainWindow(QMainWindow):

    SAMPLE_COMMANDS = [
        "Open Chrome", "Open Notepad", "Open Calculator",
        "Search Google for Python", "Take a screenshot",
        "What time is it?", "What's the date?",
        "CPU usage", "Battery status",
        "Open YouTube", "Tell me a joke",
        "Shutdown PC", "Restart PC",
        "Volume up", "Volume down",
    ]

    def __init__(self):
        super().__init__()
        self.signals = JarvisSignals()
        self._setup_window()
        self._build_ui()
        self._connect_signals()
        self._start_backend()
        self._start_stats_refresh()
        self._show_welcome()

    # ── window setup ─────────────────────────────────────────────────────────
    def _setup_window(self):
        from config import Config
        self.setWindowTitle(Config.WINDOW_TITLE)
        self.resize(Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT)
        self.setMinimumSize(900, 580)
        self.setStyleSheet(MAIN_STYLE)

    # ── UI construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._make_header())
        root.addWidget(self._make_divider())

        # ─── body row ───
        body = QHBoxLayout()
        body.setContentsMargins(16, 12, 16, 12)
        body.setSpacing(14)

        body.addWidget(self._make_chat_panel(), 6)
        body.addWidget(self._make_right_panel(), 3)

        root.addLayout(body, 1)
        root.addWidget(self._make_divider())
        root.addWidget(self._make_footer())

    # ── header ───────────────────────────────────────────────────────────────
    def _make_header(self):
        frame = QFrame()
        frame.setObjectName("headerFrame")
        frame.setFixedHeight(64)
        h = QHBoxLayout(frame)
        h.setContentsMargins(24, 0, 24, 0)

        title = QLabel("J·A·R·V·I·S")
        title.setObjectName("titleLabel")

        subtitle = QLabel("JUST A RATHER VERY INTELLIGENT SYSTEM")
        subtitle.setObjectName("subtitleLabel")

        self.status_lbl = QLabel("● STANDBY")
        self.status_lbl.setObjectName("statusLabel")

        h.addWidget(title)
        h.addWidget(subtitle, 0, Qt.AlignmentFlag.AlignBottom)
        h.addStretch()
        h.addWidget(self.status_lbl)
        return frame

    # ── chat panel ────────────────────────────────────────────────────────────
    def _make_chat_panel(self):
        panel = QWidget()
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)

        self.chat_display = QTextEdit()
        self.chat_display.setObjectName("chatDisplay")
        self.chat_display.setReadOnly(True)
        v.addWidget(self.chat_display, 1)

        # transcript
        self.transcript_lbl = QLabel("Say  \"Hey Jarvis\"  to wake me up  🎙")
        self.transcript_lbl.setObjectName("transcriptLabel")
        self.transcript_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self.transcript_lbl)

        return panel

    # ── right panel ───────────────────────────────────────────────────────────
    def _make_right_panel(self):
        panel = QWidget()
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(14)

        # ── orb ──
        orb_row = QHBoxLayout()
        orb_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.orb = OrbWidget()
        orb_row.addWidget(self.orb)
        v.addLayout(orb_row)

        # wave
        self.wave = AudioWaveWidget()
        v.addWidget(self.wave)

        # ── system stats ──
        stats_frame = QFrame()
        stats_frame.setObjectName("statsFrame")
        stats_grid = QHBoxLayout(stats_frame)
        stats_grid.setContentsMargins(10, 8, 10, 8)
        stats_grid.setSpacing(8)

        self.cpu_card  = StatCard("CPU")
        self.ram_card  = StatCard("RAM")
        self.bat_card  = StatCard("BAT")
        self.net_card  = StatCard("NET")
        for c in (self.cpu_card, self.ram_card, self.bat_card, self.net_card):
            stats_grid.addWidget(c)
        v.addWidget(stats_frame)

        # ── quick commands ──
        cmd_label = QLabel("QUICK COMMANDS")
        cmd_label.setObjectName("statTitle")
        v.addWidget(cmd_label)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background:transparent;")

        chips_w = QWidget()
        chips_w.setStyleSheet("background:transparent;")
        chips_layout = _FlowLayout(chips_w, h_spacing=4, v_spacing=4)
        for cmd in self.SAMPLE_COMMANDS:
            chip = CommandChip(cmd)
            chip.clicked.connect(self._on_chip_clicked)
            chips_layout.addWidget(chip)

        scroll.setWidget(chips_w)
        v.addWidget(scroll, 1)

        return panel

    # ── footer ────────────────────────────────────────────────────────────────
    def _make_footer(self):
        frame = QWidget()
        frame.setFixedHeight(62)
        h = QHBoxLayout(frame)
        h.setContentsMargins(16, 8, 16, 8)
        h.setSpacing(10)

        self.input_field = QLineEdit()
        self.input_field.setObjectName("inputField")
        self.input_field.setPlaceholderText("Type a command or message…")
        self.input_field.returnPressed.connect(self._on_send)

        self.mic_btn  = QPushButton("🎙 Mic")
        self.mic_btn.setObjectName("micBtn")
        self.mic_btn.setFixedWidth(90)
        self.mic_btn.setCheckable(True)
        self.mic_btn.clicked.connect(self._toggle_mic)

        self.send_btn = QPushButton("Send ➤")
        self.send_btn.setObjectName("sendBtn")
        self.send_btn.setFixedWidth(100)
        self.send_btn.clicked.connect(self._on_send)

        self.clear_btn = QPushButton("✕ Clear")
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.setFixedWidth(80)
        self.clear_btn.clicked.connect(self.chat_display.clear)

        h.addWidget(self.mic_btn)
        h.addWidget(self.input_field, 1)
        h.addWidget(self.clear_btn)
        h.addWidget(self.send_btn)
        return frame

    def _make_divider(self):
        d = QFrame()
        d.setObjectName("divider")
        d.setFrameShape(QFrame.Shape.HLine)
        d.setFixedHeight(1)
        return d

    # ── signal wiring ─────────────────────────────────────────────────────────
    def _connect_signals(self):
        s = self.signals
        s.user_message.connect(self._append_user)
        s.jarvis_message.connect(self._append_jarvis)
        s.status_changed.connect(self._set_status)
        s.transcript_ready.connect(self.transcript_lbl.setText)
        s.stats_updated.connect(self._update_stats)
        s.orb_state.connect(self.orb.set_state)
        s.wave_active.connect(self.wave.set_active)
        self.orb.clicked.connect(self._toggle_mic)

    # ── backend startup ───────────────────────────────────────────────────────
    def _start_backend(self):
        from voice.listener import ListenerThread
        self.listener = ListenerThread(self.signals)
        self.listener.daemon = True
        self.listener.start()

    def _start_stats_refresh(self):
        from utils.helpers import get_system_stats
        def _refresh():
            try:
                stats = get_system_stats()
                self.signals.stats_updated.emit(stats)
            except Exception:
                pass
        t = QTimer(self)
        t.timeout.connect(_refresh)
        t.start(3000)
        _refresh()

    # ── slots ─────────────────────────────────────────────────────────────────
    @pyqtSlot(str)
    def _append_user(self, text: str):
        ts = datetime.now().strftime("%H:%M")
        self.chat_display.append(
            f'<div style="margin:6px 0;">'
            f'<span style="color:#888;font-size:11px;">[{ts}] </span>'
            f'<span style="color:#aaddff;font-weight:bold;">You:</span> '
            f'<span style="color:#dff6ff;">{text}</span>'
            f'</div>'
        )
        self._scroll_bottom()

    @pyqtSlot(str)
    def _append_jarvis(self, text: str):
        ts = datetime.now().strftime("%H:%M")
        self.chat_display.append(
            f'<div style="margin:6px 0;">'
            f'<span style="color:#888;font-size:11px;">[{ts}] </span>'
            f'<span style="color:#00c8f0;font-weight:bold;">Jarvis:</span> '
            f'<span style="color:#e8faff;">{text}</span>'
            f'</div>'
        )
        self._scroll_bottom()

    def _scroll_bottom(self):
        self.chat_display.moveCursor(QTextCursor.MoveOperation.End)

    @pyqtSlot(str)
    def _set_status(self, status: str):
        icons = {
            "standby":    "● STANDBY",
            "listening":  "◉ LISTENING",
            "processing": "⟳ PROCESSING",
            "speaking":   "♪ SPEAKING",
            "error":      "⚠ ERROR",
        }
        self.status_lbl.setText(icons.get(status.lower(), f"● {status.upper()}"))

    @pyqtSlot(dict)
    def _update_stats(self, stats: dict):
        self.cpu_card.set_value(f"{stats.get('cpu', 0):.0f}%")
        self.ram_card.set_value(f"{stats.get('ram', 0):.0f}%")
        bat = stats.get("battery")
        self.bat_card.set_value(f"{bat:.0f}%" if bat is not None else "N/A")
        self.net_card.set_value("ON" if stats.get("network") else "OFF")

    def _on_send(self):
        text = self.input_field.text().strip()
        if not text:
            return
        self.input_field.clear()
        #print("USER EMIT 1")
        self.signals.user_message.emit(text)
        threading.Thread(
            target=self.listener.handle_command, args=(text,), daemon=True
        ).start()

    def _on_chip_clicked(self, cmd: str):
        self.input_field.setText(cmd)
        self._on_send()

    def _toggle_mic(self):
        if self.mic_btn.isChecked():
            self.mic_btn.setText("🔴 Stop")
            self.listener.force_listen()
        else:
            self.mic_btn.setText("🎙 Mic")

    def _show_welcome(self):
        from config import Config
        self._append_jarvis(
            f"Online and ready, {Config.USER_NAME}. "
            f"Say <b>\"Hey Jarvis\"</b> or type a command below."
        )


# ─── Simple Flow Layout (PyQt6 doesn't ship one) ─────────────────────────────
class _FlowLayout:
    """Minimal flow layout wrapper using multiple QHBoxLayouts."""

    def __init__(self, parent: QWidget, h_spacing: int = 6, v_spacing: int = 6):
        self._outer = QVBoxLayout(parent)
        self._outer.setContentsMargins(4, 4, 4, 4)
        self._outer.setSpacing(v_spacing)
        self._hs = h_spacing
        self._row: QHBoxLayout | None = None
        self._row_width = 0
        self._max_w = 260
        self._widgets = []

    def addWidget(self, w: QWidget):
        self._widgets.append(w)
        if self._row is None or self._row_width > self._max_w:
            row_w = QWidget()
            row_w.setStyleSheet("background:transparent;")
            self._row = QHBoxLayout(row_w)
            self._row.setContentsMargins(0, 0, 0, 0)
            self._row.setSpacing(self._hs)
            self._row.setAlignment(Qt.AlignmentFlag.AlignLeft)
            self._outer.addWidget(row_w)
            self._row_width = 0
        self._row.addWidget(w)
        self._row_width += 90

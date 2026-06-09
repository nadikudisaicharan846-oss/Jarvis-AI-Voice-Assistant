"""
ui/widgets.py — Custom animated widgets for JARVIS UI
"""
import math
import random
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame
from PyQt6.QtCore import Qt, QTimer, QRectF, pyqtSignal, QPointF
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QRadialGradient,
    QPainterPath, QFont, QLinearGradient
)


# ─────────────────────────────────────────────────────────────────────────────
class OrbWidget(QWidget):
    """Central animated orb — changes colour & animation based on state."""

    clicked = pyqtSignal()

    IDLE       = "idle"
    LISTENING  = "listening"
    PROCESSING = "processing"
    SPEAKING   = "speaking"

    _STATE_COLORS = {
        IDLE:       (0, 120, 200),
        LISTENING:  (0, 212, 255),
        PROCESSING: (120, 0, 255),
        SPEAKING:   (0, 255, 170),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(230, 230)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.state       = self.IDLE
        self._angle      = 0.0
        self._pulse      = 0.0
        self._wave_off   = 0.0
        self._particles  = self._make_particles()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)   # ~30 fps

    # ── helpers ──────────────────────────────────────────────────────────────
    def _make_particles(self):
        pts = []
        for i in range(10):
            pts.append({
                "angle":  i * 36 + random.uniform(-10, 10),
                "radius": 90 + random.uniform(-8, 8),
                "size":   random.uniform(2, 5),
                "speed":  random.uniform(0.4, 1.2),
                "alpha":  random.randint(80, 200),
            })
        return pts

    def set_state(self, state: str):
        self.state = state
        self.update()

    def _tick(self):
        self._angle    = (self._angle + 0.8) % 360
        self._pulse   += 0.06
        self._wave_off += 0.12
        for p in self._particles:
            p["angle"] = (p["angle"] + p["speed"]) % 360
        self.update()

    def mousePressEvent(self, event):
        self.clicked.emit()

    # ── paint ─────────────────────────────────────────────────────────────────
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        r, g, b = self._STATE_COLORS.get(self.state, (0, 120, 200))

        # --- outer atmospheric glow ---
        for i in range(5):
            gr = QRadialGradient(cx, cy, 110 + i * 6)
            gr.setColorAt(0,   QColor(r, g, b, max(0, 28 - i * 6)))
            gr.setColorAt(1,   QColor(0, 0, 0, 0))
            painter.setBrush(QBrush(gr))
            painter.setPen(Qt.PenStyle.NoPen)
            rr = 115 + i * 6
            painter.drawEllipse(QRectF(cx - rr, cy - rr, rr * 2, rr * 2))

        # --- rotating arcs (listen / process) ---
        if self.state in (self.LISTENING, self.PROCESSING):
            for idx, offset in enumerate([0, 120, 240]):
                angle = self._angle + offset
                alpha = 160 - idx * 40
                pen = QPen(QColor(r, g, b, alpha), 1.5)
                pen.setStyle(Qt.PenStyle.DashLine if idx > 0 else Qt.PenStyle.SolidLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                rr = 88 - idx * 7
                painter.drawArc(
                    QRectF(cx - rr, cy - rr, rr * 2, rr * 2),
                    int(angle * 16), int(220 * 16)
                )

        # --- main ring ---
        ring_alpha = int(140 + math.sin(self._pulse * 2) * 90)
        ring_r = 86 + math.sin(self._pulse) * 3
        painter.setPen(QPen(QColor(r, g, b, ring_alpha), 1.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QRectF(cx - ring_r, cy - ring_r, ring_r * 2, ring_r * 2))

        # --- secondary ring ---
        painter.setPen(QPen(QColor(r, g, b, 50), 0.8))
        rr2 = 96
        painter.drawEllipse(QRectF(cx - rr2, cy - rr2, rr2 * 2, rr2 * 2))

        # --- orb body ---
        orb_r = 68 + math.sin(self._pulse) * 3
        body_gr = QRadialGradient(cx - 14, cy - 14, orb_r * 1.3)
        body_gr.setColorAt(0.0, QColor(min(r + 110, 255), min(g + 110, 255), min(b + 110, 255), 240))
        body_gr.setColorAt(0.4, QColor(r, g, b, 210))
        body_gr.setColorAt(0.8, QColor(r // 2, g // 2, b // 2, 190))
        body_gr.setColorAt(1.0, QColor(0, 0, 20, 200))
        painter.setBrush(QBrush(body_gr))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(cx - orb_r, cy - orb_r, orb_r * 2, orb_r * 2))

        # --- inner specular highlight ---
        hl_gr = QRadialGradient(cx - 12, cy - 12, 32)
        hl_gr.setColorAt(0, QColor(255, 255, 255, 160))
        hl_gr.setColorAt(1, QColor(r, g, b, 0))
        painter.setBrush(QBrush(hl_gr))
        painter.drawEllipse(QRectF(cx - 38, cy - 38, 76, 76))

        # --- voice wave (speaking) ---
        if self.state == self.SPEAKING:
            painter.setPen(QPen(QColor(r, g, b, 220), 2))
            path = QPainterPath()
            pts = 60
            ww = 90
            sx = cx - ww / 2
            for i in range(pts):
                t = i / pts
                x = sx + t * ww
                envelope = math.sin(t * math.pi)  # fade at edges
                y = cy + envelope * 18 * math.sin(i * 0.4 + self._wave_off)
                if i == 0:
                    path.moveTo(x, y)
                else:
                    path.lineTo(x, y)
            painter.drawPath(path)

        # --- orbital particles ---
        for p in self._particles:
            ar = math.radians(p["angle"])
            px = cx + p["radius"] * math.cos(ar)
            py = cy + p["radius"] * math.sin(ar)
            a = p["alpha"] if self.state != self.IDLE else p["alpha"] // 2
            painter.setBrush(QBrush(QColor(r, g, b, a)))
            painter.setPen(Qt.PenStyle.NoPen)
            s = p["size"]
            painter.drawEllipse(QRectF(px - s / 2, py - s / 2, s, s))

        # --- centre "J" letter ---
        f = QFont("Arial", 24, QFont.Weight.Bold)
        painter.setFont(f)
        painter.setPen(QColor(255, 255, 255, 200))
        painter.drawText(QRectF(cx - 24, cy - 24, 48, 48), Qt.AlignmentFlag.AlignCenter, "J")


# ─────────────────────────────────────────────────────────────────────────────
class AudioWaveWidget(QWidget):
    """Horizontal audio-wave bar that animates when active."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self._bars   = [random.uniform(0.05, 0.15) for _ in range(30)]
        self._active = False
        self._timer  = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(60)

    def set_active(self, active: bool):
        self._active = active

    def _tick(self):
        if self._active:
            for i in range(len(self._bars)):
                target = random.uniform(0.1, 1.0)
                self._bars[i] += (target - self._bars[i]) * 0.3
        else:
            for i in range(len(self._bars)):
                self._bars[i] += (0.05 - self._bars[i]) * 0.15
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        n = len(self._bars)
        bar_w = w / (n * 2)
        cx = w / 2
        color = QColor(0, 212, 255, 200) if self._active else QColor(0, 100, 160, 100)
        for i, val in enumerate(self._bars):
            bh = max(4, val * (h - 4))
            x  = (i / n) * w + bar_w * 0.5
            gr = QLinearGradient(0, h / 2 - bh / 2, 0, h / 2 + bh / 2)
            gr.setColorAt(0, QColor(0, 212, 255, 40))
            gr.setColorAt(0.5, color)
            gr.setColorAt(1, QColor(0, 212, 255, 40))
            painter.setBrush(QBrush(gr))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(
                QRectF(x, h / 2 - bh / 2, bar_w * 0.7, bh), 2, 2
            )


# ─────────────────────────────────────────────────────────────────────────────
class StatCard(QFrame):
    """A small metric card showing title + value + optional progress bar."""

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("statsFrame")
        self.setMinimumWidth(110)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)

        self._title_lbl = QLabel(title.upper())
        self._title_lbl.setObjectName("statTitle")
        self._title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._val_lbl = QLabel("—")
        self._val_lbl.setObjectName("statValue")
        self._val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(self._title_lbl)
        lay.addWidget(self._val_lbl)

    def set_value(self, text: str):
        self._val_lbl.setText(text)


# ─────────────────────────────────────────────────────────────────────────────
class CommandChip(QLabel):
    """Small clickable label showing a voice command example."""

    clicked = pyqtSignal(str)

    def __init__(self, text: str, parent=None):
        super().__init__(f"  {text}  ", parent)
        self._cmd = text
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QLabel {
                background: rgba(0,200,240,0.08);
                border: 1px solid rgba(0,200,240,0.25);
                border-radius: 12px;
                color: rgba(200,240,255,0.8);
                font-size: 11px;
                padding: 4px 8px;
                margin: 2px;
            }
            QLabel:hover {
                background: rgba(0,200,240,0.18);
                border-color: rgba(0,200,240,0.5);
                color: #dff6ff;
            }
        """)

    def mousePressEvent(self, event):
        self.clicked.emit(self._cmd)

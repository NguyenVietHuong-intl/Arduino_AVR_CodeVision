"""Package drawing (PDIP / TQFP) with clickable, colour-coded pins."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainter, QPen
from PySide6.QtWidgets import QToolTip, QWidget

from .devices import DEVICES
from .i18n import _
from .model import effective_pin, pin_claims

COLORS = {
    "free": "#cbd5e1",
    "in": "#60a5fa",
    "in_pu": "#2dd4bf",
    "out": "#22c55e",
    "periph": "#f59e0b",
    "analog": "#c084fc",
    "sys": "#94a3b8",
    "power": "#475569",
    "conflict": "#ef4444",
}

LEGEND = [
    ("out", "Output"), ("in", "Input"), ("in_pu", "Pull-up"), ("periph", "Ngoại vi"),
    ("analog", "Analog"), ("sys", "Hệ thống"), ("conflict", "Xung đột"),
]


class ChipView(QWidget):
    pinClicked = Signal(str, object)   # pin name, QPoint (global)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.cfg: dict | None = None
        self._hit: list[tuple[QRectF, str, int]] = []
        self._hover = -1
        self.setMouseTracking(True)
        self.setMinimumSize(260, 220)

    def set_config(self, cfg: dict) -> None:
        self.cfg = cfg
        self.update()

    # ------------------------------------------------------------------ state
    def _pin_state(self, name: str, claims: dict) -> tuple[str, str]:
        """(color key, text) for a package pin name."""
        cfg = self.cfg
        if name in ("VCC", "GND", "AVCC", "AREF"):
            return "power", name
        if name not in cfg["pins"]:      # ADC6/ADC7 analog-only pins on TQFP
            ch = int(name[3:])
            used = cfg["adc"]["en"] and ch in cfg["adc"]["channels"]
            return ("analog" if used else "free"), name
        cl = claims.get(name, [])
        lab = cfg["pins"][name]["label"]
        if len(cl) > 1:
            return "conflict", " / ".join(_(f) for f, _k in cl)
        if cl:
            func, kind = cl[0]
            key = {"out": "periph", "in": "periph", "hw": "periph", "analog": "analog", "sys": "sys"}[kind]
            return key, _(func) + (f" [{lab}]" if lab else "")
        mode = cfg["pins"][name]["mode"]
        extra = " ⚡PCINT" if cfg["pins"][name]["pcint"] else ""
        if mode in ("out0", "out1"):
            return "out", (lab or ("OUT=" + mode[-1])) + extra
        if mode == "in_pu":
            return "in_pu", (lab or "IN↑") + extra
        if lab or extra:
            return "in", (lab or "IN") + extra
        return "free", ""

    # ------------------------------------------------------------------ paint
    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#f8fafc"))
        self._hit.clear()
        if not self.cfg:
            return
        dev = DEVICES[self.cfg["device"]]
        pins = dev["packages"][self.cfg["package"]]
        claims = pin_claims(self.cfg)
        n = len(pins)
        W, H = self.width(), self.height() - 22
        if self.cfg["package"].startswith("TQFP"):
            self._paint_qfp(p, pins, claims, W, H)
        else:
            self._paint_dip(p, pins, claims, W, H)
        self._paint_legend(p)
        _ = n

    def _font(self, px: float, bold: bool = False) -> QFont:
        f = QFont("Segoe UI")
        f.setPixelSize(max(8, int(px)))
        f.setBold(bold)
        return f

    def _draw_pin(self, p: QPainter, r: QRectF, idx: int, name: str, color: str) -> None:
        hov = self._hover == idx
        p.setPen(QPen(QColor("#0f172a") if hov else QColor("#334155"), 2 if hov else 1))
        p.setBrush(QBrush(QColor(COLORS[color])))
        p.drawRoundedRect(r, 2, 2)
        self._hit.append((r, name, idx))

    def _paint_dip(self, p: QPainter, pins: list[str], claims: dict, W: int, H: int) -> None:
        half = len(pins) // 2
        pitch = min(28.0 if half > 4 else 46.0, (H - 30) / half)
        bw = min(150.0, W * 0.26)
        bh = pitch * half + 10
        x0 = (W - bw) / 2
        y0 = 8 + (H - bh) / 2
        p.setPen(QPen(QColor("#1e293b"), 1.5))
        p.setBrush(QColor("#1f2937"))
        p.drawRoundedRect(QRectF(x0, y0, bw, bh), 6, 6)
        p.setBrush(QColor("#f8fafc"))
        p.drawEllipse(QPointF(x0 + bw / 2, y0), 9, 9)
        # device name written vertically along the body axis (like the real marking)
        p.save()
        p.translate(x0 + bw / 2, y0 + bh / 2)
        p.rotate(-90)
        p.setPen(QColor("#94a3b8"))
        p.setFont(self._font(min(15.0, bh / 12), True))
        p.drawText(QRectF(-bh / 2, -bw * 0.18, bh, bw * 0.36), Qt.AlignmentFlag.AlignCenter,
                   self.cfg["device"] + ("\n" + self.cfg["package"] if bh > 250 else ""))
        p.restore()
        pl = min(34.0, bw * 0.28)
        ph = pitch * 0.62
        fpx = min(13.0, pitch * 0.5)
        for i, name in enumerate(pins):
            left = i < half
            row = i if left else len(pins) - 1 - i
            cy = y0 + 5 + pitch * row + pitch / 2
            color, text = self._pin_state(name, claims)
            r = QRectF(x0 - pl if left else x0 + bw, cy - ph / 2, pl, ph)
            self._draw_pin(p, r, i, name, color)
            p.setPen(QColor("#0f172a"))
            p.setFont(self._font(fpx * 0.85))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(i + 1))
            # name inside body edge
            p.setPen(QColor("#e2e8f0"))
            p.setFont(self._font(fpx, True))
            nr = QRectF(x0 + 4 if left else x0 + bw / 2, cy - ph, bw / 2 - 8, ph * 2)
            p.drawText(nr, (Qt.AlignmentFlag.AlignLeft if left else Qt.AlignmentFlag.AlignRight)
                       | Qt.AlignmentFlag.AlignVCenter, name)
            if text and text != name:
                p.setPen(QColor("#0f172a"))
                p.setFont(self._font(fpx))
                tw = x0 - pl - 6
                tr = QRectF(2, cy - ph, tw - 2, ph * 2) if left else QRectF(x0 + bw + pl + 6, cy - ph, tw - 2, ph * 2)
                fm = QFontMetricsF(p.font())
                el = fm.elidedText(text, Qt.TextElideMode.ElideRight, tr.width())
                p.drawText(tr, (Qt.AlignmentFlag.AlignRight if left else Qt.AlignmentFlag.AlignLeft)
                           | Qt.AlignmentFlag.AlignVCenter, el)

    def _paint_qfp(self, p: QPainter, pins: list[str], claims: dict, W: int, H: int) -> None:
        side = len(pins) // 4
        margin = 92.0
        S = max(120.0, min(W, H) - 2 * margin)
        x0 = (W - S) / 2
        y0 = 4 + (H - S) / 2
        p.setPen(QPen(QColor("#1e293b"), 1.5))
        p.setBrush(QColor("#1f2937"))
        p.drawRect(QRectF(x0, y0, S, S))
        p.setBrush(QColor("#f8fafc"))
        p.drawEllipse(QPointF(x0 + 14, y0 + 14), 5, 5)
        p.setPen(QColor("#e2e8f0"))
        p.setFont(self._font(min(16, S / 10), True))
        p.drawText(QRectF(x0, y0, S, S), Qt.AlignmentFlag.AlignCenter, self.cfg["device"] + "\n" + self.cfg["package"])
        pitch = S / (side + 1)
        pl, pw = 16.0, pitch * 0.6
        fpx = min(11.0, pitch * 0.55)
        for i, name in enumerate(pins):
            s, k = divmod(i, side)
            t = pitch * (k + 1)
            if s == 0:      # left, top -> bottom
                r = QRectF(x0 - pl, y0 + t - pw / 2, pl, pw)
                tr = QRectF(0, r.top() - 4, x0 - pl - 3, pw + 8)
                al, rot = Qt.AlignmentFlag.AlignRight, 0
            elif s == 1:    # bottom, left -> right
                r = QRectF(x0 + t - pw / 2, y0 + S, pw, pl)
                tr = None
                al, rot = Qt.AlignmentFlag.AlignLeft, 90
            elif s == 2:    # right, bottom -> top
                r = QRectF(x0 + S, y0 + S - t - pw / 2, pl, pw)
                tr = QRectF(x0 + S + pl + 3, r.top() - 4, W - (x0 + S + pl + 3), pw + 8)
                al, rot = Qt.AlignmentFlag.AlignLeft, 0
            else:           # top, right -> left
                r = QRectF(x0 + S - t - pw / 2, y0 - pl, pw, pl)
                tr = None
                al, rot = Qt.AlignmentFlag.AlignLeft, -90
            color, text = self._pin_state(name, claims)
            self._draw_pin(p, r, i, name, color)
            label = name + (f"  {text}" if text and text != name else "")
            p.setFont(self._font(fpx))
            p.setPen(QColor("#0f172a"))
            fm = QFontMetricsF(p.font())
            if rot == 0:
                el = fm.elidedText(label, Qt.TextElideMode.ElideRight, tr.width())
                p.drawText(tr, al | Qt.AlignmentFlag.AlignVCenter, el)
            else:
                avail = (H - (y0 + S + pl)) - 4 if rot == 90 else (y0 - pl) - 2
                el = fm.elidedText(label, Qt.TextElideMode.ElideRight, max(10.0, avail))
                p.save()
                if rot == 90:
                    p.translate(r.center().x() - fm.height() / 2 + fm.ascent() - 2, r.bottom() + 3)
                else:
                    p.translate(r.center().x() + fm.height() / 2 - fm.descent(), r.top() - 3)
                p.rotate(rot)
                p.drawText(QPointF(0, 0), el)
                p.restore()

    def _paint_legend(self, p: QPainter) -> None:
        p.setFont(self._font(11))
        x, y = 6.0, self.height() - 16.0
        fm = QFontMetricsF(p.font())
        for key, txt in LEGEND:
            p.setPen(QColor("#334155"))
            p.setBrush(QColor(COLORS[key]))
            p.drawRect(QRectF(x, y + 2, 10, 10))
            p.drawText(QPointF(x + 13, y + 11), _(txt))
            x += 13 + fm.horizontalAdvance(_(txt)) + 10

    # ------------------------------------------------------------------ mouse
    def _at(self, pos) -> tuple[str, int] | None:
        for r, name, idx in self._hit:
            if r.adjusted(-3, -3, 3, 3).contains(QPointF(pos)):
                return name, idx
        return None

    def mouseMoveEvent(self, ev) -> None:
        hit = self._at(ev.position())
        idx = hit[1] if hit else -1
        if idx != self._hover:
            self._hover = idx
            self.update()
        if hit and self.cfg:
            name = hit[0]
            alt = DEVICES[self.cfg["device"]]["alt"].get(name, [])
            tip = "<b>" + _(f"Chân {idx + 1}: {name}") + "</b>"
            if alt:
                tip += "<br>" + " / ".join(alt)
            if name in self.cfg["pins"]:
                d, port, note = effective_pin(self.cfg, name)
                tip += f"<br>DDR={d} PORT={port}" + (f" ({_(note)})" if note else "")
                tip += "<br><i>" + _("Click để chọn chức năng") + "</i>"
            QToolTip.showText(ev.globalPosition().toPoint(), tip, self)
        else:
            QToolTip.hideText()

    def leaveEvent(self, _ev) -> None:
        self._hover = -1
        self.update()

    def mousePressEvent(self, ev) -> None:
        hit = self._at(ev.position())
        if hit and self.cfg and hit[0] in self.cfg["pins"]:
            self.pinClicked.emit(hit[0], ev.globalPosition().toPoint())

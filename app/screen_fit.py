"""Size windows so they fit small screens (minimum supported: 1024x768)."""

from __future__ import annotations

from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget


def fit_resize(win: QWidget, w: int, h: int, margin: int = 40) -> None:
    """resize(w, h) but never larger than the screen's available area (minus title bar / taskbar)."""
    scr = win.screen() if win.screen() is not None else QGuiApplication.primaryScreen()
    if scr is not None:
        ag = scr.availableGeometry()
        w = min(w, max(320, ag.width() - margin))
        h = min(h, max(240, ag.height() - margin))
    win.resize(w, h)

"""AVR CodeWizard – code generator for ATmega328P / ATtiny85 (CodeWizard / CubeMX style, AVR-GCC)."""

from __future__ import annotations

import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow


def resource(*parts: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("AVR CodeWizard")
    app.setStyle("Fusion")
    icon = resource("assets", "app.ico")
    if os.path.exists(icon):
        app.setWindowIcon(QIcon(icon))
    w = MainWindow()
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        w.load_file(sys.argv[1])
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

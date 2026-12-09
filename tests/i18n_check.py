"""English UI check: build the window in English for many random configurations and report every
visible text (widgets, menus, warnings, fuse report, generated code comments) that is still Vietnamese.

    python tests/i18n_check.py [n_random_configs]
"""
from __future__ import annotations

import os
import random
import re
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import (  # noqa: E402
    QAbstractButton, QApplication, QComboBox, QGroupBox, QLabel, QLineEdit, QListWidget, QTableWidget, QTabWidget,
)

from app import codegen, i18n, pin_actions  # noqa: E402
from app.codegen import fuse_report, generate_files  # noqa: E402
from app.devices import DEVICES  # noqa: E402
from app.i18n import _  # noqa: E402
from app.model import default_config, pin_claims, warnings  # noqa: E402
from regress import rand_cfg  # noqa: E402

VI = re.compile(r"[àáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]", re.I)
VI_ASCII = re.compile(r"\b(Theo|Ghi|vd|Xong|cho|khi|khop|moi|buoc|giai|nap|ngoai|thach|cua|duoc)\b")


def is_vi(t: str) -> bool:
    return bool(VI.search(t) or VI_ASCII.search(t))


def widget_texts(w) -> list[str]:
    out = [w.windowTitle()]
    for c in w.findChildren(QLabel):
        out.append(c.text())
    for c in w.findChildren(QAbstractButton):
        out.append(c.text())
    for c in w.findChildren(QGroupBox):
        out.append(c.title())
    for c in w.findChildren(QComboBox):
        out += [c.itemText(i) for i in range(c.count())]
    for c in w.findChildren(QListWidget):
        out += [c.item(i).text() for i in range(c.count())]
    for c in w.findChildren(QTabWidget):
        out += [c.tabText(i) for i in range(c.count())]
    for c in w.findChildren(QTableWidget):
        out += [c.horizontalHeaderItem(i).text() for i in range(c.columnCount()) if c.horizontalHeaderItem(i)]
    for c in w.findChildren(QLineEdit):
        out.append(c.placeholderText())
    for c in w.findChildren(object):
        if hasattr(c, "toolTip"):
            try:
                out.append(c.toolTip())
            except TypeError:
                pass
    for a in w.findChildren(__import__("PySide6.QtGui", fromlist=["QAction"]).QAction):
        out.append(a.text())
    return out


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    app = QApplication.instance() or QApplication([])
    i18n.set_lang("en")
    from app.main_window import MainWindow
    raw_a = codegen._a
    codegen._a = lambda s: s          # keep accents so untranslated comments are visible
    rng = random.Random(7)
    missing: dict[str, str] = {}

    def check(where: str, texts) -> None:
        for t in texts:
            for line in str(t).split("\n"):
                if line and is_vi(line) and line not in missing and line != 'Tiếng Việt':
                    missing[line] = where

    w = MainWindow("en")
    w._switching = True
    for device in DEVICES:
        cfgs = [default_config(device)] + [rand_cfg(rng, device) for _i in range(n)]
        for i, c in enumerate(cfgs):
            for target in ("gcc", "arduino"):
                c["output"]["target"] = target
                c["output"]["split"] = bool(i % 2)
                w.cfg = c
                if i == 0:
                    w._load_pages()
                w.regenerate()
                app.processEvents()
                check("window", widget_texts(w))
                check("warnings", [_(x) for x in warnings(c)])
                check("fuse", [_(fuse_report(c))])
                for name, text in generate_files(c).items():
                    check("code " + name, [ln for ln in text.split("\n") if "/*" in ln or "//" in ln])
                for pin in c["pins"]:
                    check("pin menu", [_(a[0]) for a in pin_actions.actions_for(c, pin)])
                check("claims", [_(f) for cl in pin_claims(c).values() for f, _k in cl])
                st = w.chip
                check("chip", [st._pin_state(p, pin_claims(c))[1] for p in c["pins"]])
    codegen._a = raw_a
    if missing:
        print(f"{len(missing)} untranslated texts:")
        for t, where in sorted(missing.items(), key=lambda x: x[1]):
            print(f"  [{where}] {t!r}")
        return 1
    print("English UI: no Vietnamese text found")
    return 0


if __name__ == "__main__":
    sys.exit(main())

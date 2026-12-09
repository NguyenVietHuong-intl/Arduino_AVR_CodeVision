"""Main window: page navigator, configuration pages, chip view, live code preview, build/flash."""

from __future__ import annotations

import json
import os
import tempfile

from PySide6.QtCore import QProcess, QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QFont, QGuiApplication, QKeySequence
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout, QInputDialog,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMenu, QMessageBox, QPlainTextEdit,
    QPushButton, QScrollArea, QSplitter, QStackedWidget, QTabWidget, QToolBar, QVBoxLayout, QWidget,
)

from . import pin_actions
from .chip_view import ChipView
from .codegen import fuse_report, generate_files, makefile, merge_project, sketch_name
from .devices import DEVICES, PERIPH_TITLES
from .i18n import LANGS, _, set_lang
from . import i18n
from .model import PIN_MODES, default_config, f_cpu, fmt_hz, fuses, upgrade_config, warnings
from .pages import FormPage, PortsPage, page_order, specs
from .screen_fit import fit_resize
from .syntax import CSyntaxHighlighter
from .toolchain import (
    PROGRAMMERS, arduino_compile, arduino_upload, build_commands, find_tool, flash_command, fuse_command,
)

APP = "AVR CodeWizard"
_WINDOWS: list = []   # keeps windows re-created by a language switch alive
EXT = ".avrw"


class SaveDialog(QDialog):
    """CubeMX-like: Project Name + Location -> <Location>/<Name>/<Name>.avrw"""

    def __init__(self, parent, name: str, location: str) -> None:
        super().__init__(parent)
        self.setWindowTitle(_("Lưu project"))
        lay = QFormLayout(self)
        self.name = QLineEdit(name or "avr_project")
        self.loc = QLineEdit(location or os.path.expanduser("~"))
        b = QPushButton("…")
        b.setFixedWidth(30)
        b.clicked.connect(self._browse)
        row = QHBoxLayout()
        row.addWidget(self.loc, 1)
        row.addWidget(b)
        lay.addRow("Project Name", self.name)
        lay.addRow("Location", row)
        self.hint = QLabel()
        self.hint.setStyleSheet("color:#64748b;")
        lay.addRow(self.hint)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addRow(bb)
        self.name.textChanged.connect(self._upd)
        self.loc.textChanged.connect(self._upd)
        self._upd()
        self.resize(520, 150)

    def _browse(self) -> None:
        d = QFileDialog.getExistingDirectory(self, _("Chọn thư mục"), self.loc.text())
        if d:
            self.loc.setText(d)

    def _upd(self) -> None:
        self.hint.setText(_("Sẽ tạo: " + os.path.join(self.loc.text(), self.name.text(), self.name.text() + EXT)
                            + "\n+ file code (main.c/Makefile hoặc sketch .ino)"))

    def path(self) -> str:
        n = self.name.text().strip()
        return os.path.join(self.loc.text().strip(), n, n + EXT)


class MainWindow(QMainWindow):
    def __init__(self, lang: str | None = None) -> None:
        super().__init__()
        self.settings = QSettings("AVRCodeWizard", "AVRCodeWizard")
        set_lang(lang or str(self.settings.value("lang", "vi")))
        self._switching = False
        self.cfg = default_config(self.settings.value("last_device", "ATmega328P"))
        self.path: str | None = None
        self.dirty = False
        self.proc: QProcess | None = None
        self.queue: list[list[str]] = []
        self.pages: dict[str, QWidget] = {}
        self._regen = QTimer(self, singleShot=True, interval=120)
        self._regen.timeout.connect(self.regenerate)

        self._build_ui()
        self._load_pages()
        fit_resize(self, 1360, 860)
        self.regenerate()
        self._title()

    # ================================================================== UI
    def _build_ui(self) -> None:
        tb = QToolBar("File")
        tb.setMovable(False)
        self.addToolBar(tb)
        for text, key, slot in (("Mới", QKeySequence.StandardKey.New, self.new_project),
                                ("Mở…", QKeySequence.StandardKey.Open, self.open_project),
                                ("Lưu", QKeySequence.StandardKey.Save, self.save_project),
                                ("Lưu thành…", QKeySequence.StandardKey.SaveAs, self.save_as)):
            a = QAction(_(text), self)
            a.setShortcut(key)
            a.triggered.connect(slot)
            tb.addAction(a)
        tb.addSeparator()
        tb.addWidget(QLabel(" Chip: "))
        self.dev_combo = QComboBox()
        self.dev_combo.addItems(list(DEVICES))
        self.dev_combo.currentTextChanged.connect(self.change_device)
        tb.addWidget(self.dev_combo)
        tb.addWidget(QLabel(_(" Gói: ")))
        self.pkg_combo = QComboBox()
        self.pkg_combo.currentTextChanged.connect(self._change_pkg)
        tb.addWidget(self.pkg_combo)
        tb.addSeparator()
        tb.addWidget(QLabel(_(" Ngôn ngữ: ")))
        self.lang_combo = QComboBox()
        for v, t in LANGS:
            self.lang_combo.addItem(t, v)
        self.lang_combo.setCurrentIndex(max(0, self.lang_combo.findData(i18n.LANG)))
        self.lang_combo.currentIndexChanged.connect(lambda _i: self.switch_language(self.lang_combo.currentData()))
        tb.addWidget(self.lang_combo)

        self.addToolBarBreak()
        tb2 = QToolBar("Build")
        tb2.setMovable(False)
        self.addToolBar(tb2)
        a = QAction("Build (F7)", self)
        a.setShortcut("F7")
        a.triggered.connect(self.build)
        tb2.addAction(a)
        a = QAction(_("Nạp flash (F8)"), self)
        a.setShortcut("F8")
        a.triggered.connect(self.flash)
        tb2.addAction(a)
        a = QAction(_("Ghi fuse…"), self)
        a.triggered.connect(self.write_fuses)
        tb2.addAction(a)
        tb2.addSeparator()
        tb2.addWidget(QLabel(_(" Mạch nạp: ")))
        self.prog_combo = QComboBox()
        for v, t in PROGRAMMERS:
            self.prog_combo.addItem(t, v)
        i = self.prog_combo.findData(self.settings.value("programmer", "usbasp"))
        self.prog_combo.setCurrentIndex(max(0, i))
        self.prog_combo.currentIndexChanged.connect(self._prog_changed)
        tb2.addWidget(self.prog_combo)
        tb2.addWidget(QLabel(_(" Cổng: ")))
        self.port_edit = QLineEdit(self.settings.value("port", ""))
        self.port_edit.setPlaceholderText("COM3 / usb")
        self.port_edit.setFixedWidth(80)
        self.port_edit.editingFinished.connect(self._prog_changed)
        tb2.addWidget(self.port_edit)
        a = QAction("Copy code", self)
        a.triggered.connect(self.copy_code)
        tb2.addSeparator()
        tb2.addAction(a)

        # ---- left: navigator + pages
        self.nav = QListWidget()
        self.nav.setFixedWidth(150)
        self.nav.currentRowChanged.connect(self._nav_changed)
        self.stack = QStackedWidget()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.stack)
        scroll.setMinimumWidth(330)
        self.scroll = scroll
        left = QWidget()
        hl = QHBoxLayout(left)
        hl.setContentsMargins(0, 0, 0, 0)
        hl.setSpacing(2)
        hl.addWidget(self.nav)
        hl.addWidget(scroll, 1)

        # ---- right: chip + code tabs
        self.chip = ChipView()
        self.chip.pinClicked.connect(self.pin_menu)
        self.tabs = QTabWidget()
        mono = QFont("Consolas")
        mono.setPointSize(10)
        self.code = self._code_edit(mono, dark=True)
        CSyntaxHighlighter(self.code.document(), dark=True)
        self.files: dict[str, str] = {}
        self.file_combo = QComboBox()
        self.file_combo.currentTextChanged.connect(self._show_file)
        code_page = QWidget()
        cl = QVBoxLayout(code_page)
        cl.setContentsMargins(0, 2, 0, 0)
        cl.setSpacing(2)
        row = QHBoxLayout()
        row.addWidget(QLabel(" File: "))
        row.addWidget(self.file_combo, 1)
        cl.addLayout(row)
        cl.addWidget(self.code, 1)
        self.code_page = code_page
        self.fuse_view = self._code_edit(mono)
        self.make_view = self._code_edit(mono)
        self.warn_view = self._code_edit(mono)
        self.out_view = self._code_edit(mono)
        self.tabs.addTab(self.code_page, "Code")
        self.tabs.addTab(self.fuse_view, "Fuse")
        self.tabs.addTab(self.make_view, "Makefile")
        self.tabs.addTab(self.warn_view, _("Cảnh báo"))
        self.tabs.addTab(self.out_view, "Output")
        right = QSplitter(Qt.Orientation.Vertical)
        right.addWidget(self.chip)
        right.addWidget(self.tabs)
        right.setStretchFactor(0, 2)
        right.setStretchFactor(1, 3)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([540, 800])
        self.setCentralWidget(split)
        self.status = QLabel()
        self.statusBar().addWidget(self.status, 1)

    def _code_edit(self, font: QFont, dark: bool = False) -> QPlainTextEdit:
        e = QPlainTextEdit()
        e.setReadOnly(True)
        e.setFont(font)
        e.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        if dark:
            e.setStyleSheet("QPlainTextEdit{background:#0f172a; color:#e2e8f0;}")
        return e

    def _load_pages(self) -> None:
        """(Re)build navigator + pages for the current device."""
        self.dev_combo.blockSignals(True)
        self.dev_combo.setCurrentText(self.cfg["device"])
        self.dev_combo.blockSignals(False)
        self.pkg_combo.blockSignals(True)
        self.pkg_combo.clear()
        self.pkg_combo.addItems(list(DEVICES[self.cfg["device"]]["packages"]))
        self.pkg_combo.setCurrentText(self.cfg["package"])
        self.pkg_combo.blockSignals(False)
        cur = self.nav.currentRow()
        self.nav.blockSignals(True)
        self.nav.clear()
        while self.stack.count():
            w = self.stack.widget(0)
            self.stack.removeWidget(w)
            w.deleteLater()
        self.pages.clear()
        sp = specs(self.cfg["device"])
        for key in page_order(self.cfg["device"]):
            if key == "ports":
                pg = PortsPage(lambda: self.cfg)
            else:
                pg = FormPage(PERIPH_TITLES[key], sp[key], lambda: self.cfg)
            pg.changed.connect(self.on_changed)
            self.pages[key] = pg
            self.stack.addWidget(pg)
            self.nav.addItem(QListWidgetItem(_(PERIPH_TITLES[key])))
        self.nav.blockSignals(False)
        self.nav.setCurrentRow(cur if 0 <= cur < self.nav.count() else 0)

    def _nav_changed(self, row: int) -> None:
        if row >= 0:
            self.stack.setCurrentIndex(row)
            self.scroll.verticalScrollBar().setValue(0)

    # ================================================================== state
    def on_changed(self) -> None:
        self.dirty = True
        self._title()
        self._regen.start()

    def refresh_pages(self) -> None:
        for pg in self.pages.values():
            pg.refresh()

    def regenerate(self) -> None:
        self.refresh_pages()
        self.chip.set_config(self.cfg)
        try:
            self.files = generate_files(self.cfg, self._sketch())
        except Exception as e:  # noqa: BLE001 - show, don't crash
            self.files = {"main.c": _(f"/* Lỗi sinh code: {e!r} */")}
        cur = self.file_combo.currentText()
        self.file_combo.blockSignals(True)
        self.file_combo.clear()
        self.file_combo.addItems(list(self.files))
        self.file_combo.setCurrentText(cur if cur in self.files else next(iter(self.files)))
        self.file_combo.blockSignals(False)
        self._show_file(self.file_combo.currentText(), keep_scroll=True)
        prog, port = self.prog_combo.currentData(), self.port_edit.text().strip()
        self.fuse_view.setPlainText(_(fuse_report(self.cfg, prog, port)))
        ino = self.cfg["output"]["target"] == "arduino"
        self.make_view.setPlainText(
            _("# Sketch Arduino: build bằng Arduino IDE hoặc arduino-cli") + "\n"
            f"arduino-cli compile --fqbn {self.cfg['output']['fqbn']} {self._sketch()}\n"
            f"arduino-cli upload  --fqbn {self.cfg['output']['fqbn']} -p {port or 'COM3'} {self._sketch()}\n"
            if ino else makefile(self.cfg, prog, port, [n for n in self.files if n.endswith(".c")]))
        self.tabs.setTabText(2, "arduino-cli" if ino else "Makefile")
        w = warnings(self.cfg)
        self.warn_view.setPlainText("\n".join("• " + _(x) for x in w) if w else _("Không có cảnh báo."))
        self.tabs.setTabText(3, _(f"Cảnh báo ({len(w)})") if w else _("Cảnh báo"))
        fz = fuses(self.cfg)
        self.status.setText(
            f"{self.cfg['device']} · F_CPU = {fmt_hz(f_cpu(self.cfg))} · "
            f"Fuse L=0x{fz['low']:02X} H=0x{fz['high']:02X} E=0x{fz['ext']:02X}"
            + (_(f" · ⚠ {len(w)} cảnh báo") if w else ""))

    def _title(self) -> None:
        name = os.path.basename(self.path) if self.path else _("Chưa lưu")
        self.setWindowTitle(f"{'*' if self.dirty else ''}{name} – {APP}")

    # ================================================================== toolbar handlers
    def change_device(self, device: str) -> None:
        if device == self.cfg["device"]:
            return
        if QMessageBox.question(self, APP, _(f"Đổi sang {device}? Cấu hình hiện tại sẽ được đặt lại.")) != \
                QMessageBox.StandardButton.Yes:
            self.dev_combo.blockSignals(True)
            self.dev_combo.setCurrentText(self.cfg["device"])
            self.dev_combo.blockSignals(False)
            return
        keep = self.cfg["project"]
        self.cfg = default_config(device)
        self.cfg["project"] = keep
        self.settings.setValue("last_device", device)
        self._load_pages()
        self.on_changed()

    def _change_pkg(self, pkg: str) -> None:
        if pkg and pkg != self.cfg["package"]:
            self.cfg["package"] = pkg
            self.on_changed()

    def _prog_changed(self, *_a) -> None:
        self.settings.setValue("programmer", self.prog_combo.currentData())
        self.settings.setValue("port", self.port_edit.text().strip())
        self._regen.start()

    def _sketch(self) -> str:
        """Sketch / folder name: the saved project's folder, else the project name."""
        if self.path:
            return os.path.basename(os.path.dirname(self.path))
        return sketch_name(self.cfg)

    def _show_file(self, name: str, keep_scroll: bool = False) -> None:
        if name not in self.files:
            return
        sb = self.code.verticalScrollBar().value()
        self.code.setPlainText(self.files[name])
        self.code.verticalScrollBar().setValue(sb if keep_scroll else 0)

    def copy_code(self) -> None:
        w = self.tabs.currentWidget()
        if w is self.code_page:
            w = self.code
        if isinstance(w, QPlainTextEdit):
            QGuiApplication.clipboard().setText(w.toPlainText())
            self.statusBar().showMessage(_("Đã copy."), 2000)

    # ================================================================== pin menu
    def pin_menu(self, pin: str, gpos) -> None:
        m = QMenu(self)
        m.addSection(pin)
        cur = self.cfg["pins"][pin]["mode"]
        for v, t in PIN_MODES:
            a = m.addAction(("● " if v == cur else "    ") + "GPIO " + _(t))
            a.triggered.connect(lambda _=False, v=v: self._pin_mode(pin, v))
        acts = pin_actions.actions_for(self.cfg, pin)
        if acts:
            m.addSeparator()
            for name, on, fn in acts:
                a = m.addAction(_(name))
                a.setCheckable(True)
                a.setChecked(on)
                a.triggered.connect(lambda checked, fn=fn: self._pin_func(fn, checked))
        m.addSeparator()
        a = m.addAction(_("Đặt label…"))
        a.triggered.connect(lambda: self._pin_label(pin))
        a = m.addAction(_("Reset chân (Input, không label)"))
        a.triggered.connect(lambda: self._pin_reset(pin))
        m.exec(gpos)

    def _pin_mode(self, pin: str, mode: str) -> None:
        self.cfg["pins"][pin]["mode"] = mode
        self.on_changed()

    def _pin_func(self, fn, on: bool) -> None:
        fn(self.cfg, on)
        self.on_changed()

    def _pin_label(self, pin: str) -> None:
        t, ok = QInputDialog.getText(self, "Label", _(f"Label cho {pin} (tên C, vd LED):"),
                                     text=self.cfg["pins"][pin]["label"])
        if ok:
            self.cfg["pins"][pin]["label"] = t.strip()
            self.on_changed()

    def _pin_reset(self, pin: str) -> None:
        self.cfg["pins"][pin].update(mode="in", label="", pcint=False)
        self.on_changed()

    # ================================================================== files
    def _ask_discard(self) -> bool:
        if not self.dirty:
            return True
        r = QMessageBox.question(self, APP, _("Project có thay đổi chưa lưu. Lưu trước?"),
                                 QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard
                                 | QMessageBox.StandardButton.Cancel)
        if r == QMessageBox.StandardButton.Save:
            return self.save_project()
        return r == QMessageBox.StandardButton.Discard

    def new_project(self) -> None:
        if not self._ask_discard():
            return
        dev, ok = QInputDialog.getItem(self, _("Project mới"), "Chip:", list(DEVICES),
                                       list(DEVICES).index(self.cfg["device"]), False)
        if not ok:
            return
        self.cfg = default_config(dev)
        self.path = None
        self.dirty = False
        self._load_pages()
        self.regenerate()
        self._title()

    def open_project(self) -> None:
        if not self._ask_discard():
            return
        fn, _f = QFileDialog.getOpenFileName(self, _("Mở project"), self.settings.value("last_dir", ""),
                                            f"AVR CodeWizard (*{EXT});;JSON (*.json)")
        if fn:
            self.load_file(fn)

    def load_file(self, fn: str) -> None:
        try:
            with open(fn, encoding="utf-8") as f:
                self.cfg = upgrade_config(json.load(f))
        except Exception as e:  # noqa: BLE001
            QMessageBox.critical(self, APP, _(f"Không đọc được {fn}:\n{e}"))
            return
        self.path = fn
        self.dirty = False
        self.settings.setValue("last_dir", os.path.dirname(os.path.dirname(fn)))
        self._load_pages()
        self.regenerate()
        self._title()

    def save_as(self) -> bool:
        name = self.cfg["project"]["name"] or (os.path.splitext(os.path.basename(self.path))[0] if self.path else "")
        loc = os.path.dirname(os.path.dirname(self.path)) if self.path else self.settings.value("last_dir", "")
        dlg = SaveDialog(self, name, loc)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return False
        p = dlg.path()
        if not dlg.name.text().strip():
            return False
        self.path = p
        if not self.cfg["project"]["name"]:
            self.cfg["project"]["name"] = dlg.name.text().strip()
        self.settings.setValue("last_dir", dlg.loc.text().strip())
        return self.save_project()

    def save_project(self) -> bool:
        if not self.path:
            return self.save_as()
        folder = os.path.dirname(self.path)
        try:
            os.makedirs(folder, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.cfg, f, indent=2, ensure_ascii=False)
            self._write_sources(folder)
        except OSError as e:
            QMessageBox.critical(self, APP, _(f"Lỗi ghi file:\n{e}"))
            return False
        self.dirty = False
        self._title()
        self.regenerate()
        self.statusBar().showMessage(_(f"Đã lưu {self.path} (giữ nguyên USER CODE)"), 4000)
        return True

    def _write_sources(self, folder: str) -> list[str]:
        """Write the generated files into folder, keeping USER CODE. Returns the file names."""
        new = generate_files(self.cfg, os.path.basename(folder))
        old: dict[str, str] = {}
        for fn in os.listdir(folder):
            p = os.path.join(folder, fn)
            if os.path.isfile(p) and fn.endswith((".c", ".h", ".ino")):
                with open(p, encoding="utf-8", errors="replace") as f:
                    t = f.read()
                if "Generated by AVR CodeWizard" in t:
                    old[fn] = t
        merged = merge_project(new, old)
        for fn, text in merged.items():
            with open(os.path.join(folder, fn), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        # generated files that are no longer part of the output (e.g. main.c after switching to .ino)
        # would break the build (Arduino compiles every .c in the sketch folder): move them to _old/
        stale = [fn for fn in old if fn not in merged]
        if stale:
            bak = os.path.join(folder, "_old")
            os.makedirs(bak, exist_ok=True)
            for fn in stale:
                os.replace(os.path.join(folder, fn), os.path.join(bak, fn))
        mk = os.path.join(folder, "Makefile")
        if self.cfg["output"]["target"] == "gcc":
            with open(mk, "w", encoding="utf-8", newline="\n") as f:
                f.write(makefile(self.cfg, self.prog_combo.currentData(), self.port_edit.text().strip(),
                                 [n for n in merged if n.endswith(".c")]))
        elif os.path.exists(mk):
            os.makedirs(os.path.join(folder, "_old"), exist_ok=True)
            os.replace(mk, os.path.join(folder, "_old", "Makefile"))
        return list(merged)

    def switch_language(self, lang: str) -> None:
        """Rebuild the window in the other language; the open project (saved or not) is kept."""
        if lang == i18n.LANG:
            return
        self.settings.setValue("lang", lang)
        w = MainWindow(lang)
        w.cfg, w.path, w.dirty = self.cfg, self.path, self.dirty
        w._load_pages()
        w.nav.setCurrentRow(self.nav.currentRow())
        w.regenerate()
        w._title()
        w.setGeometry(self.geometry())
        if self.isMaximized():
            w.showMaximized()
        else:
            w.show()
        _WINDOWS.append(w)
        self._switching = True
        self.close()

    def closeEvent(self, ev) -> None:
        if self._switching:
            ev.accept()
            if self in _WINDOWS:
                _WINDOWS.remove(self)
            return
        if self._ask_discard():
            ev.accept()
        else:
            ev.ignore()

    # ================================================================== build / flash
    def _build_dir(self) -> tuple[str, list[str], str] | None:
        """Return (source folder, file names, output dir). Saved project: save, then build its files."""
        if self.path:
            if not self.save_project():
                return None
            folder = os.path.dirname(self.path)
            names = list(generate_files(self.cfg, os.path.basename(folder)))
        else:
            folder = os.path.join(tempfile.gettempdir(), "avr_codewizard", self._sketch())
            os.makedirs(folder, exist_ok=True)
            for fn in os.listdir(folder):
                if os.path.isfile(os.path.join(folder, fn)):
                    os.remove(os.path.join(folder, fn))
            names = []
            for fn, text in generate_files(self.cfg, self._sketch()).items():
                with open(os.path.join(folder, fn), "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                names.append(fn)
        out = os.path.join(folder, "build")
        os.makedirs(out, exist_ok=True)
        return folder, names, out

    def _run(self, cmds: list[list[str]], title: str) -> None:
        if self.proc is not None:
            QMessageBox.information(self, APP, _("Đang chạy lệnh khác, hãy đợi."))
            return
        self.tabs.setCurrentWidget(self.out_view)
        self.out_view.setPlainText(f"=== {title} ===\n")
        self.queue = list(cmds)
        self._next()

    def _next(self) -> None:
        if not self.queue:
            self.out_view.appendPlainText(_("\n✔ Xong."))
            self.proc = None
            return
        cmd = self.queue.pop(0)
        self.out_view.appendPlainText("> " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.proc.readyReadStandardOutput.connect(
            lambda: self.out_view.appendPlainText(
                bytes(self.proc.readAllStandardOutput()).decode(errors="replace").rstrip()))
        self.proc.finished.connect(self._done)
        self.proc.errorOccurred.connect(lambda e: self.out_view.appendPlainText(_(f"Lỗi chạy lệnh: {e}")))
        self.proc.start(cmd[0], cmd[1:])

    def _done(self, code: int, _status) -> None:
        if code != 0:
            self.out_view.appendPlainText(_(f"\n✘ Lỗi (exit code {code})."))
            self.queue.clear()
            self.proc = None
            return
        self._next()

    def _build_cmds(self) -> tuple[list[list[str]], str] | None:
        d = self._build_dir()
        if not d:
            return None
        folder, names, out = d
        if self.cfg["output"]["target"] == "arduino":
            cmd = arduino_compile(self.cfg, folder, out)
            if isinstance(cmd, str):
                QMessageBox.warning(self, APP, _(cmd))
                return None
            return [cmd], out
        cmds = build_commands(self.cfg, [os.path.join(folder, n) for n in names if n.endswith(".c")], out)
        if isinstance(cmds, str):
            QMessageBox.warning(self, APP, _(cmds))
            return None
        return cmds, os.path.join(out, "main.hex")

    def build(self) -> None:
        r = self._build_cmds()
        if r:
            self._run(r[0], f"Build {self.cfg['device']} @ {fmt_hz(f_cpu(self.cfg))}")

    def flash(self) -> None:
        r = self._build_cmds()
        if not r:
            return
        cmds, hexf = r
        if self.cfg["output"]["target"] == "arduino":
            outdir = hexf   # for Arduino this is the build folder (<sketch>/build)
            up = arduino_upload(self.cfg, os.path.dirname(outdir), outdir, self.prog_combo.currentData(),
                                self.port_edit.text().strip())
            if isinstance(up, str):
                QMessageBox.warning(self, APP, _(up))
                return
            self._run(cmds + [up], "Build + upload (arduino-cli)")
            return
        fl = flash_command(self.cfg, self.prog_combo.currentData(), self.port_edit.text().strip(), hexf,
                           "19200" if self.prog_combo.currentData() == "stk500v1" else "")
        if isinstance(fl, str):
            QMessageBox.warning(self, APP, _(fl))
            return
        self._run(cmds + [fl], _("Build + nạp flash"))

    def write_fuses(self) -> None:
        fz = fuses(self.cfg)
        warn = [w for w in warnings(self.cfg) if "RSTDISBL" in w or "SPIEN" in w or "DWEN" in w]
        msg = (f"Ghi fuse cho {self.cfg['device']}:\n\n  Low = 0x{fz['low']:02X}\n  High = 0x{fz['high']:02X}\n"
               f"  Ext = 0x{fz['ext']:02X}\n\nF_CPU sau khi ghi: {fmt_hz(f_cpu(self.cfg))}\n")
        if self.cfg["clock"]["source"] in ("xtal", "xtal_fs", "lfxtal", "ext"):
            msg += "\nChip sẽ cần thạch anh / clock ngoài để chạy và để nạp lại!\n"
        if warn:
            msg += "\n⚠ " + "\n⚠ ".join(warn) + "\n"
        if self.prog_combo.currentData() == "arduino":
            QMessageBox.warning(self, APP, _("Bootloader Arduino không ghi được fuse – cần mạch nạp ISP."))
            return
        if QMessageBox.warning(self, _("Ghi fuse"), _(msg + "\nTiếp tục?"),
                               QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                               QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        cmd = fuse_command(self.cfg, self.prog_combo.currentData(), self.port_edit.text().strip(),
                           "19200" if self.prog_combo.currentData() == "stk500v1" else "")
        if isinstance(cmd, str):
            QMessageBox.warning(self, APP, _(cmd))
            return
        self._run([cmd], _("Ghi fuse"))

    def toolchain_status(self) -> str:
        g, d = find_tool("avr-gcc"), find_tool("avrdude")
        return f"avr-gcc: {g or _('không thấy')} | avrdude: {d or _('không thấy')}"

"""Configuration pages (CodeWizard-style forms), generated from small declarative specs."""

from __future__ import annotations

from typing import Any, Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QPushButton, QSpinBox, QTableWidget, QVBoxLayout, QWidget, QAbstractItemView,
)

from .devices import (
    ARDUINO_BOARDS, ADC_PRESC, COM_OPTS, CS_STD, CS_T2, DEVICES, PERIPH_TITLES, WDT_TIMEOUTS, WGM_8BIT, WGM_T1,
)
from .i18n import _
from .model import (
    PIN_MODES, SPI_DIVS, adc_div, f_cpu, fmt_hz, fuses, pin_claims, t1_info, t8_info, twi_bitrate, ubrr,
)

Cond = Callable[[dict], bool]


# ============================================================================ field spec
class F:
    """One form row."""

    def __init__(self, kind: str, path: tuple | None = None, label: str = "", opts: Any = None,
                 lo: int = 0, hi: int = 255, hexa: bool = False, show: Cond | None = None,
                 tip: str = "", func: Callable | None = None, suffix: str = "") -> None:
        self.kind, self.path, self.label, self.opts = kind, path, label, opts
        self.lo, self.hi, self.hexa, self.show, self.tip, self.func = lo, hi, hexa, show, tip, func
        self.suffix = suffix


def _get(cfg: dict, path: tuple):
    if path == ("_pcint",):
        return [p for p, c in cfg["pins"].items() if c["pcint"]]
    d = cfg
    for k in path:
        d = d[k]
    return d


def _set(cfg: dict, path: tuple, v) -> None:
    if path == ("_pcint",):
        for p, c in cfg["pins"].items():
            c["pcint"] = p in v
        return
    d = cfg
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = v


class FormPage(QWidget):
    changed = Signal()

    def __init__(self, title: str, spec: list, get_cfg: Callable[[], dict], parent=None) -> None:
        super().__init__(parent)
        self.get_cfg = get_cfg
        self.rows: list[tuple[F, QWidget, Any]] = []
        self._sync = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        head = QLabel(f"<b style='font-size:14px'>{_(title)}</b>")
        lay.addWidget(head)
        box: QGroupBox | None = None
        blay: QVBoxLayout | None = None
        for f in spec:
            if f.kind == "section":
                box = QGroupBox(_(f.label))
                blay = QVBoxLayout(box)
                blay.setSpacing(3)
                blay.setContentsMargins(6, 4, 6, 6)
                lay.addWidget(box)
                self.rows.append((f, box, None))
                continue
            if blay is None:
                box = QGroupBox("")
                blay = QVBoxLayout(box)
                lay.addWidget(box)
            row, editor = self._make_row(f)
            blay.addWidget(row)
            self.rows.append((f, row, editor))
        lay.addStretch(1)

    # ------------------------------------------------------------------ widgets
    def _make_row(self, f: F) -> tuple[QWidget, Any]:
        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        if f.kind in ("check",):
            ed = QCheckBox()
            ed.toggled.connect(lambda v, f=f: self._edit(f, bool(v)))
            lab = QLabel(_(f.label))
            lab.setWordWrap(True)
            lab.mousePressEvent = lambda _e, cb=ed: cb.toggle() if cb.isEnabled() else None
            h.addWidget(ed, 0, Qt.AlignmentFlag.AlignTop)
            h.addWidget(lab, 1)
        elif f.kind == "info":
            ed = QLabel()
            ed.setWordWrap(True)
            ed.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            ed.setStyleSheet("color:#0f766e; background:#f0fdfa; border:1px solid #99f6e4;"
                             "border-radius:4px; padding:4px;")
            h.addWidget(ed, 1)
        elif f.kind == "note":
            ed = QLabel(_(f.label))
            ed.setWordWrap(True)
            ed.setStyleSheet("color:#64748b;")
            h.addWidget(ed, 1)
        elif f.kind == "button":
            ed = QPushButton(_(f.label))
            ed.clicked.connect(lambda _=False, f=f: f.func(self))
            h.addWidget(ed)
            h.addStretch(1)
        elif f.kind == "chanlist":
            ed = {}
            grid = QGridLayout()
            grid.setSpacing(2)
            lab = QLabel(_(f.label))
            lab.setMinimumWidth(130)
            h.addWidget(lab, 0, Qt.AlignmentFlag.AlignTop)
            h.addLayout(grid, 1)
            row.setProperty("grid", grid)
        else:
            lab = QLabel(_(f.label))
            lab.setMinimumWidth(130)
            lab.setMaximumWidth(170)
            lab.setWordWrap(True)
            h.addWidget(lab)
            if f.kind == "combo":
                ed = QComboBox()
                ed.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
                ed.setMinimumContentsLength(12)
                ed.currentIndexChanged.connect(lambda _i, f=f, e=ed: self._edit(f, e.currentData()))
            elif f.kind == "int":
                ed = QSpinBox()
                ed.setRange(f.lo, f.hi)
                if f.hexa:
                    ed.setDisplayIntegerBase(16)
                    ed.setPrefix("0x")
                if f.suffix:
                    ed.setSuffix(f.suffix)
                ed.setMinimumWidth(110)
                ed.setKeyboardTracking(False)
                ed.valueChanged.connect(lambda v, f=f: self._edit(f, int(v)))
            elif f.kind == "text":
                ed = QLineEdit()
                ed.editingFinished.connect(lambda f=f, e=ed: self._edit(f, e.text()))
            else:
                raise ValueError(f.kind)
            h.addWidget(ed, 1)
        if f.tip:
            row.setToolTip(_(f.tip))
        return row, ed

    def _opts(self, f: F) -> list[tuple[Any, str]]:
        o = f.opts
        o = o(self.get_cfg()) if callable(o) else o
        return [(v, _(t)) for v, t in o]

    def _edit(self, f: F, v) -> None:
        if self._sync or f.path is None:
            return
        cfg = self.get_cfg()
        if _get(cfg, f.path) == v:
            return
        _set(cfg, f.path, v)
        self.changed.emit()

    def _chan_toggle(self, f: F, ch, on: bool) -> None:
        if self._sync:
            return
        cfg = self.get_cfg()
        cur = list(_get(cfg, f.path))
        if on and ch not in cur:
            cur.append(ch)
        if not on and ch in cur:
            cur.remove(ch)
        _set(cfg, f.path, sorted(cur))
        self.changed.emit()

    # ------------------------------------------------------------------ refresh
    def refresh(self) -> None:
        cfg = self.get_cfg()
        self._sync = True
        try:
            for f, row, ed in self.rows:
                vis = f.show(cfg) if f.show else True
                row.setVisible(vis)
                if not vis or f.kind in ("section", "note", "button"):
                    continue
                if f.kind == "info":
                    ed.setText(_(f.func(cfg)))
                elif f.kind == "check":
                    ed.setChecked(bool(_get(cfg, f.path)))
                elif f.kind == "int":
                    ed.setValue(int(_get(cfg, f.path)))
                elif f.kind == "text":
                    if not ed.hasFocus():
                        ed.setText(str(_get(cfg, f.path)))
                elif f.kind == "combo":
                    opts = self._opts(f)
                    cur = _get(cfg, f.path)
                    if [ed.itemData(i) for i in range(ed.count())] != [v for v, _t in opts] or \
                            [ed.itemText(i) for i in range(ed.count())] != [t for _v, t in opts]:
                        ed.clear()
                        for v, t in opts:
                            ed.addItem(t, v)
                    idx = next((i for i, (v, _t) in enumerate(opts) if v == cur), -1)
                    if idx < 0 and opts:
                        idx = 0
                        _set(cfg, f.path, opts[0][0])
                    ed.setCurrentIndex(idx)
                elif f.kind == "chanlist":
                    grid: QGridLayout = row.property("grid")
                    opts = self._opts(f)
                    keys = [v for v, _t in opts]
                    if list(ed.keys()) != keys:
                        for cb in ed.values():
                            cb.setParent(None)
                        ed.clear()
                        for i, (v, t) in enumerate(opts):
                            cb = QCheckBox(t)
                            cb.toggled.connect(lambda on, f=f, v=v: self._chan_toggle(f, v, on))
                            grid.addWidget(cb, i // 2, i % 2)
                            ed[v] = cb
                    cur = _get(cfg, f.path)
                    for v, cb in ed.items():
                        cb.setChecked(v in cur)
        finally:
            self._sync = False


# ============================================================================ ports page
class PortsPage(QWidget):
    changed = Signal()

    def __init__(self, get_cfg: Callable[[], dict], parent=None) -> None:
        super().__init__(parent)
        self.get_cfg = get_cfg
        self._sync = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.addWidget(QLabel("<b style='font-size:14px'>Ports (GPIO)</b>"))
        note = QLabel(_("Chân do ngoại vi chiếm sẽ bị khoá (DDR/PORT do ngoại vi quyết định). "
                        "Label sinh macro <code>LABEL_HIGH()</code>, <code>LABEL_LOW()</code>, "
                        "<code>LABEL_TOGGLE()</code>, <code>LABEL_READ()</code>."))
        note.setWordWrap(True)
        note.setStyleSheet("color:#64748b;")
        lay.addWidget(note)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([_("Chân"), _("Ngoại vi"), _("Chế độ"), "Label", "PCINT"])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setColumnWidth(3, 90)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        lay.addWidget(self.table, 1)
        btns = QHBoxLayout()
        b1 = QPushButton(_("Tất cả input"))
        b1.clicked.connect(lambda: self._all("in"))
        b2 = QPushButton(_("Tất cả input pull-up"))
        b2.clicked.connect(lambda: self._all("in_pu"))
        btns.addWidget(b1)
        btns.addWidget(b2)
        btns.addStretch(1)
        lay.addLayout(btns)
        self._pins: list[str] = []
        self._w: dict[str, tuple] = {}

    def _all(self, mode: str) -> None:
        for p in self.get_cfg()["pins"].values():
            p["mode"] = mode
        self.changed.emit()

    def _rebuild(self, pins: list[str]) -> None:
        self._pins = pins
        self.table.setRowCount(len(pins))
        self._w.clear()
        for r, pin in enumerate(pins):
            name = QLabel(f" {pin} ")
            name.setStyleSheet("font-weight:bold;")
            func = QLabel()
            func.setStyleSheet("color:#b45309;")
            combo = QComboBox()
            for v, t in PIN_MODES:
                combo.addItem(_(t), v)
            combo.currentIndexChanged.connect(lambda _i, p=pin, c=combo: self._set(p, "mode", c.currentData()))
            label = QLineEdit()
            label.setPlaceholderText(_("vd LED"))
            label.editingFinished.connect(lambda p=pin, e=label: self._set(p, "label", e.text().strip()))
            pc = QCheckBox()
            pc.toggled.connect(lambda on, p=pin: self._set(p, "pcint", bool(on)))
            wrap = QWidget()
            hl = QHBoxLayout(wrap)
            hl.setContentsMargins(8, 0, 0, 0)
            hl.addWidget(pc)
            for c, w in enumerate((name, func, combo, label, wrap)):
                self.table.setCellWidget(r, c, w)
            self._w[pin] = (func, combo, label, pc)
        self.table.resizeRowsToContents()

    def _set(self, pin: str, key: str, v) -> None:
        if self._sync:
            return
        c = self.get_cfg()["pins"][pin]
        if c[key] != v:
            c[key] = v
            self.changed.emit()

    def refresh(self) -> None:
        cfg = self.get_cfg()
        dev = DEVICES[cfg["device"]]
        pkg = dev["packages"][cfg["package"]]
        pins = [p for p in cfg["pins"] if p in pkg]
        if pins != self._pins:
            self._rebuild(pins)
        claims = pin_claims(cfg)
        self._sync = True
        try:
            for pin in pins:
                func, combo, label, pc = self._w[pin]
                cl = claims.get(pin, [])
                pcfg = cfg["pins"][pin]
                func.setText(" / ".join(_(f) for f, _k in cl))
                func.setStyleSheet("color:#dc2626; font-weight:bold;" if len(cl) > 1 else "color:#b45309;")
                locked = any(k in ("hw", "sys", "analog", "out") for _f, k in cl)
                combo.setCurrentIndex(next(i for i, (v, _t) in enumerate(PIN_MODES) if v == pcfg["mode"]))
                combo.setEnabled(not locked)
                if not label.hasFocus():
                    label.setText(pcfg["label"])
                pc.setChecked(pcfg["pcint"])
        finally:
            self._sync = False


# ============================================================================ specs
def _xtal_like(c: dict) -> bool:
    return c["clock"]["source"] in ("xtal", "xtal_fs", "ext")


def _mega(c: dict) -> bool:
    return DEVICES[c["device"]]["family"] == "mega"


def _clock_info(c: dict) -> str:
    fz = fuses(c)
    return (f"F_CPU = {fmt_hz(f_cpu(c))}\n"
            f"Fuse: Low = 0x{fz['low']:02X}   High = 0x{fz['high']:02X}   Ext = 0x{fz['ext']:02X}")


CLKPR_OPTS = [(0, "Theo fuse (CKDIV8)")] + [(d, f"/{d} (ghi CLKPR lúc chạy)") for d in (1, 2, 4, 8, 16, 32, 64, 128, 256)]
SENSE = [(0, "Mức thấp"), (1, "Mọi thay đổi"), (2, "Cạnh xuống"), (3, "Cạnh lên")]


def clock_from_board(page: FormPage) -> None:
    """Make the clock configuration match the selected Arduino board."""
    cfg = page.get_cfg()
    fqbn = cfg["output"]["fqbn"]
    c = cfg["clock"]
    c.update(ckdiv8=False, clkpr=0)
    if cfg["device"] == "ATtiny85":
        opt = fqbn.split("clock=")[-1]
        if opt == "internal1":
            c.update(source="int8", ckdiv8=True)
        elif opt == "internal8":
            c["source"] = "int8"
        elif opt == "internal16":
            c["source"] = "pll"
        else:
            c.update(source="xtal", hz=int(opt.replace("external", "")) * 1_000_000)
    else:
        hz = next(h for f, _t, h in ARDUINO_BOARDS[cfg["device"]] if f == fqbn)
        c.update(source="xtal", hz=hz)
    page.changed.emit()


def calc_timer(page: FormPage, key: str) -> None:
    from PySide6.QtWidgets import QInputDialog, QMessageBox
    from .model import solve_period
    cfg = page.get_cfg()
    ms, ok = QInputDialog.getDouble(page, _("Tính Timer"), _("Chu kỳ ngắt mong muốn (ms):"), 1.0, 0.0001, 100000, 4)
    if not ok:
        return
    period = ms / 1000
    fc = f_cpu(cfg)
    mega = _mega(cfg)
    t = cfg[key]
    if key in ("t0", "t2"):
        table = CS_T2 if key == "t2" else CS_STD
        base = 32768 if (key == "t2" and t.get("async")) else fc
        r = solve_period(base, period, [(v, d) for v, _s, d in table], 255)
        if r:
            t["cs"], t["ocra"] = r[0], r[1]
            t["wgm"], t["compa"] = 2, True
    elif mega:
        r = solve_period(fc, period, [(v, d) for v, _s, d in CS_STD], 65535)
        if r:
            t["cs"], t["ocra"] = r[0], r[1]
            t["wgm"], t["compa"] = 4, True
    else:
        base = {"sync": fc, "pck64": 64e6, "pck32": 32e6}[t["clk"]]
        r = solve_period(base, period, [(cs, 1 << (cs - 1)) for cs in range(1, 16)], 255)
        if r:
            t["cs"], t["ocrc"] = r[0], r[1]
            t["ocra"] = r[1]
            t["mode"], t["compa"] = "ctc", True
    if not r:
        QMessageBox.warning(page, _("Tính Timer"), _("Không đạt được chu kỳ này với timer đã chọn."))
        return
    QMessageBox.information(page, _("Tính Timer"),
                            _(f"Đã đặt CTC + ngắt Compare A.\nChu kỳ thực tế: {r[2] * 1000:.6g} ms "
                              f"(sai số {abs(r[2] - period) / period * 100:.3f}%)"))
    page.changed.emit()


def specs(device: str) -> dict[str, list[F]]:
    dev = DEVICES[device]
    mega = dev["family"] == "mega"
    S: dict[str, list[F]] = {}

    S["chip"] = [
        F("section", label="Dự án"),
        F("text", ("project", "name"), "Tên dự án"),
        F("text", ("project", "author"), "Tác giả"),
        F("text", ("project", "comment"), "Ghi chú"),
        F("check", ("compact",), "Bỏ qua init của ngoại vi không dùng (code gọn)"),
        F("section", label="Đầu ra code"),
        F("combo", ("output", "target"), "Kiểu project",
          [("gcc", "AVR-GCC (main.c + Makefile, Microchip Studio)"), ("arduino", "Arduino (.ino sketch)")]),
        F("check", ("output", "split"), "Tách mỗi ngoại vi ra file .c/.h riêng (usart.c, timer.c…)"),
        F("combo", ("output", "fqbn"), "Board Arduino", [(f, t) for f, t, _h in ARDUINO_BOARDS[device]],
          show=lambda c: c["output"]["target"] == "arduino"),
        F("button", label="Đặt clock theo board", func=clock_from_board,
          show=lambda c: c["output"]["target"] == "arduino"),
        F("note", label="Arduino: init chạy trong setup(), code chính viết trong loop(). Timer0 là của "
                        "millis()/delay(); không dùng Serial/Wire cùng lúc với USART/TWI sinh ở đây.",
          show=lambda c: c["output"]["target"] == "arduino"),
        F("section", label="Nguồn clock (fuse CKSEL / SUT)"),
        F("combo", ("clock", "source"), "Nguồn clock", [(k, t) for k, t, _h in dev["clocks"]]),
        F("int", ("clock", "hz"), "Tần số thạch anh / clock ngoài", lo=32768, hi=25_000_000, suffix=" Hz",
          show=_xtal_like),
        F("check", ("clock", "ckdiv8"), "CKDIV8 – chia clock cho 8 (fuse)"),
        F("combo", ("clock", "clkpr"), "Bộ chia lúc chạy", CLKPR_OPTS,
          tip="Ghi CLKPR trong code: ghi đè giá trị của CKDIV8"),
        F("check", ("clock", "ckout"), f"CKOUT – xuất clock ra chân {dev['clko_pin']}"),
        F("info", func=_clock_info),
        F("section", label="Fuse khác"),
        F("combo", ("fuse", "bod"), "Brown-out (BODLEVEL)", dev["bod"]),
        F("check", ("fuse", "eesave"), "EESAVE – giữ EEPROM khi chip erase"),
        F("check", ("fuse", "wdton"), "WDTON – watchdog luôn bật"),
        F("check", ("fuse", "spien"), "SPIEN – cho phép nạp ISP (nên bật)"),
        F("check", ("fuse", "dwen"), "DWEN – debugWIRE"),
        F("check", ("fuse", "rstdisbl"), f"RSTDISBL – {dev['reset_pin']} thành I/O (mất ISP!)"),
    ]
    if mega:
        S["chip"] += [
            F("combo", ("fuse", "bootsz"), "Boot size (BOOTSZ)",
              [(3, "256 words (0x3F00)"), (2, "512 words (0x3E00)"), (1, "1024 words (0x3C00)"),
               (0, "2048 words (0x3800)")]),
            F("check", ("fuse", "bootrst"), "BOOTRST – reset vào bootloader"),
        ]
    else:
        S["chip"] += [F("check", ("fuse", "selfprgen"), "SELFPRGEN – cho phép tự ghi flash (bootloader)")]

    # ---- external interrupts
    S["exti"] = [
        F("section", label="INT0" + (" (PD2)" if mega else " (PB2)")),
        F("check", ("exti", "int0"), "Bật INT0"),
        F("combo", ("exti", "int0_sense"), "Kích hoạt khi", SENSE, show=lambda c: c["exti"]["int0"]),
    ]
    if mega:
        S["exti"] += [
            F("section", label="INT1 (PD3)"),
            F("check", ("exti", "int1"), "Bật INT1"),
            F("combo", ("exti", "int1_sense"), "Kích hoạt khi", SENSE, show=lambda c: c["exti"]["int1"]),
        ]
    S["exti"] += [
        F("section", label="Pin change (PCINT)"),
        F("chanlist", ("_pcint",), "Chân có ngắt đổi mức",
          lambda c: [(p, p) for p in c["pins"] if p in DEVICES[c["device"]]["packages"][c["package"]]]),
        F("note", label="Mỗi nhóm port dùng chung một vector (PCINT0/1/2)." if mega else
          "Cả 6 chân dùng chung vector PCINT0."),
    ]

    # ---- timers
    def t8(key: str, n: str) -> list[F]:
        cs = CS_T2 if key == "t2" else CS_STD
        out = [
            F("section", label="Clock & chế độ"),
            F("combo", (key, "cs"), "Clock", [(v, s.replace("Tn", f"T{n}")) for v, s, _d in cs]),
            F("combo", (key, "wgm"), "Chế độ", [(v, s) for v, s, _t, _k in WGM_8BIT]),
        ]
        if key == "t2":
            out.insert(1, F("check", ("t2", "async"), "Clock async từ thạch anh 32.768 kHz (TOSC1/2)"))
        out += [
            F("combo", (key, "coma"), f"Ngõ ra OC{n}A", COM_OPTS),
            F("combo", (key, "comb"), f"Ngõ ra OC{n}B", COM_OPTS),
            F("section", label="Giá trị"),
            F("int", (key, "tcnt"), f"TCNT{n} ban đầu", hexa=True),
            F("int", (key, "ocra"), f"OCR{n}A", hexa=True),
            F("int", (key, "ocrb"), f"OCR{n}B", hexa=True),
            F("section", label="Ngắt"),
            F("check", (key, "ovf"), "Overflow"),
            F("check", (key, "compa"), "Compare Match A"),
            F("check", (key, "compb"), "Compare Match B"),
            F("info", func=lambda c, key=key: t8_info(c, key)),
            F("button", label="Tính theo chu kỳ ngắt…", func=lambda pg, key=key: calc_timer(pg, key)),
        ]
        return out

    S["t0"] = t8("t0", "0")
    if mega:
        S["t2"] = t8("t2", "2")
        S["t1"] = [
            F("section", label="Clock & chế độ"),
            F("combo", ("t1", "cs"), "Clock", [(v, s.replace("Tn", "T1")) for v, s, _d in CS_STD]),
            F("combo", ("t1", "wgm"), "Chế độ", [(v, f"{v}: {s}") for v, s, _t, _k in WGM_T1]),
            F("combo", ("t1", "coma"), "Ngõ ra OC1A (PB1)", COM_OPTS),
            F("combo", ("t1", "comb"), "Ngõ ra OC1B (PB2)", COM_OPTS),
            F("section", label="Giá trị (16-bit)"),
            F("int", ("t1", "tcnt"), "TCNT1 ban đầu", hi=65535, hexa=True),
            F("int", ("t1", "ocra"), "OCR1A", hi=65535, hexa=True),
            F("int", ("t1", "ocrb"), "OCR1B", hi=65535, hexa=True),
            F("int", ("t1", "icr"), "ICR1", hi=65535, hexa=True),
            F("section", label="Input capture (ICP1 = PB0)"),
            F("check", ("t1", "icnc"), "Lọc nhiễu (ICNC1)"),
            F("check", ("t1", "ices"), "Bắt cạnh lên (ICES1), bỏ chọn = cạnh xuống"),
            F("section", label="Ngắt"),
            F("check", ("t1", "ovf"), "Overflow"),
            F("check", ("t1", "compa"), "Compare Match A"),
            F("check", ("t1", "compb"), "Compare Match B"),
            F("check", ("t1", "capt"), "Input Capture"),
            F("info", func=t1_info),
            F("button", label="Tính theo chu kỳ ngắt…", func=lambda pg: calc_timer(pg, "t1")),
        ]
    else:
        pwm_com = [(0, "Ngắt kết nối"), (1, "OC1x + OC1x# bù nhau"), (2, "Chỉ OC1x (không đảo)"),
                   (3, "Chỉ OC1x (đảo)")]

        def t1com(c: dict) -> list:
            return pwm_com if c["t1"]["mode"] == "pwm" else COM_OPTS

        S["t1"] = [
            F("section", label="Clock & chế độ"),
            F("combo", ("t1", "clk"), "Nguồn clock",
              [("sync", "CK (clock hệ thống)"), ("pck64", "PCK 64 MHz (PLL)"), ("pck32", "PCK 32 MHz (PLL, LSM)")]),
            F("combo", ("t1", "cs"), "Bộ chia",
              [(0, "Dừng")] + [(i, f"/{1 << (i - 1)}") for i in range(1, 16)]),
            F("combo", ("t1", "mode"), "Chế độ",
              [("normal", "Normal (tràn ở 0xFF)"), ("ctc", "CTC (xoá khi = OCR1C)"), ("pwm", "PWM (TOP = OCR1C)")]),
            F("combo", ("t1", "coma"), "Ngõ ra OC1A (PB1)", t1com),
            F("combo", ("t1", "comb"), "Ngõ ra OC1B (PB4)", t1com),
            F("section", label="Giá trị"),
            F("int", ("t1", "tcnt"), "TCNT1 ban đầu", hexa=True),
            F("int", ("t1", "ocra"), "OCR1A", hexa=True),
            F("int", ("t1", "ocrb"), "OCR1B", hexa=True),
            F("int", ("t1", "ocrc"), "OCR1C (TOP)", hexa=True),
            F("section", label="Ngắt"),
            F("check", ("t1", "ovf"), "Overflow"),
            F("check", ("t1", "compa"), "Compare Match A"),
            F("check", ("t1", "compb"), "Compare Match B"),
            F("info", func=t1_info),
            F("button", label="Tính theo chu kỳ ngắt…", func=lambda pg: calc_timer(pg, "t1")),
        ]

    # ---- serial
    if mega:
        def usart_info(c: dict) -> str:
            v, a, e = ubrr(c)
            if c["usart"]["mode"] == "sync_slave":
                return f"Clock lấy từ XCK của master (tối đa fosc/4 = {fmt_hz(f_cpu(c) / 4)})"
            if c["usart"]["mode"] == "sync_master":
                return f"UBRR0 = {v}, XCK thực = {fmt_hz(a)} (sai số {e:+.2f}%)"
            return f"UBRR0 = {v}, baud thực = {a:.1f} (sai số {e:+.2f}%)"

        on = lambda c: c["usart"]["rx"] or c["usart"]["tx"]  # noqa: E731
        S["usart"] = [
            F("section", label="Chung"),
            F("check", ("usart", "rx"), "Receiver (RXD = PD0)"),
            F("check", ("usart", "tx"), "Transmitter (TXD = PD1)"),
            F("combo", ("usart", "mode"), "Chế độ",
              [("async", "Không đồng bộ (UART)"), ("sync_master", "Đồng bộ – master (XCK = PD4 ra)"),
               ("sync_slave", "Đồng bộ – slave (XCK = PD4 vào)")], show=on),
            F("int", ("usart", "baud"), "Baud rate / tần số XCK", lo=300, hi=10_000_000,
              show=lambda c: on(c) and c["usart"]["mode"] != "sync_slave"),
            F("check", ("usart", "u2x"), "Double speed (U2X)",
              show=lambda c: on(c) and c["usart"]["mode"] == "async"),
            F("combo", ("usart", "ucpol"), "Cực tính XCK (UCPOL)",
              [(False, "TX đổi ở cạnh lên, RX lấy mẫu cạnh xuống"),
               (True, "TX đổi ở cạnh xuống, RX lấy mẫu cạnh lên")],
              show=lambda c: on(c) and c["usart"]["mode"] != "async"),
            F("combo", ("usart", "bits"), "Số bit dữ liệu", [(b, str(b)) for b in (5, 6, 7, 8, 9)], show=on),
            F("combo", ("usart", "parity"), "Parity", [(0, "None"), (2, "Even"), (3, "Odd")], show=on),
            F("combo", ("usart", "stop"), "Stop bit", [(1, "1"), (2, "2")], show=on),
            F("info", func=usart_info, show=on),
            F("section", label="Ngắt & thư viện"),
            F("check", ("usart", "rxie"), "Ngắt RX + bộ đệm vòng", show=lambda c: c["usart"]["rx"]),
            F("combo", ("usart", "rxbuf"), "Kích thước bộ đệm RX", [(n, str(n)) for n in (8, 16, 32, 64, 128)],
              show=lambda c: c["usart"]["rx"] and c["usart"]["rxie"]),
            F("check", ("usart", "txie"), "Ngắt TX complete", show=on),
            F("check", ("usart", "udrie"), "Ngắt Data register empty", show=on),
            F("check", ("usart", "printf"), "Chuyển printf() ra USART", show=lambda c: c["usart"]["tx"]),
        ]
        S["spi"] = [
            F("check", ("spi", "en"), "Bật SPI"),
            F("combo", ("spi", "master"), "Vai trò", [(True, "Master"), (False, "Slave")],
              show=lambda c: c["spi"]["en"]),
            F("combo", ("spi", "div"), "Clock SCK", [(d, f"fosc/{d}") for d in sorted(SPI_DIVS)],
              show=lambda c: c["spi"]["en"] and c["spi"]["master"]),
            F("combo", ("spi", "mode"), "SPI mode",
              [(0, "Mode 0 (CPOL=0, CPHA=0)"), (1, "Mode 1 (CPOL=0, CPHA=1)"),
               (2, "Mode 2 (CPOL=1, CPHA=0)"), (3, "Mode 3 (CPOL=1, CPHA=1)")], show=lambda c: c["spi"]["en"]),
            F("combo", ("spi", "lsb"), "Thứ tự bit", [(False, "MSB trước"), (True, "LSB trước")],
              show=lambda c: c["spi"]["en"]),
            F("check", ("spi", "ie"), "Ngắt SPI (không sinh spi_transfer)", show=lambda c: c["spi"]["en"]),
            F("info", func=lambda c: f"SCK = {fmt_hz(f_cpu(c) / c['spi']['div'])}",
              show=lambda c: c["spi"]["en"] and c["spi"]["master"]),
        ]
        tw_m = lambda c: c["twi"]["en"] and c["twi"]["role"] == "master"  # noqa: E731
        tw_s = lambda c: c["twi"]["en"] and c["twi"]["role"] == "slave"  # noqa: E731
        S["twi"] = [
            F("check", ("twi", "en"), "Bật TWI (SDA = PC4, SCL = PC5)"),
            F("combo", ("twi", "role"), "Vai trò", [("master", "Master"), ("slave", "Slave")],
              show=lambda c: c["twi"]["en"]),
            F("int", ("twi", "hz"), "Tốc độ SCL", lo=1000, hi=1_000_000, suffix=" Hz", show=tw_m),
            F("int", ("twi", "addr"), "Địa chỉ slave (7-bit)", lo=0, hi=0x7F, hexa=True, show=tw_s),
            F("check", ("twi", "gc"), "Nhận general call (địa chỉ 0x00)", show=tw_s),
            F("combo", ("twi", "bufsize"), "Kích thước bộ đệm", [(n, str(n)) for n in (4, 8, 16, 32, 64)],
              show=tw_s),
            F("check", ("twi", "pullup"), "Bật pull-up nội (yếu, nên dùng 4.7k ngoài)", show=lambda c: c["twi"]["en"]),
            F("info", func=lambda c: "TWBR = {0}, prescaler = {1}, SCL thực = {2}".format(
                *(lambda r: (r[0], 4 ** r[1], fmt_hz(r[2])))(twi_bitrate(f_cpu(c), c["twi"]["hz"]))),
              show=tw_m),
            F("note", label="Sinh hàm i2c_start(), i2c_write(), i2c_read(ack), i2c_stop().", show=tw_m),
            F("note", label="Ngắt TWI tự xử lý: master ghi → twi_rx_buf[], twi_rx_count, cờ twi_rx_done "
                            "(bật khi có STOP); master đọc ← twi_tx_buf[].", show=tw_s),
        ]
    else:
        S["usi"] = [
            F("combo", ("usi", "mode"), "Chế độ",
              [("off", "Tắt"), ("spi_master", "Three-wire master (SPI)"), ("spi_slave", "Three-wire slave (SPI)"),
               ("i2c_master", "Two-wire master (I2C)")]),
            F("combo", ("usi", "spi_mode"), "Cạnh lấy mẫu",
              [(0, "Cạnh lên (SPI mode 0)"), (1, "Cạnh xuống (SPI mode 1)")],
              show=lambda c: c["usi"]["mode"] in ("spi_master", "spi_slave")),
            F("combo", ("usi", "i2c_hz"), "Tốc độ I2C", [(100_000, "100 kHz (standard)"), (400_000, "400 kHz (fast)")],
              show=lambda c: c["usi"]["mode"] == "i2c_master"),
            F("check", ("usi", "ovfie"), "Ngắt Counter overflow", show=lambda c: c["usi"]["mode"] == "spi_slave"),
            F("note", label="SPI: DO = PB1, DI = PB0, USCK = PB2 → hàm usi_spi_transfer().\n"
                            "I2C: SDA = PB0, SCL = PB2 → usi_i2c_start/write/read/stop/probe(). Cần pull-up ngoài."),
        ]

    # ---- ADC
    def adc_chans(c: dict) -> list:
        pkg = DEVICES[c["device"]]["packages"][c["package"]]
        return [(ch, f"ADC{ch} ({p})" if p.startswith("P") else f"ADC{ch}")
                for ch, p in DEVICES[c["device"]]["adc_pins"].items() if p in pkg]

    def adc_info(c: dict) -> str:
        d = adc_div(c)
        extra = ", ".join(t for _v, t in DEVICES[c["device"]]["adc_extra"])
        return (f"Clock ADC = {fmt_hz(f_cpu(c) / d)} (fosc/{d}), ~{fmt_hz(f_cpu(c) / d / 13)} mẫu/s\n"
                f"Kênh đặc biệt đọc bằng read_adc(n): {extra}")

    aon = lambda c: c["adc"]["en"]  # noqa: E731
    S["adc"] = [
        F("check", ("adc", "en"), "Bật ADC"),
        F("combo", ("adc", "ref"), "Điện áp tham chiếu", dev["adc_ref"], show=aon),
        F("combo", ("adc", "presc"), "Clock ADC", ADC_PRESC, show=aon),
        F("check", ("adc", "adlar"), "Chỉ dùng 8 bit cao (ADLAR, đọc ADCH)", show=aon),
        F("chanlist", ("adc", "channels"), "Chân analog dùng", adc_chans, show=aon),
        F("check", ("adc", "didr"), "Tắt bộ đệm số trên chân analog (DIDR0)", show=aon),
        F("check", ("adc", "auto"), "Auto trigger", show=aon),
        F("combo", ("adc", "trig"), "Nguồn trigger", dev["adc_trig"], show=lambda c: c["adc"]["en"] and c["adc"]["auto"]),
        F("check", ("adc", "ie"), "Ngắt ADC (kết quả vào biến adc_data)", show=aon),
        F("info", func=adc_info, show=aon),
    ]

    # ---- analog comparator
    neg = [(-1, "AIN1 (" + ("PD7" if mega else "PB1") + ")")] + \
          [(ch, f"ADC{ch} (qua MUX, ADC phải tắt)") for ch in dev["adc_pins"]]
    S["ac"] = [
        F("check", ("ac", "en"), "Bật Analog Comparator"),
        F("combo", ("ac", "pos"), "Ngõ vào +", [("ain0", "AIN0 (" + ("PD6" if mega else "PB0") + ")"),
                                                ("bg", "Bandgap 1.1 V")], show=lambda c: c["ac"]["en"]),
        F("combo", ("ac", "neg"), "Ngõ vào −", neg, show=lambda c: c["ac"]["en"]),
        F("combo", ("ac", "mode"), "Ngắt khi", [(0, "Ngõ ra đảo trạng thái"), (2, "Cạnh xuống"), (3, "Cạnh lên")],
          show=lambda c: c["ac"]["en"]),
        F("check", ("ac", "ie"), "Bật ngắt", show=lambda c: c["ac"]["en"]),
        F("check", ("ac", "icp"), "Nối vào Input Capture Timer1", show=lambda c: c["ac"]["en"] and _mega(c)),
        F("check", ("ac", "didr"), "Tắt bộ đệm số AIN0/AIN1", show=lambda c: c["ac"]["en"]),
        F("note", label="Đọc ngõ ra: AC_OUTPUT()"),
    ]

    S["wdt"] = [
        F("combo", ("wdt", "mode"), "Chế độ",
          [("off", "Tắt"), ("int", "Ngắt"), ("reset", "Reset hệ thống"), ("intreset", "Ngắt rồi reset")]),
        F("combo", ("wdt", "to"), "Thời gian time-out", WDT_TIMEOUTS, show=lambda c: c["wdt"]["mode"] != "off"),
        F("note", label="Chế độ reset: vòng while(1) sẽ có lệnh wdr. Code tắt WDT luôn được sinh để "
                        "chip không bị reset liên tục sau một lần WDT reset."),
    ]
    S["power"] = [
        F("combo", ("power", "sleep"), "Chế độ ngủ", dev["sleep"]),
        F("check", ("power", "prr"), "Tắt clock ngoại vi không dùng (PRR)"),
        F("note", label="Có chế độ ngủ → sinh hàm enter_sleep(); gọi nó khi muốn ngủ, ngắt sẽ đánh thức CPU."),
    ]
    return S


def page_order(device: str) -> list[str]:
    return ["chip", "ports"] + DEVICES[device]["periph"]


def title_of(key: str) -> str:
    return PERIPH_TITLES[key]

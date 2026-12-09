"""Project model: default configuration, F_CPU / fuse calculation, pin claims, warnings."""

from __future__ import annotations

import copy
import re

from .devices import (
    ARDUINO_BOARDS, CS_STD, CS_T2, DEVICES, WGM_8BIT, WGM_T1, pcint_number, port_pins,
)

PIN_MODES = [
    ("in", "Input (Hi-Z)"),
    ("in_pu", "Input pull-up"),
    ("out0", "Output = 0"),
    ("out1", "Output = 1"),
]

SPI_DIVS = {2: (0, 1), 4: (0, 0), 8: (1, 1), 16: (1, 0), 32: (2, 1), 64: (2, 0), 128: (3, 0)}


# ============================================================================ defaults
def default_config(device: str = "ATmega328P") -> dict:
    dev = DEVICES[device]
    mega = dev["family"] == "mega"
    cfg: dict = {
        "version": 1,
        "device": device,
        "package": next(iter(dev["packages"])),
        "compact": True,
        "output": {"target": "gcc", "split": False, "fqbn": ARDUINO_BOARDS[device][0][0]},
        "project": {"name": "", "author": "", "comment": ""},
        "clock": {
            "source": "xtal" if mega else "int8",
            "hz": 16_000_000,
            "ckdiv8": False,
            "ckout": False,
            "clkpr": 0,  # 0 = giữ theo fuse, else runtime CLKPR divider
        },
        "fuse": {
            "bod": 7, "eesave": False, "wdton": False, "rstdisbl": False,
            "dwen": False, "spien": True, "bootsz": 0, "bootrst": False, "selfprgen": False,
        },
        "pins": {p: {"mode": "in", "label": "", "pcint": False} for p in port_pins(dev)},
        "exti": {"int0": False, "int0_sense": 2, "int1": False, "int1_sense": 2},
        "t0": {"cs": 0, "wgm": 0, "coma": 0, "comb": 0, "ocra": 0, "ocrb": 0, "tcnt": 0,
               "ovf": False, "compa": False, "compb": False},
        "adc": {"en": False, "ref": 1 if mega else 0, "presc": 0, "adlar": False, "channels": [],
                "auto": False, "trig": 0, "ie": False, "didr": True},
        "ac": {"en": False, "pos": "ain0", "neg": -1, "mode": 0, "ie": False, "icp": False, "didr": True},
        "wdt": {"mode": "off", "to": 6},
        "power": {"sleep": "none", "prr": False},
    }
    if mega:
        cfg["t1"] = {"cs": 0, "wgm": 0, "coma": 0, "comb": 0, "ocra": 0, "ocrb": 0, "icr": 0,
                     "tcnt": 0, "icnc": False, "ices": False,
                     "ovf": False, "compa": False, "compb": False, "capt": False}
        cfg["t2"] = {"cs": 0, "wgm": 0, "coma": 0, "comb": 0, "ocra": 0, "ocrb": 0, "tcnt": 0,
                     "async": False, "ovf": False, "compa": False, "compb": False}
        cfg["usart"] = {"rx": False, "tx": False, "mode": "async", "ucpol": False, "baud": 9600, "u2x": False, "bits": 8, "parity": 0,
                        "stop": 1, "rxie": False, "txie": False, "udrie": False, "rxbuf": 32,
                        "printf": False}
        cfg["spi"] = {"en": False, "master": True, "div": 16, "mode": 0, "lsb": False, "ie": False}
        cfg["twi"] = {"en": False, "role": "master", "hz": 100_000, "pullup": False,
                      "addr": 0x20, "gc": False, "bufsize": 16}
    else:
        cfg["t1"] = {"clk": "sync", "cs": 0, "mode": "normal", "coma": 0, "comb": 0,
                     "ocra": 0, "ocrb": 0, "ocrc": 255, "tcnt": 0,
                     "ovf": False, "compa": False, "compb": False}
        cfg["usi"] = {"mode": "off", "spi_mode": 0, "i2c_hz": 100_000, "ovfie": False}
    return cfg


def upgrade_config(data: dict) -> dict:
    """Merge a loaded (possibly older/partial) project into a fresh default."""
    device = data.get("device", "ATmega328P")
    if device not in DEVICES:
        device = "ATmega328P"
    cfg = default_config(device)

    def merge(dst: dict, src: dict) -> None:
        for k, v in src.items():
            if k in dst and isinstance(dst[k], dict) and isinstance(v, dict):
                merge(dst[k], v)
            elif k in dst:
                dst[k] = v

    merge(cfg, data)
    if cfg["output"]["fqbn"] not in [b[0] for b in ARDUINO_BOARDS[device]]:
        cfg["output"]["fqbn"] = ARDUINO_BOARDS[device][0][0]
    if cfg["package"] not in DEVICES[device]["packages"]:
        cfg["package"] = next(iter(DEVICES[device]["packages"]))
    return cfg


def clone(cfg: dict) -> dict:
    return copy.deepcopy(cfg)


# ============================================================================ clock
def source_hz(cfg: dict) -> int:
    dev = DEVICES[cfg["device"]]
    src = cfg["clock"]["source"]
    for key, _txt, hz in dev["clocks"]:
        if key == src:
            return int(hz if hz is not None else cfg["clock"]["hz"])
    return int(cfg["clock"]["hz"])


def f_cpu(cfg: dict) -> int:
    hz = source_hz(cfg)
    div = cfg["clock"]["clkpr"]
    if div:
        return hz // div
    return hz // 8 if cfg["clock"]["ckdiv8"] else hz


def fmt_hz(hz: float) -> str:
    if hz >= 1e6:
        return f"{hz / 1e6:.6g} MHz"
    if hz >= 1e3:
        return f"{hz / 1e3:.6g} kHz"
    return f"{hz:.6g} Hz"


def fmt_time(s: float) -> str:
    if s <= 0:
        return "-"
    if s >= 1:
        return f"{s:.6g} s"
    if s >= 1e-3:
        return f"{s * 1e3:.6g} ms"
    return f"{s * 1e6:.6g} µs"


# ============================================================================ fuses
def cksel_sut(cfg: dict) -> tuple[int, int]:
    src = cfg["clock"]["source"]
    mega = DEVICES[cfg["device"]]["family"] == "mega"
    if src in ("xtal",):
        hz = cfg["clock"]["hz"]
        if hz < 900_000:
            hi = 0b100
        elif hz < 3_000_000:
            hi = 0b101
        elif hz < 8_000_000:
            hi = 0b110
        else:
            hi = 0b111
        return (hi << 1) | 1, 0b11          # crystal, slowly rising power
    if src == "xtal_fs":
        return 0b0111, 0b11
    if src == "lfxtal":
        return (0b0101 if mega else 0b0110), 0b10
    if src == "ext":
        return 0b0000, 0b10
    if src == "int128":
        return (0b0011 if mega else 0b0100), 0b10
    if src == "pll":
        return 0b0001, 0b10
    if src == "int64":
        return 0b0011, 0b10
    return 0b0010, 0b10                    # int8 (factory default)


def fuses(cfg: dict) -> dict:
    f = cfg["fuse"]
    c = cfg["clock"]
    mega = DEVICES[cfg["device"]]["family"] == "mega"
    cksel, sut = cksel_sut(cfg)
    low = ((0 if c["ckdiv8"] else 1) << 7) | ((0 if c["ckout"] else 1) << 6) | (sut << 4) | cksel
    nb = lambda on: 0 if on else 1  # noqa: E731  (fuse: 0 = programmed)
    if mega:
        high = (nb(f["rstdisbl"]) << 7) | (nb(f["dwen"]) << 6) | (nb(f["spien"]) << 5) | \
               (nb(f["wdton"]) << 4) | (nb(f["eesave"]) << 3) | ((f["bootsz"] & 3) << 1) | nb(f["bootrst"])
        ext = 0xF8 | (f["bod"] & 7)
    else:
        high = (nb(f["rstdisbl"]) << 7) | (nb(f["dwen"]) << 6) | (nb(f["spien"]) << 5) | \
               (nb(f["wdton"]) << 4) | (nb(f["eesave"]) << 3) | (f["bod"] & 7)
        ext = 0xFE | nb(f["selfprgen"])
    return {"low": low, "high": high, "ext": ext, "cksel": cksel, "sut": sut}


# ============================================================================ timers
def t8_info(cfg: dict, key: str) -> str:
    t = cfg[key]
    table = CS_T2 if key == "t2" else CS_STD
    div = next((d for v, _s, d in table if v == t["cs"]), 0)
    if div == 0:
        return "Timer đang dừng."
    if div < 0:
        return "Clock từ chân ngoài – tần số phụ thuộc tín hiệu vào."
    base = 32768 if (key == "t2" and t.get("async")) else f_cpu(cfg)
    tclk = base / div
    mode = next((m for m in WGM_8BIT if m[0] == t["wgm"]), WGM_8BIT[0])
    top = t["ocra"] if mode[2] == "OCRA" else 255
    lines = [f"Clock timer: {fmt_hz(tclk)}  (tick {fmt_time(1 / tclk)})"]
    if mode[3] == "normal":
        n = 256 - (t["tcnt"] & 0xFF)
        lines.append(f"Tràn sau {n} tick → {fmt_time(n / tclk)}  ({fmt_hz(tclk / n)})")
    elif mode[3] == "ctc":
        lines.append(f"So khớp mỗi {top + 1} tick → {fmt_time((top + 1) / tclk)}  ({fmt_hz(tclk / (top + 1))});"
                     f" toggle ra chân: {fmt_hz(tclk / (2 * (top + 1)))}")
    elif mode[3] == "fast":
        lines.append(f"Fast PWM: {fmt_hz(tclk / (top + 1))}, độ phân giải {top + 1} bước")
    else:
        lines.append(f"Phase-correct PWM: {fmt_hz(tclk / (2 * max(top, 1)))}, TOP = {top}")
    return "\n".join(lines)


def t1_top(t: dict) -> int:
    mode = next((m for m in WGM_T1 if m[0] == t["wgm"]), WGM_T1[0])
    top = mode[2]
    if top == "OCR1A":
        return t["ocra"]
    if top == "ICR1":
        return t["icr"]
    return int(top, 16)


def t1_info(cfg: dict) -> str:
    t = cfg["t1"]
    if DEVICES[cfg["device"]]["family"] == "tiny":
        if t["cs"] == 0:
            return "Timer đang dừng."
        base = {"sync": f_cpu(cfg), "pck64": 64_000_000, "pck32": 32_000_000}[t["clk"]]
        tclk = base / (1 << (t["cs"] - 1))
        lines = [f"Clock timer: {fmt_hz(tclk)}  (tick {fmt_time(1 / tclk)})"]
        if t["mode"] == "normal":
            n = 256 - (t["tcnt"] & 0xFF)
            lines.append(f"Tràn sau {n} tick → {fmt_time(n / tclk)}  ({fmt_hz(tclk / n)})")
        else:
            top = t["ocrc"] + 1
            what = "Ngắt/CTC" if t["mode"] == "ctc" else "PWM"
            lines.append(f"{what}: chu kỳ {top} tick → {fmt_time(top / tclk)}  ({fmt_hz(tclk / top)})")
        return "\n".join(lines)
    div = next((d for v, _s, d in CS_STD if v == t["cs"]), 0)
    if div == 0:
        return "Timer đang dừng."
    if div < 0:
        return "Clock từ chân T1 – tần số phụ thuộc tín hiệu vào."
    tclk = f_cpu(cfg) / div
    mode = next((m for m in WGM_T1 if m[0] == t["wgm"]), WGM_T1[0])
    top = t1_top(t)
    lines = [f"Clock timer: {fmt_hz(tclk)}  (tick {fmt_time(1 / tclk)})"]
    if mode[3] == "normal":
        n = 65536 - (t["tcnt"] & 0xFFFF)
        lines.append(f"Tràn sau {n} tick → {fmt_time(n / tclk)}  ({fmt_hz(tclk / n)})")
    elif mode[3] == "ctc":
        lines.append(f"So khớp mỗi {top + 1} tick → {fmt_time((top + 1) / tclk)}  ({fmt_hz(tclk / (top + 1))})")
    elif mode[3] == "fast":
        lines.append(f"Fast PWM: {fmt_hz(tclk / (top + 1))}, TOP = {top}")
    else:
        lines.append(f"PWM phase-correct: {fmt_hz(tclk / (2 * max(top, 1)))}, TOP = {top}")
    return "\n".join(lines)


def solve_period(fclk: float, period_s: float, prescalers: list[tuple[int, int]], max_count: int):
    """Return (cs, ocr, actual_period) for a CTC timer, or None."""
    best = None
    for cs, div in prescalers:
        if div <= 0:
            continue
        ticks = round(period_s * fclk / div)
        if 1 <= ticks <= max_count + 1:
            actual = ticks * div / fclk
            err = abs(actual - period_s)
            if best is None or err < best[3] - 1e-15:
                best = (cs, ticks - 1, actual, err)
    return None if best is None else best[:3]


# ============================================================================ uart / twi
def ubrr(cfg: dict) -> tuple[int, float, float]:
    u = cfg["usart"]
    if u["mode"] != "async":
        k = 2                       # synchronous master: f_XCK = fosc / (2 (UBRR + 1))
    else:
        k = 8 if u["u2x"] else 16
    fc = f_cpu(cfg)
    val = max(0, min(4095, round(fc / (k * u["baud"])) - 1))
    actual = fc / (k * (val + 1))
    err = (actual / u["baud"] - 1) * 100
    return val, actual, err


def twi_bitrate(fcpu: int, hz: int) -> tuple[int, int, float]:
    for twps in range(4):
        pres = 4 ** twps
        twbr = round((fcpu / hz - 16) / (2 * pres))
        if 0 <= twbr <= 255:
            actual = fcpu / (16 + 2 * twbr * pres)
            return twbr, twps, actual
    return 255, 3, fcpu / (16 + 2 * 255 * 64)


def adc_div(cfg: dict) -> int:
    p = cfg["adc"]["presc"]
    if p:
        return p
    fc = f_cpu(cfg)
    for d in (2, 4, 8, 16, 32, 64, 128):
        if fc / d <= 200_000:
            return d
    return 128


# ============================================================================ pin claims
def pin_claims(cfg: dict) -> dict[str, list[tuple[str, str]]]:
    """pin -> [(function, kind)] ; kind in out/in/analog/hw/sys."""
    dev = DEVICES[cfg["device"]]
    mega = dev["family"] == "mega"
    claims: dict[str, list[tuple[str, str]]] = {}

    def claim(pin: str, func: str, kind: str) -> None:
        claims.setdefault(pin, []).append((func, kind))

    # --- system
    src = cfg["clock"]["source"]
    x1, x2 = dev["xtal_pins"]
    if src in ("xtal", "xtal_fs", "lfxtal"):
        claim(x1, "XTAL1", "sys")
        claim(x2, "XTAL2", "sys")
    elif src == "ext":
        claim(x1, "CLKI" if not mega else "XTAL1 (clk ngoài)", "sys")
    if cfg["clock"]["ckout"]:
        claim(dev["clko_pin"], "CLKO", "sys")
    if not cfg["fuse"]["rstdisbl"]:
        claim(dev["reset_pin"], "RESET", "sys")

    # --- external interrupts
    ex = cfg["exti"]
    if ex["int0"]:
        claim("PD2" if mega else "PB2", "INT0", "in")
    if mega and ex["int1"]:
        claim("PD3", "INT1", "in")

    # --- timer0
    t0 = cfg["t0"]
    oc0a, oc0b, t0pin = ("PD6", "PD5", "PD4") if mega else ("PB0", "PB1", "PB2")
    if t0["cs"] in (6, 7):
        claim(t0pin, "T0", "in")
    if t0["coma"]:
        claim(oc0a, "OC0A", "out")
    if t0["comb"]:
        claim(oc0b, "OC0B", "out")

    # --- timer1
    t1 = cfg["t1"]
    if mega:
        if t1["cs"] in (6, 7):
            claim("PD5", "T1", "in")
        if t1["coma"]:
            claim("PB1", "OC1A", "out")
        if t1["comb"]:
            claim("PB2", "OC1B", "out")
        if t1["capt"]:
            claim("PB0", "ICP1", "in")
        t2 = cfg["t2"]
        if t2["async"]:
            claim("PB6", "TOSC1", "sys")
            claim("PB7", "TOSC2", "sys")
        if t2["coma"]:
            claim("PB3", "OC2A", "out")
        if t2["comb"]:
            claim("PD3", "OC2B", "out")
    else:
        if t1["coma"]:
            claim("PB1", "OC1A", "out")
            if t1["mode"] == "pwm" and t1["coma"] == 1:
                claim("PB0", "OC1A#", "out")
        if t1["comb"]:
            claim("PB4", "OC1B", "out")
            if t1["mode"] == "pwm" and t1["comb"] == 1:
                claim("PB3", "OC1B#", "out")

    # --- serial
    if mega:
        u = cfg["usart"]
        if u["rx"]:
            claim("PD0", "RXD", "hw")
        if u["tx"]:
            claim("PD1", "TXD", "hw")
        if (u["rx"] or u["tx"]) and u["mode"] == "sync_master":
            claim("PD4", "XCK", "out")
        elif (u["rx"] or u["tx"]) and u["mode"] == "sync_slave":
            claim("PD4", "XCK", "in")
        s = cfg["spi"]
        if s["en"]:
            if s["master"]:
                claim("PB3", "MOSI", "out")
                claim("PB5", "SCK", "out")
                claim("PB4", "MISO", "hw")
                claim("PB2", "SS (giữ output)", "out")
            else:
                claim("PB3", "MOSI", "hw")
                claim("PB5", "SCK", "hw")
                claim("PB4", "MISO", "out")
                claim("PB2", "SS", "hw")
        if cfg["twi"]["en"]:
            claim("PC4", "SDA", "hw")
            claim("PC5", "SCL", "hw")
    else:
        m = cfg["usi"]["mode"]
        if m == "spi_master":
            claim("PB1", "DO", "out")
            claim("PB2", "USCK", "out")
            claim("PB0", "DI", "in")
        elif m == "spi_slave":
            claim("PB1", "DO", "out")
            claim("PB2", "USCK", "in")
            claim("PB0", "DI", "in")
        elif m == "i2c_master":
            claim("PB0", "SDA (USI)", "hw")
            claim("PB2", "SCL (USI)", "hw")

    # --- analog
    a = cfg["adc"]
    if a["en"]:
        for ch in a["channels"]:
            pin = dev["adc_pins"].get(ch)
            if pin and pin in cfg["pins"]:
                claim(pin, f"ADC{ch}", "analog")
        if not mega and a["ref"] in (1, 7):
            claim("PB0", "AREF", "analog")
    ac = cfg["ac"]
    if ac["en"]:
        ain0, ain1 = ("PD6", "PD7") if mega else ("PB0", "PB1")
        if ac["pos"] == "ain0":
            claim(ain0, "AIN0", "analog")
        if ac["neg"] < 0:
            claim(ain1, "AIN1", "analog")
        else:
            pin = dev["adc_pins"].get(ac["neg"])
            if pin and pin in cfg["pins"]:
                claim(pin, f"ADC{ac['neg']} (AC-)", "analog")
    return claims


def effective_pin(cfg: dict, pin: str, claims: dict | None = None) -> tuple[int, int, str]:
    """Return (ddr_bit, port_bit, note) after peripheral overrides."""
    claims = pin_claims(cfg) if claims is None else claims
    p = cfg["pins"][pin]
    mode = p["mode"]
    ddr = 1 if mode in ("out0", "out1") else 0
    port = 1 if mode in ("in_pu", "out1") else 0
    note = ""
    for func, kind in claims.get(pin, []):
        note = func
        if kind == "out":
            ddr = 1
            if mode not in ("out0", "out1"):
                port = 0
        elif kind == "in":
            ddr = 0
            if mode not in ("in", "in_pu"):
                port = 0
        elif kind == "analog":
            ddr, port = 0, 0
        elif kind in ("hw", "sys"):
            ddr, port = 0, 0
    return ddr, port, note


# ============================================================================ warnings
LABEL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def warnings(cfg: dict) -> list[str]:
    dev = DEVICES[cfg["device"]]
    mega = dev["family"] == "mega"
    w: list[str] = []
    fc = f_cpu(cfg)
    if fc > dev["max_hz"]:
        w.append(f"F_CPU = {fmt_hz(fc)} vượt quá giới hạn {fmt_hz(dev['max_hz'])} của chip.")
    if mega and fc > 16_000_000:
        w.append("Bản automotive ATmega328P chỉ đảm bảo 16 MHz (4.5–5.5 V).")
    for pin, cl in pin_claims(cfg).items():
        if len(cl) > 1:
            w.append(f"Xung đột chân {pin}: " + ", ".join(f for f, _k in cl))
    pkg = dev["packages"][cfg["package"]]
    for pin, c in cfg["pins"].items():
        if c["label"] and not LABEL_RE.match(c["label"]):
            w.append(f"Label '{c['label']}' của {pin} không phải tên C hợp lệ.")
        if pin not in pkg:
            w.append(f"{pin} không có trên gói {cfg['package']}.")
    labels = [c["label"] for c in cfg["pins"].values() if c["label"]]
    for lab in set(labels):
        if labels.count(lab) > 1:
            w.append(f"Label '{lab}' bị trùng.")
    if cfg["output"]["target"] == "arduino":
        w += arduino_warnings(cfg)
    f = cfg["fuse"]
    if f["rstdisbl"]:
        w.append("RSTDISBL: chân RESET thành I/O – sẽ KHÔNG nạp ISP được nữa (cần HV programmer).")
    if not f["spien"]:
        w.append("SPIEN tắt: mất khả năng nạp ISP.")
    if f["dwen"]:
        w.append("DWEN bật: debugWIRE chiếm chân RESET, ISP bị khoá cho tới khi tắt dW.")
    if f["wdton"] and cfg["wdt"]["mode"] in ("off", "int"):
        w.append("Fuse WDTON đang bật: watchdog luôn ở chế độ reset, cấu hình WDT bị bỏ qua.")
    if cfg["adc"]["en"]:
        aclk = fc / adc_div(cfg)
        if not (50_000 <= aclk <= 200_000) and not cfg["adc"]["adlar"]:
            w.append(f"Clock ADC = {fmt_hz(aclk)} (khuyến nghị 50–200 kHz cho 10-bit).")
        if aclk > 1_000_000:
            w.append("Clock ADC > 1 MHz – kết quả không đáng tin.")
    if cfg["ac"]["en"] and cfg["ac"]["neg"] >= 0 and cfg["adc"]["en"]:
        w.append("AC dùng ADC multiplexer (ACME) chỉ hoạt động khi ADC tắt (ADEN = 0).")
    if mega:
        u = cfg["usart"]
        if (u["rx"] or u["tx"]) and u["mode"] != "sync_slave":
            _v, _a, err = ubrr(cfg)
            if u["mode"] == "sync_master" and u["baud"] > fc / 2:
                w.append(f"USART đồng bộ: XCK tối đa fosc/2 = {fmt_hz(fc / 2)}.")
            elif abs(err) > 2.0 and u["mode"] == "async":
                w.append(f"Sai số baud USART = {err:+.1f}% (> 2%). Thử bật U2X hoặc đổi thạch anh.")
        if cfg["twi"]["en"] and cfg["twi"]["role"] == "slave":
            a = cfg["twi"]["addr"]
            if a < 0x08 or a > 0x77:
                w.append(f"TWI slave: địa chỉ 0x{a:02X} nằm trong vùng dành riêng (dùng 0x08–0x77).")
        if cfg["twi"]["en"] and cfg["twi"]["role"] == "master":
            twbr, _ps, actual = twi_bitrate(fc, cfg["twi"]["hz"])
            if abs(actual - cfg["twi"]["hz"]) / cfg["twi"]["hz"] > 0.1:
                w.append(f"TWI: không đạt {fmt_hz(cfg['twi']['hz'])}, thực tế {fmt_hz(actual)}.")
        if cfg["t2"]["async"] and cfg["clock"]["source"] in ("xtal", "xtal_fs", "lfxtal", "ext"):
            w.append("Timer2 async (TOSC) cần chip chạy RC nội – PB6/PB7 đang dùng cho thạch anh.")
    else:
        t1 = cfg["t1"]
        if t1["clk"] == "pck32" and cfg["clock"]["source"] == "pll":
            w.append("Không dùng được LSM (PCK 32 MHz) khi clock hệ thống là PLL.")
        if t1["clk"] != "sync" and fc > 0 and cfg["clock"]["source"] not in ("pll", "int8"):
            w.append("PLL lấy nguồn từ RC nội 8 MHz; nên dùng khi clock chip là RC nội/PLL.")
        if cfg["usi"]["mode"] == "i2c_master" and fc < 1_000_000:
            w.append("USI I2C: F_CPU quá thấp cho tốc độ bus đã chọn.")
    return w


def board_hz(cfg: dict) -> int:
    for fqbn, _t, hz in ARDUINO_BOARDS[cfg["device"]]:
        if fqbn == cfg["output"]["fqbn"]:
            return hz
    return 0


def arduino_warnings(cfg: dict) -> list[str]:
    """Conflicts between the generated code and the Arduino core."""
    w: list[str] = []
    mega = DEVICES[cfg["device"]]["family"] == "mega"
    bhz = board_hz(cfg)
    if bhz and bhz != f_cpu(cfg):
        w.append(f"Arduino: board đã chọn chạy {fmt_hz(bhz)} nhưng cấu hình clock cho {fmt_hz(f_cpu(cfg))} "
                 "– chỉnh lại Chip & Clock hoặc đổi board.")
    if cfg["clock"]["clkpr"]:
        w.append("Arduino: ghi CLKPR lúc chạy làm sai millis()/delay()/Serial.")
    t0 = cfg["t0"]
    if t0["ovf"]:
        w.append("Arduino: core đã dùng ISR TIMER0_OVF (millis) → bật ngắt Overflow Timer0 sẽ lỗi khi biên dịch.")
    elif any(t0[k] for k in ("cs", "coma", "comb", "compa", "compb")):
        w.append("Arduino: Timer0 phục vụ millis()/delay(); cấu hình lại Timer0 làm sai thời gian.")
    if mega:
        u = cfg["usart"]
        if u["rx"] or u["tx"]:
            w.append("Arduino: không dùng Serial cùng lúc với USART do CodeWizard sinh"
                     + (" (trùng ISR USART_RX/UDRE)." if (u["rxie"] or u["udrie"]) else "."))
        if cfg["twi"]["en"]:
            w.append("Arduino: không dùng thư viện Wire cùng lúc với TWI do CodeWizard sinh.")
        if cfg["spi"]["en"]:
            w.append("Arduino: nếu dùng thư viện SPI thì không bật SPI ở đây.")
    if cfg["t1"]["cs"] or (mega and cfg["t2"]["cs"]):
        w.append("Arduino: analogWrite() trên các chân của Timer1/Timer2 sẽ không đúng khi đổi cấu hình timer.")
    return w

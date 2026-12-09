"""CubeMX-like 'click a pin, pick its function': map alternate functions to config changes."""

from __future__ import annotations

from typing import Callable

from .devices import DEVICES
from .model import pin_claims

Action = Callable[[dict, bool], None]


def _pwm8(key: str, ch: str) -> Action:
    def f(c: dict, on: bool) -> None:
        t = c[key]
        t["com" + ch] = 2 if on else 0
        if on:
            if t["wgm"] in (0, 2):
                t["wgm"] = 3          # Fast PWM 0xFF
            if t["cs"] == 0:
                t["cs"] = 3 if key != "t2" else 4   # clk/64
    return f


def _pwm16(ch: str) -> Action:
    def f(c: dict, on: bool) -> None:
        t = c["t1"]
        t["com" + ch] = 2 if on else 0
        if on:
            if t["wgm"] in (0, 4, 12):
                t["wgm"] = 14         # Fast PWM, TOP = ICR1
                if t["icr"] == 0:
                    t["icr"] = 0x03FF
            if t["cs"] == 0:
                t["cs"] = 2
    return f


def _pwm_t85(ch: str, compl: bool = False) -> Action:
    def f(c: dict, on: bool) -> None:
        t = c["t1"]
        t["com" + ch] = (1 if compl else 2) if on else 0
        if on:
            t["mode"] = "pwm"
            if t["cs"] == 0:
                t["cs"] = 4
    return f


def _set(path: tuple, on_val, off_val) -> Action:
    def f(c: dict, on: bool) -> None:
        d = c
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = on_val if on else off_val
    return f


def _adc(ch: int) -> Action:
    def f(c: dict, on: bool) -> None:
        a = c["adc"]
        if on:
            a["en"] = True
            if ch not in a["channels"]:
                a["channels"] = sorted(a["channels"] + [ch])
        else:
            a["channels"] = [x for x in a["channels"] if x != ch]
    return f


def _spi(c: dict, on: bool) -> None:
    c["spi"]["en"] = on


def _usi(mode: str) -> Action:
    def f(c: dict, on: bool) -> None:
        c["usi"]["mode"] = mode if on else "off"
    return f


def _ext_clk(key: str) -> Action:
    def f(c: dict, on: bool) -> None:
        c[key]["cs"] = 7 if on else 0
    return f


def _ac(which: str) -> Action:
    def f(c: dict, on: bool) -> None:
        ac = c["ac"]
        if on:
            ac["en"] = True
            if which == "AIN0":
                ac["pos"] = "ain0"
            else:
                ac["neg"] = -1
        else:
            if which == "AIN0":
                ac["pos"] = "bg"
            else:
                ac["en"] = False
    return f


def _xtal(c: dict, on: bool) -> None:
    c["clock"]["source"] = "xtal" if on else "int8"


def _pcint(pin: str) -> Action:
    def f(c: dict, on: bool) -> None:
        c["pins"][pin]["pcint"] = on
    return f


def actions_for(cfg: dict, pin: str) -> list[tuple[str, bool, Action]]:
    """[(function name, currently active, action(cfg, enable))] for the pin context menu."""
    dev = DEVICES[cfg["device"]]
    mega = dev["family"] == "mega"
    active = {f.split(" ")[0] for f, _k in pin_claims(cfg).get(pin, [])}
    out: list[tuple[str, bool, Action]] = []
    for func in dev["alt"].get(pin, []):
        act: Action | None = None
        name = func
        if func.startswith("PCINT"):
            out.append((f"{func} (ngắt đổi mức)", cfg["pins"][pin]["pcint"], _pcint(pin)))
            continue
        if func.startswith("ADC"):
            ch = int(func[3:])
            act, name = _adc(ch), f"{func} (ADC)"
            out.append((name, cfg["adc"]["en"] and ch in cfg["adc"]["channels"], act))
            continue
        if func in ("XTAL1", "XTAL2"):
            act, name = _xtal, f"{func} (thạch anh)"
        elif func in ("TOSC1", "TOSC2"):
            act, name = _set(("t2", "async"), True, False), f"{func} (Timer2 32.768 kHz)"
        elif func == "CLKO":
            act, name = _set(("clock", "ckout"), True, False), "CLKO (fuse CKOUT)"
        elif func == "RESET":
            continue
        elif func == "INT0":
            act = _set(("exti", "int0"), True, False)
        elif func == "INT1":
            act = _set(("exti", "int1"), True, False)
        elif func in ("OC0A", "OC0B"):
            act, name = _pwm8("t0", func[-1].lower()), f"{func} (PWM Timer0)"
        elif func in ("OC2A", "OC2B"):
            act, name = _pwm8("t2", func[-1].lower()), f"{func} (PWM Timer2)"
        elif func in ("OC1A", "OC1B"):
            if mega:
                act, name = _pwm16(func[-1].lower()), f"{func} (PWM Timer1)"
            else:
                act, name = _pwm_t85(func[-1].lower()), f"{func} (PWM Timer1)"
        elif func in ("OC1A#", "OC1B#"):
            act, name = _pwm_t85(func[2].lower(), compl=True), f"{func} (PWM bù Timer1)"
        elif func == "T0":
            act, name = _ext_clk("t0"), "T0 (clock ngoài Timer0)"
        elif func == "T1":
            act, name = _ext_clk("t1"), "T1 (clock ngoài Timer1)"
        elif func == "ICP1":
            act, name = _set(("t1", "capt"), True, False), "ICP1 (Input capture)"
        elif func == "RXD":
            act, name = _set(("usart", "rx"), True, False), "RXD (USART)"
        elif func == "TXD":
            act, name = _set(("usart", "tx"), True, False), "TXD (USART)"
        elif func == "XCK":
            def _xck(c: dict, on: bool) -> None:
                c["usart"]["mode"] = "sync_master" if on else "async"
                if on and not (c["usart"]["rx"] or c["usart"]["tx"]):
                    c["usart"]["tx"] = True
            act, name = _xck, "XCK (USART đồng bộ)"
        elif func in ("MOSI", "MISO", "SCK", "SS"):
            if mega:
                act, name = _spi, f"{func} (SPI)"
            else:
                continue
        elif func in ("DI", "DO", "USCK"):
            act, name = _usi("spi_master"), f"{func} (USI SPI)"
        elif func in ("SDA", "SCL"):
            if mega:
                act, name = _set(("twi", "en"), True, False), f"{func} (TWI/I2C)"
            else:
                act, name = _usi("i2c_master"), f"{func} (USI I2C)"
        elif func in ("AIN0", "AIN1"):
            act, name = _ac(func), f"{func} (Analog comparator)"
        elif func == "AREF":
            act, name = _set(("adc", "ref"), 1, 0), "AREF (Vref ngoài)"
        elif func == "dW":
            continue
        if act is None:
            continue
        is_on = any(a.startswith(func) for a in active)
        if func in ("XTAL1", "XTAL2"):
            is_on = cfg["clock"]["source"] in ("xtal", "xtal_fs", "lfxtal")
        out.append((name, is_on, act))
    return out

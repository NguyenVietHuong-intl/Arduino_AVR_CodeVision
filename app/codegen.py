"""C code generator for AVR-GCC (Microchip Studio / avr-libc).

Register writes list every bit explicitly, CodeWizard style:
    TCCR0A = (1<<COM0A1) | (0<<COM0A0) | ... ;
"""

from __future__ import annotations

import datetime as _dt
import re
import unicodedata

from .i18n import _
from .devices import CS_STD, CS_T2, DEVICES, WGM_8BIT, WGM_T1, WDT_TIMEOUTS, pcint_number
from .model import (
    SPI_DIVS, adc_div, cksel_sut, f_cpu, fmt_hz, fmt_time, fuses, pin_claims, effective_pin,
    source_hz, twi_bitrate, ubrr, t8_info, t1_info, warnings,
)


def _a(s: str) -> str:
    """ASCII-only text for generated code comments (Vietnamese without accents)."""
    s = s.replace("µ", "u").replace("–", "-").replace("→", "->").replace("≤", "<=").replace("·", ".")
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))
    return s.encode("ascii", "replace").decode("ascii")


def bits(reg: str, pairs: list[tuple[str, int]]) -> str:
    return f"{reg} = " + " | ".join(f"({int(v)}<<{n})" for n, v in pairs) + ";"


def h8(v: int) -> str:
    return f"0x{v & 0xFF:02X}"


MODULES = {   # module -> (file stem, title)
    "main": ("main", "Clock & GPIO"),
    "exti": ("exti", "External / pin change interrupts"),
    "timer": ("timer", "Timer/Counters"),
    "usart": ("usart", "USART0"),
    "spi": ("spi", "SPI"),
    "i2c": ("i2c", "TWI (I2C)"),
    "usi": ("usi", "USI"),
    "adc": ("adc", "ADC"),
    "acomp": ("acomp", "Analog comparator"),
    "wdt": ("wdt", "Watchdog"),
    "power": ("power", "Sleep / power reduction"),
}


def sketch_name(cfg: dict) -> str:
    n = re.sub(r"[^A-Za-z0-9_]", "_", cfg["project"]["name"].strip()) or "sketch"
    return n if not n[0].isdigit() else "s_" + n


class _Part:
    def __init__(self) -> None:
        self.globals: list[str] = []
        self.helpers: list[str] = []
        self.isrs: list[tuple[str, list[str]]] = []
        self.inits: list[tuple[str, str, list[str]]] = []


class Generator:
    def __init__(self, cfg: dict) -> None:
        self.cfg = cfg
        self.dev = DEVICES[cfg["device"]]
        self.mega = self.dev["family"] == "mega"
        self.fcpu = f_cpu(cfg)
        self.claims = pin_claims(cfg)
        out = cfg.get("output", {})
        self.ino = out.get("target", "gcc") == "arduino"
        self.split = bool(out.get("split", False))
        self.parts: dict[str, _Part] = {m: _Part() for m in MODULES}
        self.mod = "main"
        self.loop_tail: list[str] = []

    # current-module lists (so the gen_* methods can simply append)
    @property
    def globals(self) -> list[str]:
        return self.parts[self.mod].globals

    @globals.setter
    def globals(self, v: list[str]) -> None:
        self.parts[self.mod].globals = v

    @property
    def helpers(self) -> list[str]:
        return self.parts[self.mod].helpers

    @helpers.setter
    def helpers(self, v: list[str]) -> None:
        self.parts[self.mod].helpers = v

    # ------------------------------------------------------------------ utils
    def isr(self, vec: str, body: list[str] | None = None) -> None:
        self.parts[self.mod].isrs.append((vec, body or []))

    def init(self, name: str, title: str, body: list[str]) -> None:
        self.parts[self.mod].inits.append((name, title, body))

    def _isr_head(self, vec: str) -> str:
        return f"ISR({vec})"

    # ------------------------------------------------------------------ sections
    def gen_clock(self) -> None:
        div = self.cfg["clock"]["clkpr"]
        if not div:
            return
        cps = div.bit_length() - 1
        b = [("CLKPS3", (cps >> 3) & 1), ("CLKPS2", (cps >> 2) & 1), ("CLKPS1", (cps >> 1) & 1), ("CLKPS0", cps & 1)]
        body = [f"/* System clock prescaler: {fmt_hz(source_hz(self.cfg))} / {div} = {fmt_hz(self.fcpu)} */"]
        body += ["CLKPR = (1<<CLKPCE);", bits("CLKPR", [("CLKPCE", 0)] + b)]
        self.init("clock_init", "System clock prescaler", body)

    def gen_gpio(self) -> None:
        body: list[str] = []
        for port, n in self.dev["ports"].items():
            ddr_pairs, port_pairs, desc_d, desc_s = [], [], [], []
            for i in reversed(range(n)):
                pin = f"P{port}{i}"
                d, p, note = effective_pin(self.cfg, pin, self.claims)
                ddr_pairs.append((f"DD{port}{i}", d))
                port_pairs.append((f"PORT{port}{i}", p))
                lab = self.cfg["pins"][pin]["label"]
                tag = _(note) or lab
                desc_d.append(f"Bit{i}={'Out' if d else 'In'}" + (f"({tag})" if tag else ""))
                desc_s.append(f"Bit{i}=" + (str(p) if d else ("P" if p else "T")))
            body += [
                f"/* Port {port}: {' '.join(desc_d)} */",
                bits(f"DDR{port}", ddr_pairs),
                f"/* State: {' '.join(desc_s)} */",
                bits(f"PORT{port}", port_pairs),
                "",
            ]
        self.init("gpio_init", "Input/Output Ports", body[:-1])

    def gen_labels(self) -> list[str]:
        out: list[str] = []
        for pin, c in self.cfg["pins"].items():
            lab = c["label"].strip()
            if not lab:
                continue
            port, bit = pin[1], int(pin[2])
            L = lab.upper()
            out += [
                f"/* {lab} -> {pin} */",
                f"#define {L}_PORT      PORT{port}",
                f"#define {L}_DDR       DDR{port}",
                f"#define {L}_PINREG    PIN{port}",
                f"#define {L}_BIT       {bit}",
                f"#define {L}_HIGH()    (PORT{port} |= (1<<{bit}))",
                f"#define {L}_LOW()     (PORT{port} &= ~(1<<{bit}))",
                f"#define {L}_TOGGLE()  (PIN{port} = (1<<{bit}))",
                f"#define {L}_READ()    ((PIN{port} >> {bit}) & 1)",
                "",
            ]
        return out

    def _unused(self, used: bool) -> bool:
        return self.cfg.get("compact", True) and not used

    def gen_exti(self) -> None:
        ex = self.cfg["exti"]
        if self._unused(ex["int0"] or (self.mega and ex["int1"]) or any(p["pcint"] for p in self.cfg["pins"].values())):
            return
        sense_txt = {0: "Low level", 1: "Any change", 2: "Falling edge", 3: "Rising edge"}
        body: list[str] = []
        if self.mega:
            s0, s1 = ex["int0_sense"], ex["int1_sense"]
            body += [
                f"/* INT0: {'On, ' + sense_txt[s0] if ex['int0'] else 'Off'}; "
                f"INT1: {'On, ' + sense_txt[s1] if ex['int1'] else 'Off'} */",
                bits("EICRA", [("ISC11", s1 >> 1 if ex["int1"] else 0), ("ISC10", s1 & 1 if ex["int1"] else 0),
                               ("ISC01", s0 >> 1 if ex["int0"] else 0), ("ISC00", s0 & 1 if ex["int0"] else 0)]),
                bits("EIMSK", [("INT1", ex["int1"]), ("INT0", ex["int0"])]),
                bits("EIFR", [("INTF1", 1), ("INTF0", 1)]),
            ]
            if ex["int0"]:
                self.isr("INT0_vect")
            if ex["int1"]:
                self.isr("INT1_vect")
            # pin change groups
            groups = {"B": (0, "PCMSK0", "PCINT0_vect"), "C": (1, "PCMSK1", "PCINT1_vect"),
                      "D": (2, "PCMSK2", "PCINT2_vect")}
            pcie = {}
            for port, (g, reg, vec) in groups.items():
                pairs, on = [], 0
                for i in reversed(range(self.dev["ports"][port])):
                    pin = f"P{port}{i}"
                    en = int(self.cfg["pins"][pin]["pcint"])
                    pairs.append((f"PCINT{pcint_number(self.dev, pin)}", en))
                    on |= en
                pcie[g] = on
                body.append(bits(reg, pairs))
                if on:
                    self.isr(vec)
            body += [
                f"/* Pin change interrupt groups: PCIE2(PD)={pcie[2]} PCIE1(PC)={pcie[1]} PCIE0(PB)={pcie[0]} */",
                bits("PCICR", [("PCIE2", pcie[2]), ("PCIE1", pcie[1]), ("PCIE0", pcie[0])]),
                bits("PCIFR", [("PCIF2", 1), ("PCIF1", 1), ("PCIF0", 1)]),
            ]
        else:
            s0 = ex["int0_sense"] if ex["int0"] else 0
            pairs, on = [], 0
            for i in reversed(range(6)):
                en = int(self.cfg["pins"][f"PB{i}"]["pcint"])
                pairs.append((f"PCINT{i}", en))
                on |= en
            body += [
                f"/* INT0 (PB2): {'On, ' + sense_txt[s0] if ex['int0'] else 'Off'} */",
                "MCUCR = (MCUCR & ~((1<<ISC01) | (1<<ISC00))) | "
                f"(({s0 >> 1})<<ISC01) | (({s0 & 1})<<ISC00);",
                bits("PCMSK", pairs),
                bits("GIMSK", [("INT0", ex["int0"]), ("PCIE", on)]),
                bits("GIFR", [("INTF0", 1), ("PCIF", 1)]),
            ]
            if ex["int0"]:
                self.isr("INT0_vect")
            if on:
                self.isr("PCINT0_vect")
        self.init("ext_int_init", "External / Pin change interrupts", body)

    # ------------------------------------------------------------------ timers
    def _t8(self, key: str, n: str) -> None:
        t = self.cfg[key]
        if self._unused(any(t[k] for k in ("cs", "coma", "comb", "ovf", "compa", "compb"))):
            return
        table = CS_T2 if key == "t2" else CS_STD
        wgm = t["wgm"]
        mode = next(m for m in WGM_8BIT if m[0] == wgm)
        cs_txt = next(s for v, s, _d in table if v == t["cs"])
        body = [f"/* Clock: {_a(_(cs_txt))}; Mode: {_a(_(mode[1]))} */"]
        for line in t8_info(self.cfg, key).splitlines():
            body.append(f"/* {_a(_(line))} */")
        if key == "t2":
            body.append(bits("ASSR", [("EXCLK", 0), ("AS2", t["async"])]))
        body += [
            bits(f"TCCR{n}A", [(f"COM{n}A1", t["coma"] >> 1), (f"COM{n}A0", t["coma"] & 1),
                               (f"COM{n}B1", t["comb"] >> 1), (f"COM{n}B0", t["comb"] & 1),
                               (f"WGM{n}1", (wgm >> 1) & 1), (f"WGM{n}0", wgm & 1)]),
            f"TCNT{n} = {h8(t['tcnt'])};",
            f"OCR{n}A = {h8(t['ocra'])};",
            f"OCR{n}B = {h8(t['ocrb'])};",
            bits(f"TCCR{n}B", [(f"WGM{n}2", (wgm >> 2) & 1), (f"CS{n}2", (t["cs"] >> 2) & 1),
                               (f"CS{n}1", (t["cs"] >> 1) & 1), (f"CS{n}0", t["cs"] & 1)]),
        ]
        if key == "t2" and t["async"]:
            body.append("while (ASSR & ((1<<TCN2UB) | (1<<OCR2AUB) | (1<<OCR2BUB) | (1<<TCR2AUB) | (1<<TCR2BUB)));")
        ie = [(f"OCIE{n}B", t["compb"]), (f"OCIE{n}A", t["compa"]), (f"TOIE{n}", t["ovf"])]
        if self.mega:
            body.append(bits(f"TIFR{n}", [(f"OCF{n}B", 1), (f"OCF{n}A", 1), (f"TOV{n}", 1)]))
            body.append(bits(f"TIMSK{n}", ie))
        else:
            body.append(f"TIFR = (1<<OCF{n}A) | (1<<OCF{n}B) | (1<<TOV{n});")
            body.append(f"TIMSK = (TIMSK & ~((1<<OCIE{n}A) | (1<<OCIE{n}B) | (1<<TOIE{n}))) | "
                        + " | ".join(f"({int(v)}<<{b})" for b, v in ie) + ";")
        self.init(f"timer{n}_init", f"Timer/Counter {n}", body)
        if t["ovf"]:
            reload = [f"TCNT{n} = {h8(t['tcnt'])};   /* reload */"] if (mode[3] == "normal" and t["tcnt"]) else []
            self.isr(f"TIMER{n}_OVF_vect", reload)
        if t["compa"]:
            self.isr(f"TIMER{n}_COMPA_vect")
        if t["compb"]:
            self.isr(f"TIMER{n}_COMPB_vect")

    def gen_t1_mega(self) -> None:
        t = self.cfg["t1"]
        if self._unused(any(t[k] for k in ("cs", "coma", "comb", "ovf", "compa", "compb", "capt"))):
            return
        wgm = t["wgm"]
        mode = next(m for m in WGM_T1 if m[0] == wgm)
        cs_txt = next(s for v, s, _d in CS_STD if v == t["cs"])
        body = [f"/* Clock: {_a(_(cs_txt))}; Mode: {_a(_(mode[1]))} */"]
        for line in t1_info(self.cfg).splitlines():
            body.append(f"/* {_a(_(line))} */")

        def w16(reg: str, v: int) -> list[str]:
            return [f"{reg}H = {h8(v >> 8)};", f"{reg}L = {h8(v)};"]

        body += [
            bits("TCCR1A", [("COM1A1", t["coma"] >> 1), ("COM1A0", t["coma"] & 1),
                            ("COM1B1", t["comb"] >> 1), ("COM1B0", t["comb"] & 1),
                            ("WGM11", (wgm >> 1) & 1), ("WGM10", wgm & 1)]),
            *w16("TCNT1", t["tcnt"]), *w16("ICR1", t["icr"]),
            *w16("OCR1A", t["ocra"]), *w16("OCR1B", t["ocrb"]),
            bits("TCCR1B", [("ICNC1", t["icnc"]), ("ICES1", t["ices"]), ("WGM13", (wgm >> 3) & 1),
                            ("WGM12", (wgm >> 2) & 1), ("CS12", (t["cs"] >> 2) & 1),
                            ("CS11", (t["cs"] >> 1) & 1), ("CS10", t["cs"] & 1)]),
            bits("TIFR1", [("ICF1", 1), ("OCF1B", 1), ("OCF1A", 1), ("TOV1", 1)]),
            bits("TIMSK1", [("ICIE1", t["capt"]), ("OCIE1B", t["compb"]), ("OCIE1A", t["compa"]),
                            ("TOIE1", t["ovf"])]),
        ]
        self.init("timer1_init", "Timer/Counter 1", body)
        if t["ovf"]:
            reload = []
            if mode[3] == "normal" and t["tcnt"]:
                reload = ["/* reload */", *w16("TCNT1", t["tcnt"])]
            self.isr("TIMER1_OVF_vect", reload)
        if t["capt"]:
            self.globals.append("volatile unsigned int icr1_value;   /* last input capture */")
            self.isr("TIMER1_CAPT_vect", ["icr1_value = ICR1L;", "icr1_value |= (unsigned int)ICR1H << 8;"])
        if t["compa"]:
            self.isr("TIMER1_COMPA_vect")
        if t["compb"]:
            self.isr("TIMER1_COMPB_vect")

    def gen_t1_tiny(self) -> None:
        t = self.cfg["t1"]
        if self._unused(any(t[k] for k in ("cs", "coma", "comb", "ovf", "compa", "compb"))):
            return
        clk_txt = {"sync": "CK (system clock)", "pck64": "PCK 64 MHz (PLL)", "pck32": "PCK 32 MHz (PLL, LSM)"}[t["clk"]]
        div = (1 << (t["cs"] - 1)) if t["cs"] else 0
        body = [f"/* Clock: {clk_txt}{' / ' + str(div) if div else ', stopped'}; Mode: {t['mode']} */"]
        for line in t1_info(self.cfg).splitlines():
            body.append(f"/* {_a(_(line))} */")
        if t["clk"] != "sync":
            lsm = 1 if t["clk"] == "pck32" else 0
            body += [
                "/* Start PLL and switch Timer1 to asynchronous PCK */",
                bits("PLLCSR", [("LSM", lsm), ("PCKE", 0), ("PLLE", 1)]),
                "_delay_us(100);",
                "while (!(PLLCSR & (1<<PLOCK)));",
                "PLLCSR |= (1<<PCKE);",
            ]
        pwm = t["mode"] == "pwm"
        pwma = int(pwm and t["coma"] != 0)
        pwmb = int(pwm and t["comb"] != 0)
        ctc = int(t["mode"] == "ctc")
        cs = t["cs"]
        body += [
            f"TCNT1 = {h8(t['tcnt'])};",
            f"OCR1A = {h8(t['ocra'])};",
            f"OCR1B = {h8(t['ocrb'])};",
            f"OCR1C = {h8(t['ocrc'])};",
            bits("GTCCR", [("PWM1B", pwmb), ("COM1B1", t["comb"] >> 1), ("COM1B0", t["comb"] & 1)]),
            bits("TCCR1", [("CTC1", ctc), ("PWM1A", pwma), ("COM1A1", t["coma"] >> 1), ("COM1A0", t["coma"] & 1),
                           ("CS13", (cs >> 3) & 1), ("CS12", (cs >> 2) & 1), ("CS11", (cs >> 1) & 1),
                           ("CS10", cs & 1)]),
            "TIFR = (1<<OCF1A) | (1<<OCF1B) | (1<<TOV1);",
            "TIMSK = (TIMSK & ~((1<<OCIE1A) | (1<<OCIE1B) | (1<<TOIE1))) | "
            f"(({int(t['compa'])})<<OCIE1A) | (({int(t['compb'])})<<OCIE1B) | (({int(t['ovf'])})<<TOIE1);",
        ]
        self.init("timer1_init", "Timer/Counter 1", body)
        if t["ovf"]:
            reload = [f"TCNT1 = {h8(t['tcnt'])};   /* reload */"] if (t["mode"] == "normal" and t["tcnt"]) else []
            self.isr("TIMER1_OVF_vect", reload)
        if t["compa"]:
            self.isr("TIMER1_COMPA_vect")
        if t["compb"]:
            self.isr("TIMER1_COMPB_vect")

    # ------------------------------------------------------------------ serial
    def gen_usart(self) -> None:
        u = self.cfg["usart"]
        if not (u["rx"] or u["tx"]):
            return
        val, actual, err = ubrr(self.cfg)
        ucsz = {5: 0, 6: 1, 7: 2, 8: 3, 9: 7}[u["bits"]]
        par = {0: "N", 2: "E", 3: "O"}[u["parity"]]
        sync = u["mode"] != "async"
        xck_master = u["mode"] == "sync_master"
        if sync:
            mode_txt = ("synchronous master, XCK (PD4) output" if xck_master
                        else "synchronous slave, clock from XCK (PD4) input")
            mode_txt += f", data {'sampled on falling' if u['ucpol'] else 'changed on rising'} XCK edge"
            baud_txt = (f"/* XCK: {u['baud']} Hz (UBRR = {val}, actual {actual:.0f} Hz, error {err:+.2f}%) */"
                        if xck_master else "/* Bit rate set by the external XCK clock (max fosc/4) */")
        else:
            mode_txt = f"asynchronous {'double speed' if u['u2x'] else 'normal'}"
            baud_txt = f"/* Baud: {u['baud']} (UBRR = {val}, actual {actual:.0f}, error {err:+.2f}%) */"
        body = [
            f"/* USART0: {u['bits']}{par}{u['stop']}, Rx {'On' if u['rx'] else 'Off'}, "
            f"Tx {'On' if u['tx'] else 'Off'}, {mode_txt} */",
            baud_txt,
            bits("UCSR0A", [("RXC0", 0), ("TXC0", 0), ("UDRE0", 0), ("FE0", 0), ("DOR0", 0), ("UPE0", 0),
                            ("U2X0", u["u2x"] and not sync), ("MPCM0", 0)]),
            bits("UCSR0B", [("RXCIE0", u["rxie"] and u["rx"]), ("TXCIE0", u["txie"]), ("UDRIE0", u["udrie"]),
                            ("RXEN0", u["rx"]), ("TXEN0", u["tx"]), ("UCSZ02", ucsz >> 2), ("RXB80", 0),
                            ("TXB80", 0)]),
            bits("UCSR0C", [("UMSEL01", 0), ("UMSEL00", int(sync)), ("UPM01", u["parity"] >> 1),
                            ("UPM00", u["parity"] & 1), ("USBS0", u["stop"] == 2), ("UCSZ01", (ucsz >> 1) & 1),
                            ("UCSZ00", ucsz & 1), ("UCPOL0", int(sync and u["ucpol"]))]),
            f"UBRR0H = {h8(val >> 8)};",
            f"UBRR0L = {h8(val)};",
        ]
        if u["printf"] and u["tx"]:
            body += ["fdev_setup_stream(&usart_stdout, usart_stream_putc, NULL, _FDEV_SETUP_WRITE);",
                     "stdout = &usart_stdout;"]
        self.init("usart_init", "USART0", body)

        if u["tx"]:
            self.helpers += [
                "/* Send one byte (blocking) */",
                "void usart_putc(char c)",
                "{",
                "    while (!(UCSR0A & (1<<UDRE0)));",
                "    UDR0 = c;",
                "}",
                "",
                "/* Send a zero-terminated string */",
                "void usart_puts(const char *s)",
                "{",
                "    while (*s) usart_putc(*s++);",
                "}",
                "",
            ]
            if u["printf"]:
                self.helpers += [
                    "/* printf() output goes to USART0 */",
                    "static int usart_stream_putc(char c, FILE *stream)",
                    "{",
                    "    (void)stream;",
                    "    if (c == '\\n') usart_putc('\\r');",
                    "    usart_putc(c);",
                    "    return 0;",
                    "}",
                    "static FILE usart_stdout;",
                    "",
                ]
        if u["rx"] and u["rxie"]:
            size = u["rxbuf"]
            self.globals += [
                f"#define RX_BUFFER_SIZE {size}",
                "static volatile char rx_buffer[RX_BUFFER_SIZE];",
                "static volatile unsigned char rx_wr_index, rx_rd_index, rx_counter;",
                "volatile unsigned char rx_buffer_overflow;",
            ]
            self.isr("USART_RX_vect", [
                "char status = UCSR0A;",
                "char data = UDR0;",
                "if ((status & ((1<<FE0) | (1<<UPE0) | (1<<DOR0))) == 0)",
                "{",
                "    rx_buffer[rx_wr_index++] = data;",
                "    if (rx_wr_index == RX_BUFFER_SIZE) rx_wr_index = 0;",
                "    if (++rx_counter == RX_BUFFER_SIZE)",
                "    {",
                "        rx_counter = 0;",
                "        rx_buffer_overflow = 1;",
                "    }",
                "}",
            ])
            self.helpers += [
                "/* Number of received bytes waiting in the buffer */",
                "unsigned char usart_available(void)",
                "{",
                "    return rx_counter;",
                "}",
                "",
                "/* Read one byte from the Rx buffer (blocking) */",
                "char usart_getc(void)",
                "{",
                "    char data;",
                "    while (rx_counter == 0);",
                "    data = rx_buffer[rx_rd_index++];",
                "    if (rx_rd_index == RX_BUFFER_SIZE) rx_rd_index = 0;",
                "    cli();",
                "    --rx_counter;",
                "    sei();",
                "    return data;",
                "}",
                "",
            ]
        elif u["rx"]:
            self.helpers += [
                "/* Read one byte (blocking, polling) */",
                "char usart_getc(void)",
                "{",
                "    while (!(UCSR0A & (1<<RXC0)));",
                "    return UDR0;",
                "}",
                "",
            ]
        if u["txie"]:
            self.isr("USART_TX_vect")
        if u["udrie"]:
            self.isr("USART_UDRE_vect")

    def gen_spi(self) -> None:
        s = self.cfg["spi"]
        if not s["en"]:
            return
        spr, x2 = SPI_DIVS[s["div"]]
        cpol, cpha = s["mode"] >> 1, s["mode"] & 1
        rate = fmt_hz(self.fcpu / s["div"])
        body = [
            f"/* SPI {'Master' if s['master'] else 'Slave'}, mode {s['mode']}, "
            f"{'LSB' if s['lsb'] else 'MSB'} first, SCK = fosc/{s['div']} = {rate} */",
            bits("SPCR", [("SPIE", s["ie"]), ("SPE", 1), ("DORD", s["lsb"]), ("MSTR", s["master"]),
                          ("CPOL", cpol), ("CPHA", cpha), ("SPR1", spr >> 1), ("SPR0", spr & 1)]),
            bits("SPSR", [("SPI2X", x2)]),
        ]
        self.init("spi_init", "SPI", body)
        if s["ie"]:
            self.globals.append("volatile unsigned char spi_rx_data;")
            self.isr("SPI_STC_vect", ["spi_rx_data = SPDR;"])
        else:
            self.helpers += [
                "/* Full-duplex SPI byte transfer (polling) */",
                "unsigned char spi_transfer(unsigned char data)",
                "{",
                "    SPDR = data;",
                "    while (!(SPSR & (1<<SPIF)));",
                "    return SPDR;",
                "}",
                "",
            ]

    def gen_twi(self) -> None:
        tw = self.cfg["twi"]
        if not tw["en"]:
            return
        if tw["role"] == "slave":
            self._twi_slave(tw)
            return
        twbr, twps, actual = twi_bitrate(self.fcpu, tw["hz"])
        body = [
            f"/* TWI master, SCL = {fmt_hz(actual)} (TWBR = {twbr}, prescaler = {4 ** twps}) */",
        ]
        if tw["pullup"]:
            body.append("PORTC |= (1<<PORTC4) | (1<<PORTC5);   /* weak internal pull-ups on SDA/SCL */")
        body += [
            bits("TWSR", [("TWPS1", twps >> 1), ("TWPS0", twps & 1)]),
            f"TWBR = {h8(twbr)};",
            bits("TWCR", [("TWINT", 0), ("TWEA", 0), ("TWSTA", 0), ("TWSTO", 0), ("TWWC", 0), ("TWEN", 1),
                          ("TWIE", 0)]),
        ]
        self.init("i2c_init", "TWI (I2C) master", body)
        self.helpers += [
            "/* I2C start + address. addr_rw = (7-bit address << 1) | R/W. Returns 1 if ACKed */",
            "unsigned char i2c_start(unsigned char addr_rw)",
            "{",
            "    unsigned char st;",
            "    TWCR = (1<<TWINT) | (1<<TWSTA) | (1<<TWEN);",
            "    while (!(TWCR & (1<<TWINT)));",
            "    st = TWSR & 0xF8;",
            "    if (st != 0x08 && st != 0x10) return 0;",
            "    TWDR = addr_rw;",
            "    TWCR = (1<<TWINT) | (1<<TWEN);",
            "    while (!(TWCR & (1<<TWINT)));",
            "    st = TWSR & 0xF8;",
            "    return (st == 0x18 || st == 0x40);",
            "}",
            "",
            "/* Send one byte, returns 1 if ACKed */",
            "unsigned char i2c_write(unsigned char data)",
            "{",
            "    TWDR = data;",
            "    TWCR = (1<<TWINT) | (1<<TWEN);",
            "    while (!(TWCR & (1<<TWINT)));",
            "    return (TWSR & 0xF8) == 0x28;",
            "}",
            "",
            "/* Read one byte; ack = 1 to request more bytes, 0 for the last byte */",
            "unsigned char i2c_read(unsigned char ack)",
            "{",
            "    TWCR = (1<<TWINT) | (1<<TWEN) | (ack ? (1<<TWEA) : 0);",
            "    while (!(TWCR & (1<<TWINT)));",
            "    return TWDR;",
            "}",
            "",
            "void i2c_stop(void)",
            "{",
            "    TWCR = (1<<TWINT) | (1<<TWSTO) | (1<<TWEN);",
            "    while (TWCR & (1<<TWSTO));",
            "}",
            "",
        ]

    def _twi_slave(self, tw: dict) -> None:
        addr = tw["addr"] & 0x7F
        n = tw["bufsize"]
        body = [
            f"/* TWI slave, own address 0x{addr:02X} (7-bit), general call {'On' if tw['gc'] else 'Off'} */",
            "/* The master's clock is used: no bit rate setting needed (fosc >= 16 x SCL) */",
        ]
        if tw["pullup"]:
            body.append("PORTC |= (1<<PORTC4) | (1<<PORTC5);   /* weak internal pull-ups on SDA/SCL */")
        body += [
            f"TWAR = (0x{addr:02X}<<1) | ({int(tw['gc'])}<<TWGCE);",
            "TWAMR = 0x00;",
            bits("TWCR", [("TWINT", 1), ("TWEA", 1), ("TWSTA", 0), ("TWSTO", 0), ("TWWC", 0), ("TWEN", 1),
                          ("TWIE", 1)]),
        ]
        self.init("i2c_init", "TWI (I2C) slave", body)
        self.globals += [
            f"#define TWI_BUFFER_SIZE {n}",
            "volatile unsigned char twi_rx_buf[TWI_BUFFER_SIZE];   /* data written by the master */",
            "volatile unsigned char twi_tx_buf[TWI_BUFFER_SIZE];   /* data the master reads */",
            "volatile unsigned char twi_rx_count;                  /* bytes in the last write */",
            "volatile unsigned char twi_rx_done;                   /* 1 = a write finished (STOP) */",
            "volatile unsigned char twi_tx_count;                  /* bytes read in the last read */",
            "static volatile unsigned char twi_index;",
        ]
        self.isr("TWI_vect", [
            "unsigned char ack = 1;",
            "switch (TWSR & 0xF8)",
            "{",
            "case 0x60: case 0x68:          /* own SLA+W received, ACK returned */",
            "case 0x70: case 0x78:          /* general call received */",
            "    twi_index = 0;",
            "    break;",
            "case 0x80: case 0x90:          /* data received, ACK returned */",
            "    if (twi_index < TWI_BUFFER_SIZE) twi_rx_buf[twi_index++] = TWDR;",
            "    ack = (twi_index < TWI_BUFFER_SIZE);",
            "    break;",
            "case 0x88: case 0x98:          /* data received, NACK returned (buffer full) */",
            "    break;",
            "case 0xA0:                     /* STOP or repeated START */",
            "    twi_rx_count = twi_index;",
            "    twi_rx_done = 1;",
            "    break;",
            "case 0xA8: case 0xB0:          /* own SLA+R received: send first byte */",
            "    twi_index = 0;",
            "    /* fall through */",
            "case 0xB8:                     /* data sent, ACK received: send next byte */",
            "    TWDR = (twi_index < TWI_BUFFER_SIZE) ? twi_tx_buf[twi_index] : 0xFF;",
            "    twi_index++;",
            "    break;",
            "case 0xC0: case 0xC8:          /* master ended the read */",
            "    twi_tx_count = twi_index;",
            "    break;",
            "case 0x00:                     /* bus error: release the bus */",
            "    TWCR = (1<<TWINT) | (1<<TWSTO) | (1<<TWEA) | (1<<TWEN) | (1<<TWIE);",
            "    return;",
            "default:",
            "    break;",
            "}",
            "TWCR = (1<<TWINT) | ((ack ? 1 : 0)<<TWEA) | (1<<TWEN) | (1<<TWIE);",
        ])

    def gen_usi(self) -> None:
        u = self.cfg["usi"]
        m = u["mode"]
        if m == "off":
            return
        if m == "spi_master":
            cs0 = u["spi_mode"]
            body = [
                f"/* USI three-wire master (SPI mode {cs0}), software clocked: DO=PB1 DI=PB0 USCK=PB2 */",
                bits("USICR", [("USISIE", 0), ("USIOIE", 0), ("USIWM1", 0), ("USIWM0", 1), ("USICS1", 1),
                               ("USICS0", cs0), ("USICLK", 1), ("USITC", 0)]),
            ]
            self.init("usi_init", "USI (SPI master)", body)
            self.helpers += [
                "/* Full-duplex SPI byte transfer through USI */",
                "unsigned char usi_spi_transfer(unsigned char data)",
                "{",
                "    USIDR = data;",
                "    USISR = (1<<USIOIF);",
                "    while (!(USISR & (1<<USIOIF)))",
                f"        USICR = (1<<USIWM0) | (1<<USICS1) | ({cs0}<<USICS0) | (1<<USICLK) | (1<<USITC);",
                "    return USIDR;",
                "}",
                "",
            ]
        elif m == "spi_slave":
            cs0 = u["spi_mode"]
            body = [
                f"/* USI three-wire slave (SPI mode {cs0}): DO=PB1 DI=PB0 USCK=PB2 */",
                bits("USICR", [("USISIE", 0), ("USIOIE", u["ovfie"]), ("USIWM1", 0), ("USIWM0", 1),
                               ("USICS1", 1), ("USICS0", cs0), ("USICLK", 0), ("USITC", 0)]),
                "USISR = (1<<USIOIF);",
            ]
            self.init("usi_init", "USI (SPI slave)", body)
            if u["ovfie"]:
                self.globals.append("volatile unsigned char usi_rx_data;")
                self.isr("USI_OVF_vect", ["usi_rx_data = USIDR;", "USISR = (1<<USIOIF);",
                                          "/* load next byte to send: USIDR = ...; */"])
        else:  # i2c master
            hz = u["i2c_hz"]
            t2, t4 = (5, 4) if hz <= 100_000 else (2, 1)
            body = [
                f"/* USI two-wire (I2C) master, ~{fmt_hz(hz)}: SDA=PB0 SCL=PB2 */",
                "PORTB |= (1<<PORTB0) | (1<<PORTB2);",
                "DDRB  |= (1<<DDB0) | (1<<DDB2);",
                "USIDR = 0xFF;",
                bits("USICR", [("USISIE", 0), ("USIOIE", 0), ("USIWM1", 1), ("USIWM0", 0), ("USICS1", 1),
                               ("USICS0", 0), ("USICLK", 1), ("USITC", 0)]),
                "USISR = (1<<USISIF) | (1<<USIOIF) | (1<<USIPF) | (1<<USIDC);",
            ]
            self.init("usi_init", "USI (I2C master)", body)
            self.globals += [
                f"#define USI_I2C_T2  {t2}   /* us, SCL low period  */",
                f"#define USI_I2C_T4  {t4}   /* us, SCL high period */",
                "#define USISR_8BIT  ((1<<USISIF) | (1<<USIOIF) | (1<<USIPF) | (1<<USIDC) | (0x0<<USICNT0))",
                "#define USISR_1BIT  ((1<<USISIF) | (1<<USIOIF) | (1<<USIPF) | (1<<USIDC) | (0xE<<USICNT0))",
            ]
            self.helpers += [
                "static unsigned char usi_i2c_xfer(unsigned char usisr)",
                "{",
                "    unsigned char data;",
                "    USISR = usisr;",
                "    do",
                "    {",
                "        _delay_us(USI_I2C_T2);",
                "        USICR = (1<<USIWM1) | (1<<USICS1) | (1<<USICLK) | (1<<USITC);   /* SCL high */",
                "        while (!(PINB & (1<<PINB2)));",
                "        _delay_us(USI_I2C_T4);",
                "        USICR = (1<<USIWM1) | (1<<USICS1) | (1<<USICLK) | (1<<USITC);   /* SCL low */",
                "    } while (!(USISR & (1<<USIOIF)));",
                "    _delay_us(USI_I2C_T2);",
                "    data = USIDR;",
                "    USIDR = 0xFF;",
                "    DDRB |= (1<<DDB0);",
                "    return data;",
                "}",
                "",
                "void usi_i2c_start(void)",
                "{",
                "    PORTB |= (1<<PORTB2);",
                "    while (!(PINB & (1<<PINB2)));",
                "    _delay_us(USI_I2C_T2);",
                "    PORTB &= ~(1<<PORTB0);",
                "    _delay_us(USI_I2C_T4);",
                "    PORTB &= ~(1<<PORTB2);",
                "    PORTB |= (1<<PORTB0);",
                "}",
                "",
                "/* Send one byte, returns 1 if ACKed */",
                "unsigned char usi_i2c_write(unsigned char data)",
                "{",
                "    PORTB &= ~(1<<PORTB2);",
                "    USIDR = data;",
                "    usi_i2c_xfer(USISR_8BIT);",
                "    DDRB &= ~(1<<DDB0);",
                "    return (usi_i2c_xfer(USISR_1BIT) & 0x01) == 0;",
                "}",
                "",
                "/* Read one byte; ack = 1 to request more bytes, 0 for the last byte */",
                "unsigned char usi_i2c_read(unsigned char ack)",
                "{",
                "    unsigned char data;",
                "    DDRB &= ~(1<<DDB0);",
                "    data = usi_i2c_xfer(USISR_8BIT);",
                "    USIDR = ack ? 0x00 : 0xFF;",
                "    usi_i2c_xfer(USISR_1BIT);",
                "    return data;",
                "}",
                "",
                "void usi_i2c_stop(void)",
                "{",
                "    PORTB &= ~(1<<PORTB0);",
                "    PORTB |= (1<<PORTB2);",
                "    while (!(PINB & (1<<PINB2)));",
                "    _delay_us(USI_I2C_T4);",
                "    PORTB |= (1<<PORTB0);",
                "    _delay_us(USI_I2C_T2);",
                "}",
                "",
                "/* Probe an address (7-bit). Returns 1 if a device answers */",
                "unsigned char usi_i2c_probe(unsigned char addr7)",
                "{",
                "    unsigned char ok;",
                "    usi_i2c_start();",
                "    ok = usi_i2c_write(addr7 << 1);",
                "    usi_i2c_stop();",
                "    return ok;",
                "}",
                "",
            ]

    # ------------------------------------------------------------------ analog
    def gen_adc(self) -> None:
        a = self.cfg["adc"]
        if not a["en"]:
            return
        div = adc_div(self.cfg)
        adps = {2: 1, 4: 2, 8: 3, 16: 4, 32: 5, 64: 6, 128: 7}[div]
        ref = a["ref"]
        ref_txt = next(t for v, t in self.dev["adc_ref"] if v == ref)
        first = a["channels"][0] if a["channels"] else 0
        if self.mega:
            vref = [("REFS1", (ref >> 1) & 1), ("REFS0", ref & 1), ("ADLAR", a["adlar"])]
        else:
            vref = [("REFS1", (ref >> 1) & 1), ("REFS0", ref & 1), ("ADLAR", a["adlar"]),
                    ("REFS2", (ref >> 2) & 1)]
        vref_expr = " | ".join(f"({int(v)}<<{n})" for n, v in vref)
        trig_txt = next(t for v, t in self.dev["adc_trig"] if v == a["trig"])
        body = [
            f"/* ADC clock: {fmt_hz(self.fcpu / div)} (fosc/{div}); Vref: {_a(_(ref_txt))}; "
            f"{'8-bit (ADCH)' if a['adlar'] else '10-bit'} */",
            f"/* Auto trigger: {'On, ' + trig_txt if a['auto'] else 'Off'} */",
            f"ADMUX = ADC_VREF_TYPE | ({first} & 0x0F);",
            bits("ADCSRA", [("ADEN", 1), ("ADSC", 0), ("ADATE", a["auto"]), ("ADIF", 1), ("ADIE", a["ie"]),
                            ("ADPS2", adps >> 2), ("ADPS1", (adps >> 1) & 1), ("ADPS0", adps & 1)]),
            bits("ADCSRB", [("ACME", 0), ("ADTS2", a["trig"] >> 2), ("ADTS1", (a["trig"] >> 1) & 1),
                            ("ADTS0", a["trig"] & 1)]),
        ]
        if a["didr"]:
            if self.mega:
                pairs = [(f"ADC{c}D", int(c in a["channels"])) for c in range(5, -1, -1)]
            else:
                order = [0, 2, 3, 1]  # bits 5..2 = ADC0D ADC2D ADC3D ADC1D
                pairs = [(f"ADC{c}D", int(c in a["channels"])) for c in order]
            body.append("/* Digital input buffers off on analog pins */")
            body.append(bits("DIDR0", pairs))
        if a["auto"] and a["trig"] == 0:
            body.append("ADCSRA |= (1<<ADSC);   /* start free running */")
        self.init("adc_init", "ADC", body)
        self.globals.insert(0, f"#define ADC_VREF_TYPE ({vref_expr})")
        rtype = "unsigned char" if a["adlar"] else "unsigned int"
        res = "ADCH" if a["adlar"] else "ADCW"
        if a["ie"]:
            self.globals.append(f"volatile {rtype} adc_data;   /* last conversion result */")
            self.isr("ADC_vect", [f"adc_data = {res};"])
            if not a["auto"]:
                self.helpers += [
                    "/* Start one conversion; result arrives in adc_data (ADC interrupt) */",
                    "void adc_start(unsigned char adc_input)",
                    "{",
                    "    ADMUX = ADC_VREF_TYPE | (adc_input & 0x0F);",
                    "    ADCSRA |= (1<<ADSC);",
                    "}",
                    "",
                ]
        elif not a["auto"]:
            self.helpers += [
                f"/* Read the conversion result ({'8' if a['adlar'] else '10'}-bit) of one channel */",
                f"{rtype} read_adc(unsigned char adc_input)",
                "{",
                "    ADMUX = ADC_VREF_TYPE | (adc_input & 0x0F);",
                "    _delay_us(10);                  /* input settling */",
                "    ADCSRA |= (1<<ADSC);",
                "    while ((ADCSRA & (1<<ADIF)) == 0);",
                "    ADCSRA |= (1<<ADIF);",
                f"    return {res};",
                "}",
                "",
            ]

    def gen_ac(self) -> None:
        ac = self.cfg["ac"]
        if not ac["en"]:
            body = ["/* Analog Comparator: Off (saves power) */",
                    bits("ACSR", [("ACD", 1), ("ACBG", 0), ("ACO", 0), ("ACI", 0), ("ACIE", 0)]
                         + ([("ACIC", 0)] if self.mega else []) + [("ACIS1", 0), ("ACIS0", 0)])]
            self.init("analog_comp_init", "Analog Comparator", body)
            return
        mode = ac["mode"]
        mode_txt = {0: "output toggle", 2: "falling output edge", 3: "rising output edge"}[mode]
        neg = "AIN1" if ac["neg"] < 0 else f"ADC{ac['neg']}"
        pos = "AIN0" if ac["pos"] == "ain0" else "Bandgap 1.1V"
        pairs = [("ACD", 0), ("ACBG", ac["pos"] == "bg"), ("ACO", 0), ("ACI", 1), ("ACIE", 0)]
        if self.mega:
            pairs.append(("ACIC", ac["icp"]))
        pairs += [("ACIS1", mode >> 1), ("ACIS0", mode & 1)]
        body = [f"/* Analog Comparator: + = {pos}, - = {neg}, interrupt on {mode_txt} */", bits("ACSR", pairs)]
        if ac["neg"] >= 0:
            body += ["ADCSRB |= (1<<ACME);   /* negative input from ADC multiplexer (ADC must be off) */",
                     f"ADMUX = (ADMUX & 0xF0) | {ac['neg']};"]
        if ac["didr"]:
            ain0 = int(ac["pos"] == "ain0")
            ain1 = int(ac["neg"] < 0)
            if self.mega:
                body.append(bits("DIDR1", [("AIN1D", ain1), ("AIN0D", ain0)]))
            elif ain0 or ain1:
                body.append(f"DIDR0 |= ({ain1}<<AIN1D) | ({ain0}<<AIN0D);")
        if ac["ie"]:
            body.append("ACSR |= (1<<ACIE);")
        self.init("analog_comp_init", "Analog Comparator", body)
        self.globals.append("#define AC_OUTPUT()  ((ACSR & (1<<ACO)) != 0)")
        if ac["ie"]:
            self.isr("ANALOG_COMP_vect" if self.mega else "ANA_COMP_vect")

    # ------------------------------------------------------------------ system
    def gen_wdt(self) -> None:
        w = self.cfg["wdt"]
        reg = self.dev["wdt_reg"]
        to = w["to"]
        ie = int(w["mode"] in ("int", "intreset"))
        we = int(w["mode"] in ("reset", "intreset"))
        to_txt = next(t for v, t in WDT_TIMEOUTS if v == to)
        mode_txt = {"off": "Off", "int": "Interrupt", "reset": "System reset",
                    "intreset": "Interrupt then reset"}[w["mode"]]
        body = [
            f"/* Watchdog: {mode_txt}" + ("" if w["mode"] == "off" else f", time-out {to_txt}") + " */",
            '__asm__ __volatile__ ("wdr");',
            "MCUSR &= ~(1<<WDRF);",
            f"{reg} |= (1<<WDCE) | (1<<WDE);",
            bits(reg, [("WDIF", 0), ("WDIE", ie), ("WDP3", (to >> 3) & 1 if w["mode"] != "off" else 0),
                       ("WDCE", 0), ("WDE", we), ("WDP2", (to >> 2) & 1 if w["mode"] != "off" else 0),
                       ("WDP1", (to >> 1) & 1 if w["mode"] != "off" else 0),
                       ("WDP0", to & 1 if w["mode"] != "off" else 0)]),
        ]
        self.init("watchdog_init", "Watchdog Timer", body)
        if ie:
            extra = [f"/* WDIE is cleared by hardware; set it again to stay in interrupt mode: {reg} |= (1<<WDIE); */"]
            self.isr("WDT_vect", extra)
        if we:
            self.loop_tail.append('__asm__ __volatile__ ("wdr");   /* feed the watchdog */')

    def gen_power(self) -> None:
        p = self.cfg["power"]
        if p["prr"]:
            c = self.cfg
            if self.mega:
                pairs = [
                    ("PRTWI", not c["twi"]["en"]),
                    ("PRTIM2", c["t2"]["cs"] == 0 and not c["t2"]["async"]),
                    ("PRTIM0", c["t0"]["cs"] == 0 and not self.ino),
                    ("PRTIM1", c["t1"]["cs"] == 0),
                    ("PRSPI", not c["spi"]["en"]),
                    ("PRUSART0", not (c["usart"]["rx"] or c["usart"]["tx"]) and not self.ino),
                    ("PRADC", not c["adc"]["en"] and not c["ac"]["en"]),
                ]
            else:
                pairs = [
                    ("PRTIM1", c["t1"]["cs"] == 0),
                    ("PRTIM0", c["t0"]["cs"] == 0 and not self.ino),
                    ("PRUSI", c["usi"]["mode"] == "off"),
                    ("PRADC", not c["adc"]["en"] and not c["ac"]["en"]),
                ]
            self.init("power_init", "Power reduction (clocks of unused peripherals off)", [bits("PRR", pairs)])
        mode = p["sleep"]
        if mode == "none":
            return
        if self.mega:
            sm = {"idle": 0, "adc": 1, "pwr_down": 2, "pwr_save": 3, "standby": 6, "ext_standby": 7}[mode]
            self.helpers += [
                f"/* Enter sleep mode: {mode} (wake-up by an enabled interrupt) */",
                "void enter_sleep(void)",
                "{",
                "    " + bits("SMCR", [("SM2", sm >> 2), ("SM1", (sm >> 1) & 1), ("SM0", sm & 1), ("SE", 1)]),
                '    __asm__ __volatile__ ("sleep");',
                "    SMCR &= ~(1<<SE);",
                "}",
                "",
            ]
        else:
            sm = {"idle": 0, "adc": 1, "pwr_down": 2}[mode]
            self.helpers += [
                f"/* Enter sleep mode: {mode} (wake-up by an enabled interrupt) */",
                "void enter_sleep(void)",
                "{",
                "    MCUCR = (MCUCR & ~((1<<SM1) | (1<<SM0))) | "
                f"(({sm >> 1})<<SM1) | (({sm & 1})<<SM0) | (1<<SE);",
                '    __asm__ __volatile__ ("sleep");',
                "    MCUCR &= ~(1<<SE);",
                "}",
                "",
            ]

    # ------------------------------------------------------------------ assemble
    def _run_gens(self) -> None:
        steps = [("main", self.gen_clock), ("main", self.gen_gpio), ("exti", self.gen_exti),
                 ("timer", lambda: self._t8("t0", "0"))]
        if self.mega:
            steps += [("timer", self.gen_t1_mega), ("timer", lambda: self._t8("t2", "2")),
                      ("usart", self.gen_usart), ("spi", self.gen_spi), ("i2c", self.gen_twi)]
        else:
            steps += [("timer", self.gen_t1_tiny), ("usi", self.gen_usi)]
        steps += [("adc", self.gen_adc), ("acomp", self.gen_ac), ("wdt", self.gen_wdt),
                  ("power", self.gen_power)]
        self.order: list[tuple[str, str]] = []
        for mod, fn in steps:
            self.mod = mod
            before = len(self.parts[mod].inits)
            fn()
            for name, _t, _b in self.parts[mod].inits[before:]:
                self.order.append((mod, name))
        self.mod = "main"

    def _stdio(self) -> bool:
        return self.mega and self.cfg["usart"]["printf"] and self.cfg["usart"]["tx"]

    def _banner(self, fname: str) -> list[str]:
        c = self.cfg
        fz = fuses(c)
        clk_txt = _(next(t for k, t, _h in self.dev["clocks"] if k == c["clock"]["source"]))
        if self.ino:
            board = c["output"].get("fqbn", "")
            comp = f"Arduino IDE / arduino-cli, board {board}"
        else:
            comp = "AVR-GCC (Microchip Studio / avr-libc)"
        L = [
            "/*******************************************************",
            f"File    : {fname}",
            f"Project : {c['project']['name'] or 'untitled'}",
            f"Date    : {_dt.date.today().isoformat()}",
        ]
        if c["project"]["author"]:
            L.append(f"Author  : {c['project']['author']}")
        if c["project"]["comment"]:
            L.append(f"Comments: {c['project']['comment']}")
        L += [
            "",
            f"Chip type           : {c['device']} ({c['package']})",
            f"Clock source        : {clk_txt}"
            + (f" {fmt_hz(c['clock']['hz'])}" if c["clock"]["source"] in ("xtal", "xtal_fs", "ext") else ""),
            f"AVR Core Clock      : {fmt_hz(self.fcpu)}",
            f"Fuses               : L=0x{fz['low']:02X} H=0x{fz['high']:02X} E=0x{fz['ext']:02X}",
            f"Memory              : Flash {self.dev['flash'] // 1024}K, SRAM {self.dev['sram']}B, "
            f"EEPROM {self.dev['eeprom']}B",
            f"Compiler            : {comp}",
            "Generated by AVR CodeWizard. Write your code only between",
            "USER CODE BEGIN / END markers: it is kept when you regenerate.",
            "*******************************************************/",
            "",
        ]
        return L

    def _avr_includes(self, with_fcpu: bool, stdio: bool) -> list[str]:
        L: list[str] = []
        if with_fcpu:
            L += ["#ifndef F_CPU", f"#define F_CPU {self.fcpu}UL", "#endif", ""]
        L += ["#include <avr/io.h>", "#include <avr/interrupt.h>", "#include <util/delay.h>"]
        if stdio:
            L.append("#include <stdio.h>")
        return L

    def _fcpu_check(self) -> list[str]:
        if not self.ino:
            return []
        return ["", f"#if F_CPU != {self.fcpu}UL",
                '#warning "F_CPU of the selected board differs from the clock set in AVR CodeWizard"',
                "#endif"]

    @staticmethod
    def _block(name: str, indent: str = "") -> list[str]:
        return [f"{indent}/* USER CODE BEGIN {name} */", "", f"{indent}/* USER CODE END {name} */"]

    def _isr_lines(self, isrs: list[tuple[str, list[str]]]) -> list[str]:
        L: list[str] = []
        for vec, body in isrs:
            L += [f"/* {self.dev['vectors'][vec]} */", self._isr_head(vec), "{"]
            L += ["    " + b if b else "" for b in body]
            L += self._block(vec, "    ") + ["}", ""]
        return L

    def _init_lines(self, inits: list[tuple[str, str, list[str]]], static: bool) -> list[str]:
        L: list[str] = []
        for fn, title, body in inits:
            L += [f"/* {title} */", f"{'static ' if static else ''}void {fn}(void)", "{"]
            for b in body:
                L.append(("    " + b) if b and not b.startswith("#") else b)
            L += ["}", ""]
        return L

    @staticmethod
    def _prototypes(helpers: list[str]) -> list[str]:
        out = []
        for i, line in enumerate(helpers):
            nxt = helpers[i + 1] if i + 1 < len(helpers) else ""
            if (line and line[0].isalpha() and not line.startswith("static") and line.endswith(")")
                    and nxt == "{"):
                out.append(line + ";")
        return out

    def _all(self, attr: str) -> list:
        out: list = []
        for m in MODULES:
            out += getattr(self.parts[m], attr)
        return out

    def _main_body(self) -> list[str]:
        c = self.cfg
        calls = [f"    {fn}();" for _m, fn in self.order]
        has_isr = bool(self._all("isrs"))
        sleep = ["    /* enter_sleep();  -> call to sleep until an interrupt wakes the CPU */"] \
            if c["power"]["sleep"] != "none" else []
        tail = ["        " + t for t in self.loop_tail]
        if self.ino:
            L = ["void setup(void)", "{", *self._block("1", "    "), ""] + calls
            if has_isr:
                L += ["", "    sei();"]
            L += ["", "    /* USER CODE BEGIN 2 */", "", *sleep, "    /* USER CODE END 2 */", "}", "",
                  "void loop(void)", "{", "    /* USER CODE BEGIN WHILE */", "", "    /* USER CODE END WHILE */"]
            L += [t[4:] for t in tail] + ["}", ""]
            return L
        L = ["int main(void)", "{", *self._block("1", "    "), ""] + calls
        if has_isr:
            L += ["", "    /* Global enable interrupts */", "    sei();"]
        L += ["", "    /* USER CODE BEGIN 2 */", "", *sleep, "    /* USER CODE END 2 */", "",
              "    while (1)", "    {", *self._block("WHILE", "        "), *tail, "    }", "}", ""]
        return L

    def main_name(self, sketch: str | None = None) -> str:
        return f"{sketch or sketch_name(self.cfg)}.ino" if self.ino else "main.c"

    # ---- one file -----------------------------------------------------------
    def _single(self, sketch: str | None) -> dict[str, str]:
        name = self.main_name(sketch)
        L = self._banner(name)
        L += self._avr_includes(not self.ino, self._stdio()) + self._fcpu_check()
        L += ["", *self._block("Includes"), ""]
        labels = self.gen_labels()
        if labels:
            L += ["/* ---- Pin labels -------------------------------------------- */", *labels]
        L += [*self._block("Defines"), ""]
        glob = self._all("globals")
        if glob:
            L += ["/* ---- Peripheral globals ------------------------------------ */", *glob, ""]
        L += [*self._block("Variables"), ""]
        L.append("/* ---- Init functions ---------------------------------------- */")
        L += [f"static void {fn}(void);" for _m, fn in self.order]
        L += ["", *self._block("Prototypes"), ""]
        helpers = self._all("helpers")
        if helpers:
            L += ["/* ---- Driver helpers ---------------------------------------- */", *helpers]
        isrs = self._all("isrs")
        if isrs:
            L += ["/* ---- Interrupt service routines ---------------------------- */", *self._isr_lines(isrs)]
        L += [*self._block("0"), ""]
        L += self._main_body()
        inits = {(m, fn): (fn, t, b) for m in MODULES for fn, t, b in self.parts[m].inits}
        L += self._init_lines([inits[k] for k in self.order], static=True)
        L += [*self._block("4"), ""]
        return {name: _a("\n".join(L))}

    # ---- one .c/.h pair per peripheral --------------------------------------
    def _split(self, sketch: str | None) -> dict[str, str]:
        hdr = "board.h" if self.ino else "main.h"
        files: dict[str, str] = {}
        mods = [m for m in MODULES if m != "main" and any(
            getattr(self.parts[m], a) for a in ("globals", "helpers", "isrs", "inits"))]

        # common header
        g = hdr.upper().replace(".", "_") + "_"
        H = self._banner(hdr) + [f"#ifndef {g}", f"#define {g}", ""]
        H += self._avr_includes(not self.ino, False)
        labels = self.gen_labels()
        if labels:
            H += ["", "/* ---- Pin labels -------------------------------------------- */", *labels]
        else:
            H.append("")
        H += [*self._block("Defines"), "", f"#endif /* {g} */", ""]

        # main file
        mp = self.parts["main"]
        name = self.main_name(sketch)
        M = self._banner(name) + [f'#include "{hdr}"'] + [f'#include "{MODULES[m][0]}.h"' for m in mods]
        M += self._fcpu_check()
        M += ["", *self._block("Includes"), "", *mp.globals, *self._block("Variables"), ""]
        M += [f"static void {fn}(void);" for fn, _t, _b in mp.inits]
        M += ["", *self._block("Prototypes"), ""]
        M += mp.helpers + self._isr_lines(mp.isrs)
        M += [*self._block("0"), ""] + self._main_body()
        M += self._init_lines(mp.inits, static=True) + [*self._block("4"), ""]
        files[name] = _a("\n".join(M))
        files[hdr] = _a("\n".join(H))

        for m in mods:
            p = self.parts[m]
            stem, title = MODULES[m]
            gg = f"{stem.upper()}_H_"
            defines = [x for x in p.globals if x.startswith("#define")]
            externs = ["extern " + x.split(";")[0] + ";" for x in p.globals if x.startswith("volatile")]
            h = self._banner(f"{stem}.h") + [f"#ifndef {gg}", f"#define {gg}", "", f'#include "{hdr}"']
            if m == "usart" and self._stdio():
                h.append("#include <stdio.h>")
            h += ["", *defines, "", "#ifdef __cplusplus", 'extern "C" {', "#endif", ""]
            h += externs + [f"void {fn}(void);" for fn, _t, _b in p.inits] + self._prototypes(p.helpers)
            h += ["", *self._block("Prototypes"), "", "#ifdef __cplusplus", "}", "#endif", "",
                  f"#endif /* {gg} */", ""]
            cc = self._banner(f"{stem}.c") + [f"/* {title} */", f'#include "{hdr}"', f'#include "{stem}.h"', ""]
            cc += [*self._block("Includes"), ""]
            body_glob = [x for x in p.globals if not x.startswith("#define")]
            if body_glob:
                cc += [*body_glob, ""]
            cc += [*self._block("Variables"), ""]
            cc += p.helpers + self._isr_lines(p.isrs) + self._init_lines(p.inits, static=False)
            cc += [*self._block("0"), ""]
            files[f"{stem}.h"] = _a("\n".join(h))
            files[f"{stem}.c"] = _a("\n".join(cc))
        return files

    def build_files(self, sketch: str | None = None) -> dict[str, str]:
        self._run_gens()
        return self._split(sketch) if self.split else self._single(sketch)

    def build(self) -> str:
        return next(iter(self.build_files().values()))


def generate_files(cfg: dict, sketch: str | None = None) -> dict[str, str]:
    """All output files, main file (main.c or <sketch>.ino) first."""
    return Generator(cfg).build_files(sketch)


def generate_main(cfg: dict) -> str:
    return Generator(cfg).build()


# ============================================================================ fuses / makefile
FUSE_BITS = {
    "mega": {
        "low": ["CKDIV8", "CKOUT", "SUT1", "SUT0", "CKSEL3", "CKSEL2", "CKSEL1", "CKSEL0"],
        "high": ["RSTDISBL", "DWEN", "SPIEN", "WDTON", "EESAVE", "BOOTSZ1", "BOOTSZ0", "BOOTRST"],
        "ext": ["-", "-", "-", "-", "-", "BODLEVEL2", "BODLEVEL1", "BODLEVEL0"],
    },
    "tiny": {
        "low": ["CKDIV8", "CKOUT", "SUT1", "SUT0", "CKSEL3", "CKSEL2", "CKSEL1", "CKSEL0"],
        "high": ["RSTDISBL", "DWEN", "SPIEN", "WDTON", "EESAVE", "BODLEVEL2", "BODLEVEL1", "BODLEVEL0"],
        "ext": ["-", "-", "-", "-", "-", "-", "-", "SELFPRGEN"],
    },
}


def fuse_report(cfg: dict, programmer: str = "usbasp", port: str = "") -> str:
    dev = DEVICES[cfg["device"]]
    fz = fuses(cfg)
    names = FUSE_BITS[dev["family"]]
    out = [
        f"FUSE – {cfg['device']}   (0 = programmed / bật, 1 = unprogrammed / tắt)",
        "",
        f"  Low  = 0x{fz['low']:02X}",
        f"  High = 0x{fz['high']:02X}",
        f"  Ext  = 0x{fz['ext']:02X}",
        "",
    ]
    for key, title in (("low", "Low fuse"), ("high", "High fuse"), ("ext", "Extended fuse")):
        out.append(f"{title} 0x{fz[key]:02X}:")
        for i, n in enumerate(names[key]):
            b = (fz[key] >> (7 - i)) & 1
            if n == "-":
                continue
            out.append(f"   bit{7 - i}  {n:<10} = {b}  {'(programmed)' if b == 0 else ''}")
        out.append("")
    clk = next(t for k, t, _h in dev["clocks"] if k == cfg["clock"]["source"])
    out += [
        f"Clock: {clk}" + (f" = {fmt_hz(cfg['clock']['hz'])}" if cfg['clock']['source'] in ('xtal', 'xtal_fs', 'ext') else ""),
        f"CKSEL = {fz['cksel']:04b}, SUT = {fz['sut']:02b}, CKDIV8 = {'bật (/8)' if cfg['clock']['ckdiv8'] else 'tắt'}",
        f"F_CPU = {fmt_hz(f_cpu(cfg))}",
        "",
        "Lệnh avrdude ghi fuse:",
        f"  avrdude -c {programmer} -p {dev['avrdude']}" + (f" -P {port}" if port else "")
        + f" -U lfuse:w:0x{fz['low']:02X}:m -U hfuse:w:0x{fz['high']:02X}:m -U efuse:w:0x{fz['ext']:02X}:m",
        "",
        "Lệnh avrdude nạp chương trình:",
        f"  avrdude -c {programmer} -p {dev['avrdude']}" + (f" -P {port}" if port else "") + " -U flash:w:main.hex:i",
        "",
        "Lưu ý: chip mới xuất xưởng chạy RC 8 MHz /8 (Low = 0x62). Khi đổi sang thạch anh,",
        "phải gắn thạch anh trước rồi mới ghi fuse; nếu ISP chậm hãy giảm tốc (-B 32).",
    ]
    if cfg["fuse"]["rstdisbl"]:
        out.append("!!! RSTDISBL đang bật: sau khi ghi sẽ mất ISP (cần High-Voltage programmer).")
    return "\n".join(out)


def makefile(cfg: dict, programmer: str = "usbasp", port: str = "", sources: list[str] | None = None) -> str:
    dev = DEVICES[cfg["device"]]
    fz = fuses(cfg)
    if sources is None:
        sources = [n for n in generate_files(cfg) if n.endswith(".c")]
    return "\n".join([
        f"# Makefile – {cfg['device']} (generated by AVR CodeWizard)",
        f"MCU      = {dev['mmcu']}",
        f"F_CPU    = {f_cpu(cfg)}UL",
        "TARGET   = main",
        "SRC      = " + " ".join(sources),
        f"PROG     = {programmer}",
        f"PORT     = {port}",
        "",
        "CC       = avr-gcc",
        "OBJCOPY  = avr-objcopy",
        "SIZE     = avr-size",
        "CFLAGS   = -mmcu=$(MCU) -DF_CPU=$(F_CPU) -Os -Wall -std=gnu99 -ffunction-sections -fdata-sections",
        "LDFLAGS  = -mmcu=$(MCU) -Wl,--gc-sections",
        "AVRDUDE  = avrdude -c $(PROG) -p " + dev["avrdude"] + " $(if $(PORT),-P $(PORT),)",
        "",
        "all: $(TARGET).hex",
        "",
        "$(TARGET).elf: $(SRC)",
        "\t$(CC) $(CFLAGS) $(LDFLAGS) -o $@ $(SRC)",
        "\t$(SIZE) --format=avr --mcu=$(MCU) $@",
        "",
        "$(TARGET).hex: $(TARGET).elf",
        "\t$(OBJCOPY) -O ihex -R .eeprom $< $@",
        "",
        "flash: $(TARGET).hex",
        "\t$(AVRDUDE) -U flash:w:$(TARGET).hex:i",
        "",
        "fuses:",
        f"\t$(AVRDUDE) -U lfuse:w:0x{fz['low']:02X}:m -U hfuse:w:0x{fz['high']:02X}:m -U efuse:w:0x{fz['ext']:02X}:m",
        "",
        "clean:",
        "\trm -f $(TARGET).elf $(TARGET).hex",
        "",
        ".PHONY: all flash fuses clean",
        "",
    ])


# ============================================================================ user code
_BLOCK = re.compile(r"/\* USER CODE BEGIN (.+?) \*/(.*?)([ \t]*)/\* USER CODE END \1 \*/", re.S)


def _role(fname: str) -> str:
    if fname == "main.c" or fname.endswith(".ino"):
        return "@main"
    if fname in ("main.h", "board.h"):
        return "@hdr"
    return fname


def merge_project(new: dict[str, str], old: dict[str, str]) -> dict[str, str]:
    """Copy USER CODE blocks from the old files into the new ones.

    Blocks are matched by (file role, block name); ISR blocks (<vector>_vect) are matched by name in
    any file, so code follows an ISR when switching between one file / split files / .ino.
    Blocks that have no place anymore go to block 4 of the main file inside #if 0.
    """
    blocks: dict = {}
    for fn, text in old.items():
        r = _role(fn)
        for m in _BLOCK.finditer(text):
            key = m.group(1) if m.group(1).endswith("_vect") else (r, m.group(1))
            blocks[key] = m.group(2) + m.group(3)
    used: set = set()
    out: dict[str, str] = {}
    for fn, text in new.items():
        r = _role(fn)

        def repl(m: re.Match, r: str = r) -> str:
            name = m.group(1)
            key = name if name.endswith("_vect") else (r, name)
            if key in blocks:
                used.add(key)
                return f"/* USER CODE BEGIN {name} */{blocks[key]}/* USER CODE END {name} */"
            return m.group(0)

        out[fn] = _BLOCK.sub(repl, text)
    lost = [(k if isinstance(k, str) else f"{k[0].lstrip('@')}:{k[1]}", v)
            for k, v in blocks.items() if k not in used and v.strip()]
    main = next((f for f in out if _role(f) == "@main"), None)
    if lost and main:
        extra = ["#if 0  /* code from removed sections, kept by AVR CodeWizard */"]
        for n, v in lost:
            extra += [f"/* ---- {n} ---- */", v.strip("\n")]
        extra += ["#endif"]

        def put4(m: re.Match) -> str:
            if m.group(1) != "4":
                return m.group(0)
            body = (m.group(2) + m.group(3)).rstrip("\n")
            return f"/* USER CODE BEGIN 4 */{body}\n" + "\n".join(extra) + "\n\n/* USER CODE END 4 */"

        out[main] = _BLOCK.sub(put4, out[main])
    return out


def merge_user_code(new_text: str, old_text: str) -> str:
    """Single-file helper kept for compatibility."""
    return merge_project({"main.c": new_text}, {"main.c": old_text})["main.c"]

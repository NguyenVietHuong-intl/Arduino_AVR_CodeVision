"""Device database for ATmega328P and ATtiny85.

All values come from the Atmel datasheets:
  * Atmel-7810 ATmega328P  (pinout fig. 1-1, vectors table 11-1, clock table 8-1,
    timers tables 14-8/15-5/17-8, ADC table 23-x, BODLEVEL table 28-5)
  * Atmel-2586 ATtiny25/45/85 (pinout fig. 1-1, vectors table 9-1, clock table 6-1,
    timer0 table 11-5, timer1 tables 12-x, USI table 15-1, ADC tables 17-3..17-6)
"""

from __future__ import annotations

# ----------------------------------------------------------------------------- pins
M328_ALT = {
    "PB0": ["PCINT0", "CLKO", "ICP1"],
    "PB1": ["PCINT1", "OC1A"],
    "PB2": ["PCINT2", "SS", "OC1B"],
    "PB3": ["PCINT3", "OC2A", "MOSI"],
    "PB4": ["PCINT4", "MISO"],
    "PB5": ["PCINT5", "SCK"],
    "PB6": ["PCINT6", "XTAL1", "TOSC1"],
    "PB7": ["PCINT7", "XTAL2", "TOSC2"],
    "PC0": ["PCINT8", "ADC0"],
    "PC1": ["PCINT9", "ADC1"],
    "PC2": ["PCINT10", "ADC2"],
    "PC3": ["PCINT11", "ADC3"],
    "PC4": ["PCINT12", "ADC4", "SDA"],
    "PC5": ["PCINT13", "ADC5", "SCL"],
    "PC6": ["PCINT14", "RESET"],
    "PD0": ["PCINT16", "RXD"],
    "PD1": ["PCINT17", "TXD"],
    "PD2": ["PCINT18", "INT0"],
    "PD3": ["PCINT19", "OC2B", "INT1"],
    "PD4": ["PCINT20", "XCK", "T0"],
    "PD5": ["PCINT21", "OC0B", "T1"],
    "PD6": ["PCINT22", "OC0A", "AIN0"],
    "PD7": ["PCINT23", "AIN1"],
}

T85_ALT = {
    "PB0": ["PCINT0", "MOSI", "DI", "SDA", "AIN0", "OC0A", "OC1A#", "AREF"],
    "PB1": ["PCINT1", "MISO", "DO", "AIN1", "OC0B", "OC1A"],
    "PB2": ["PCINT2", "SCK", "USCK", "SCL", "ADC1", "T0", "INT0"],
    "PB3": ["PCINT3", "XTAL1", "CLKI", "OC1B#", "ADC3"],
    "PB4": ["PCINT4", "XTAL2", "CLKO", "OC1B", "ADC2"],
    "PB5": ["PCINT5", "RESET", "ADC0", "dW"],
}

M328_PKG = {
    "PDIP-28": [
        "PC6", "PD0", "PD1", "PD2", "PD3", "PD4", "VCC", "GND", "PB6", "PB7", "PD5", "PD6", "PD7", "PB0",
        "PB1", "PB2", "PB3", "PB4", "PB5", "AVCC", "AREF", "GND", "PC0", "PC1", "PC2", "PC3", "PC4", "PC5",
    ],
    "TQFP-32": [
        "PD3", "PD4", "GND", "VCC", "GND", "VCC", "PB6", "PB7",
        "PD5", "PD6", "PD7", "PB0", "PB1", "PB2", "PB3", "PB4",
        "PB5", "AVCC", "ADC6", "AREF", "GND", "ADC7", "PC0", "PC1",
        "PC2", "PC3", "PC4", "PC5", "PC6", "PD0", "PD1", "PD2",
    ],
}

T85_PKG = {
    "PDIP-8 / SOIC-8": ["PB5", "PB3", "PB4", "GND", "PB0", "PB1", "PB2", "VCC"],
}

# ----------------------------------------------------------------------------- vectors
# avr-libc vector name -> description
M328_VECTORS = {
    "INT0_vect": "External Interrupt 0",
    "INT1_vect": "External Interrupt 1",
    "PCINT0_vect": "Pin Change Interrupt 0 (PB)",
    "PCINT1_vect": "Pin Change Interrupt 1 (PC)",
    "PCINT2_vect": "Pin Change Interrupt 2 (PD)",
    "WDT_vect": "Watchdog Time-out",
    "TIMER2_COMPA_vect": "Timer2 Compare Match A",
    "TIMER2_COMPB_vect": "Timer2 Compare Match B",
    "TIMER2_OVF_vect": "Timer2 Overflow",
    "TIMER1_CAPT_vect": "Timer1 Input Capture",
    "TIMER1_COMPA_vect": "Timer1 Compare Match A",
    "TIMER1_COMPB_vect": "Timer1 Compare Match B",
    "TIMER1_OVF_vect": "Timer1 Overflow",
    "TIMER0_COMPA_vect": "Timer0 Compare Match A",
    "TIMER0_COMPB_vect": "Timer0 Compare Match B",
    "TIMER0_OVF_vect": "Timer0 Overflow",
    "SPI_STC_vect": "SPI Transfer Complete",
    "USART_RX_vect": "USART Rx Complete",
    "USART_UDRE_vect": "USART Data Register Empty",
    "USART_TX_vect": "USART Tx Complete",
    "ADC_vect": "ADC Conversion Complete",
    "EE_READY_vect": "EEPROM Ready",
    "ANALOG_COMP_vect": "Analog Comparator",
    "TWI_vect": "2-wire Serial Interface",
}

T85_VECTORS = {
    "INT0_vect": "External Interrupt 0",
    "PCINT0_vect": "Pin Change Interrupt",
    "TIMER1_COMPA_vect": "Timer1 Compare Match A",
    "TIMER1_OVF_vect": "Timer1 Overflow",
    "TIMER0_OVF_vect": "Timer0 Overflow",
    "EE_RDY_vect": "EEPROM Ready",
    "ANA_COMP_vect": "Analog Comparator",
    "ADC_vect": "ADC Conversion Complete",
    "TIMER1_COMPB_vect": "Timer1 Compare Match B",
    "TIMER0_COMPA_vect": "Timer0 Compare Match A",
    "TIMER0_COMPB_vect": "Timer0 Compare Match B",
    "WDT_vect": "Watchdog Time-out",
    "USI_START_vect": "USI START",
    "USI_OVF_vect": "USI Overflow",
}

# ----------------------------------------------------------------------------- clock
# key -> (text, CKSEL base or None (crystal: computed), nominal Hz or None (user value))
M328_CLOCKS = [
    ("int8", "RC nội 8 MHz (calibrated)", 8_000_000),
    ("int128", "RC nội 128 kHz", 128_000),
    ("xtal", "Thạch anh ngoài (low power, 0.4–16 MHz)", None),
    ("xtal_fs", "Thạch anh ngoài (full swing, 0.4–20 MHz)", None),
    ("lfxtal", "Thạch anh 32.768 kHz (low frequency)", 32_768),
    ("ext", "Clock ngoài vào XTAL1", None),
]

T85_CLOCKS = [
    ("int8", "RC nội 8 MHz (calibrated)", 8_000_000),
    ("pll", "PLL 16 MHz (từ RC nội 8 MHz)", 16_000_000),
    ("int64", "RC nội 6.4 MHz (ATtiny15 compat)", 6_400_000),
    ("int128", "RC nội 128 kHz", 128_000),
    ("xtal", "Thạch anh ngoài (0.4–20 MHz)", None),
    ("lfxtal", "Thạch anh 32.768 kHz (low frequency)", 32_768),
    ("ext", "Clock ngoài vào CLKI (PB3)", None),
]

# ----------------------------------------------------------------------------- timers
CS_STD = [  # Timer0 / Timer1 (mega) clock select, tables 14-9 / 15-6
    (0, "Dừng (không có clock)", 0),
    (1, "clk/1", 1),
    (2, "clk/8", 8),
    (3, "clk/64", 64),
    (4, "clk/256", 256),
    (5, "clk/1024", 1024),
    (6, "Chân Tn, cạnh xuống", -1),
    (7, "Chân Tn, cạnh lên", -1),
]
CS_T2 = [  # Timer2 clock select, table 17-9
    (0, "Dừng (không có clock)", 0),
    (1, "clk/1", 1),
    (2, "clk/8", 8),
    (3, "clk/32", 32),
    (4, "clk/64", 64),
    (5, "clk/128", 128),
    (6, "clk/256", 256),
    (7, "clk/1024", 1024),
]
# 8-bit timer waveform modes: (WGM value, text, TOP, kind)
WGM_8BIT = [
    (0, "Normal (TOP=0xFF)", "0xFF", "normal"),
    (1, "PWM Phase Correct (TOP=0xFF)", "0xFF", "pc"),
    (2, "CTC (TOP=OCRxA)", "OCRA", "ctc"),
    (3, "Fast PWM (TOP=0xFF)", "0xFF", "fast"),
    (5, "PWM Phase Correct (TOP=OCRxA)", "OCRA", "pc"),
    (7, "Fast PWM (TOP=OCRxA)", "OCRA", "fast"),
]
WGM_T1 = [
    (0, "Normal (TOP=0xFFFF)", "0xFFFF", "normal"),
    (1, "PWM Phase Correct 8-bit", "0x00FF", "pc"),
    (2, "PWM Phase Correct 9-bit", "0x01FF", "pc"),
    (3, "PWM Phase Correct 10-bit", "0x03FF", "pc"),
    (4, "CTC (TOP=OCR1A)", "OCR1A", "ctc"),
    (5, "Fast PWM 8-bit", "0x00FF", "fast"),
    (6, "Fast PWM 9-bit", "0x01FF", "fast"),
    (7, "Fast PWM 10-bit", "0x03FF", "fast"),
    (8, "PWM Phase & Freq Correct (TOP=ICR1)", "ICR1", "pfc"),
    (9, "PWM Phase & Freq Correct (TOP=OCR1A)", "OCR1A", "pfc"),
    (10, "PWM Phase Correct (TOP=ICR1)", "ICR1", "pc"),
    (11, "PWM Phase Correct (TOP=OCR1A)", "OCR1A", "pc"),
    (12, "CTC (TOP=ICR1)", "ICR1", "ctc"),
    (14, "Fast PWM (TOP=ICR1)", "ICR1", "fast"),
    (15, "Fast PWM (TOP=OCR1A)", "OCR1A", "fast"),
]
COM_OPTS = [
    (0, "Ngắt kết nối (port thường)"),
    (1, "Toggle khi so khớp"),
    (2, "Clear khi so khớp / PWM không đảo"),
    (3, "Set khi so khớp / PWM đảo"),
]

WDT_TIMEOUTS = [
    (0, "16 ms"), (1, "32 ms"), (2, "64 ms"), (3, "0.125 s"), (4, "0.25 s"),
    (5, "0.5 s"), (6, "1 s"), (7, "2 s"), (8, "4 s"), (9, "8 s"),
]

ADC_PRESC = [(0, "Tự động (≤ 200 kHz)")] + [(d, f"clk/{d}") for d in (2, 4, 8, 16, 32, 64, 128)]

M328_ADC_REF = [(1, "AVCC (cần tụ ở AREF)"), (0, "AREF ngoài"), (3, "Nội 1.1 V")]
T85_ADC_REF = [
    (0, "VCC"), (1, "AREF ngoài (PB0)"), (2, "Nội 1.1 V"),
    (6, "Nội 2.56 V (không tụ AREF)"), (7, "Nội 2.56 V (có tụ ở PB0/AREF)"),
]

M328_ADC_TRIG = [
    (0, "Free running"), (1, "Analog comparator"), (2, "External interrupt 0"),
    (3, "Timer0 compare A"), (4, "Timer0 overflow"), (5, "Timer1 compare B"),
    (6, "Timer1 overflow"), (7, "Timer1 capture event"),
]
T85_ADC_TRIG = [
    (0, "Free running"), (1, "Analog comparator"), (2, "External interrupt 0"),
    (3, "Timer0 compare A"), (4, "Timer0 overflow"), (5, "Timer0 compare B"),
    (6, "Pin change interrupt"),
]

DEVICES: dict[str, dict] = {
    "ATmega328P": {
        "family": "mega",
        "mmcu": "atmega328p",
        "avrdude": "m328p",
        "flash": 32768, "sram": 2048, "eeprom": 1024,
        "max_hz": 20_000_000,
        "ports": {"B": 8, "C": 7, "D": 8},
        "alt": M328_ALT,
        "packages": M328_PKG,
        "vectors": M328_VECTORS,
        "clocks": M328_CLOCKS,
        "xtal_pins": ("PB6", "PB7"),
        "clko_pin": "PB0",
        "reset_pin": "PC6",
        "adc_pins": {0: "PC0", 1: "PC1", 2: "PC2", 3: "PC3", 4: "PC4", 5: "PC5", 6: "ADC6", 7: "ADC7"},
        "adc_extra": [(8, "Cảm biến nhiệt (ch 8)"), (14, "Bandgap 1.1 V (ch 14)"), (15, "GND (ch 15)")],
        "adc_ref": M328_ADC_REF,
        "adc_trig": M328_ADC_TRIG,
        "bod": [(7, "Tắt BOD"), (6, "1.8 V (chỉ bản thương mại)"), (5, "2.7 V"), (4, "4.3 V")],
        "sleep": [("none", "Không dùng"), ("idle", "Idle"), ("adc", "ADC Noise Reduction"),
                  ("pwr_down", "Power-down"), ("pwr_save", "Power-save"), ("standby", "Standby"),
                  ("ext_standby", "Extended Standby")],
        "periph": ["exti", "t0", "t1", "t2", "usart", "spi", "twi", "adc", "ac", "wdt", "power"],
        "wdt_reg": "WDTCSR",
    },
    "ATtiny85": {
        "family": "tiny",
        "mmcu": "attiny85",
        "avrdude": "t85",
        "flash": 8192, "sram": 512, "eeprom": 512,
        "max_hz": 20_000_000,
        "ports": {"B": 6},
        "alt": T85_ALT,
        "packages": T85_PKG,
        "vectors": T85_VECTORS,
        "clocks": T85_CLOCKS,
        "xtal_pins": ("PB3", "PB4"),
        "clko_pin": "PB4",
        "reset_pin": "PB5",
        "adc_pins": {0: "PB5", 1: "PB2", 2: "PB4", 3: "PB3"},
        "adc_extra": [(15, "Cảm biến nhiệt (MUX 1111)"), (12, "Bandgap 1.1 V (MUX 1100)"),
                      (13, "GND (MUX 1101)")],
        "adc_ref": T85_ADC_REF,
        "adc_trig": T85_ADC_TRIG,
        "bod": [(7, "Tắt BOD"), (6, "1.8 V"), (5, "2.7 V"), (4, "4.3 V")],
        "sleep": [("none", "Không dùng"), ("idle", "Idle"), ("adc", "ADC Noise Reduction"),
                  ("pwr_down", "Power-down")],
        "periph": ["exti", "t0", "t1", "usi", "adc", "ac", "wdt", "power"],
        "wdt_reg": "WDTCR",
    },
}

# Arduino boards (FQBN, text, F_CPU). ATtiny85 uses the "attiny" core (David Mellis).
ARDUINO_BOARDS = {
    "ATmega328P": [
        ("arduino:avr:uno", "Arduino Uno (16 MHz)", 16_000_000),
        ("arduino:avr:nano:cpu=atmega328", "Arduino Nano (16 MHz)", 16_000_000),
        ("arduino:avr:nano:cpu=atmega328old", "Arduino Nano – old bootloader (16 MHz)", 16_000_000),
        ("arduino:avr:pro:cpu=16MHzatmega328", "Pro Mini 5 V (16 MHz)", 16_000_000),
        ("arduino:avr:pro:cpu=8MHzatmega328", "Pro Mini 3.3 V (8 MHz)", 8_000_000),
    ],
    "ATtiny85": [
        ("attiny:avr:ATtinyX5:cpu=attiny85,clock=internal1", "ATtiny85 – RC nội 1 MHz", 1_000_000),
        ("attiny:avr:ATtinyX5:cpu=attiny85,clock=internal8", "ATtiny85 – RC nội 8 MHz", 8_000_000),
        ("attiny:avr:ATtinyX5:cpu=attiny85,clock=internal16", "ATtiny85 – PLL 16 MHz", 16_000_000),
        ("attiny:avr:ATtinyX5:cpu=attiny85,clock=external8", "ATtiny85 – thạch anh 8 MHz", 8_000_000),
        ("attiny:avr:ATtinyX5:cpu=attiny85,clock=external16", "ATtiny85 – thạch anh 16 MHz", 16_000_000),
        ("attiny:avr:ATtinyX5:cpu=attiny85,clock=external20", "ATtiny85 – thạch anh 20 MHz", 20_000_000),
    ],
}

PERIPH_TITLES = {
    "chip": "Chip & Clock / Fuse",
    "ports": "Ports (GPIO)",
    "exti": "Ngắt ngoài / Pin change",
    "t0": "Timer0 (8-bit)",
    "t1": "Timer1",
    "t2": "Timer2 (8-bit, async)",
    "usart": "USART0",
    "spi": "SPI",
    "twi": "TWI (I2C)",
    "usi": "USI (SPI / I2C)",
    "adc": "ADC",
    "ac": "Analog Comparator",
    "wdt": "Watchdog",
    "power": "Sleep / Power",
}


def port_pins(dev: dict) -> list[str]:
    out = []
    for port, n in dev["ports"].items():
        out += [f"P{port}{i}" for i in range(n)]
    return out


def pcint_number(dev: dict, pin: str) -> int | None:
    for f in dev["alt"].get(pin, []):
        if f.startswith("PCINT"):
            return int(f[5:])
    return None

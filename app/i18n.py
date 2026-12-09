"""UI language (Vietnamese source text, English translation).

The program is written with Vietnamese strings. `_()` is applied where text is shown (and to the text
that goes into generated code comments). In English mode it looks the string up in EN; strings built
with numbers ("Sai số baud = +3.5%") are matched against templates whose `{}` parts are copied over
(and translated themselves when they are known words). Multi-line text is translated line by line.
"""

from __future__ import annotations

import re

LANG = "vi"
LANGS = [("vi", "Tiếng Việt"), ("en", "English")]


def set_lang(lang: str) -> None:
    global LANG
    LANG = lang if lang in ("vi", "en") else "vi"


def _(s: str) -> str:
    if LANG != "en" or not s:
        return s
    return _tr(s)


_PH = re.compile(r"\{[^{}]*\}")
_EDGE = re.compile(r"^(\s*(?:[•⚠✘✔!]+\s*)?)(.*?)(\s*)$", re.S)
_SEPS = (" / ", " + ", "; ", ", ")


def _tr(s: str) -> str:
    if s in EN:
        return EN[s]
    if "\n" in s:
        return "\n".join(_tr(x) for x in s.split("\n"))
    m = _EDGE.match(s)
    if m and m.group(2) != s and m.group(2):
        core = _tr(m.group(2))
        if core != m.group(2):
            return m.group(1) + core + m.group(3)
    for rx, en in _templates():
        mm = rx.match(s)
        if mm:
            return en.format(*[_part(g) for g in mm.groups()])
    return s


def _part(g: str) -> str:
    t = _tr(g)
    if t != g:
        return t
    for sep in _SEPS:
        if sep in g:
            return sep.join(_part(x) for x in g.split(sep))
    return g


_TPL: list | None = None


def _templates() -> list:
    global _TPL
    if _TPL is None:
        out = []
        for k, v in EN.items():
            if _PH.search(k):
                parts = _PH.split(k)
                rx = re.compile("^" + "(.*?)".join(re.escape(p) for p in parts) + "$", re.S)
                out.append((len("".join(parts)), rx, _PH.sub("{}", v) if "{0" not in v else v))
        out.sort(key=lambda x: -x[0])
        _TPL = [(rx, v) for _n, rx, v in out]
    return _TPL


EN: dict[str, str] = {
    # ------------------------------------------------------------------ main window
    "Lưu project": "Save project",
    "Chọn thư mục": "Choose folder",
    "Sẽ tạo: {}": "Will create: {}",
    "+ file code (main.c/Makefile hoặc sketch .ino)": "+ code files (main.c/Makefile or .ino sketch)",
    "Mới": "New",
    "Mở…": "Open…",
    "Lưu": "Save",
    "Lưu thành…": "Save as…",
    " Chip: ": " Chip: ",
    " Gói: ": " Package: ",
    "Nạp flash (F8)": "Flash (F8)",
    "Ghi fuse…": "Write fuses…",
    " Mạch nạp: ": " Programmer: ",
    " Cổng: ": " Port: ",
    " Ngôn ngữ: ": " Language: ",
    "Cảnh báo": "Warnings",
    "Cảnh báo ({})": "Warnings ({})",
    "Không có cảnh báo.": "No warnings.",
    " · ⚠ {} cảnh báo": " · ⚠ {} warnings",
    "Chưa lưu": "Unsaved",
    "Đổi sang {}? Cấu hình hiện tại sẽ được đặt lại.": "Switch to {}? The current configuration will be reset.",
    "Đã copy.": "Copied.",
    "Đặt label…": "Set label…",
    "Reset chân (Input, không label)": "Reset pin (input, no label)",
    "Label cho {} (tên C, vd LED):": "Label for {} (C name, e.g. LED):",
    "Project có thay đổi chưa lưu. Lưu trước?": "The project has unsaved changes. Save first?",
    "Project mới": "New project",
    "Mở project": "Open project",
    "Không đọc được {}:": "Cannot read {}:",
    "Lỗi ghi file:": "Error writing file:",
    "Đã lưu {} (giữ nguyên USER CODE)": "Saved {} (USER CODE kept)",
    "Đang chạy lệnh khác, hãy đợi.": "Another command is running, please wait.",
    "✔ Xong.": "✔ Done.",
    "✘ Lỗi (exit code {}).": "✘ Error (exit code {}).",
    "Lỗi chạy lệnh: {}": "Cannot run command: {}",
    "Build + nạp flash": "Build + flash",
    "Ghi fuse": "Write fuses",
    "Ghi fuse cho {}:": "Write fuses for {}:",
    "F_CPU sau khi ghi: {}": "F_CPU after writing: {}",
    "Chip sẽ cần thạch anh / clock ngoài để chạy và để nạp lại!":
        "The chip will need the crystal / external clock to run and to be programmed again!",
    "Tiếp tục?": "Continue?",
    "Bootloader Arduino không ghi được fuse – cần mạch nạp ISP.":
        "The Arduino bootloader cannot write fuses – an ISP programmer is needed.",
    "không thấy": "not found",
    "/* Lỗi sinh code: {} */": "/* Code generation error: {} */",
    "# Sketch Arduino: build bằng Arduino IDE hoặc arduino-cli": "# Arduino sketch: build with the Arduino IDE or arduino-cli",
    "Đổi ngôn ngữ": "Change language",
    # ------------------------------------------------------------------ chip view
    "Ngoại vi": "Peripheral",
    "Hệ thống": "System",
    "Xung đột": "Conflict",
    "Chân {}: {}": "Pin {}: {}",
    "Click để chọn chức năng": "Click to choose a function",
    # ------------------------------------------------------------------ codegen (fuse report, comments)
    "FUSE – {}   (0 = programmed / bật, 1 = unprogrammed / tắt)": "FUSE – {}   (0 = programmed / on, 1 = unprogrammed / off)",
    "Clock: {}": "Clock: {}",
    "Clock: {} = {}": "Clock: {} = {}",
    "CKSEL = {}, SUT = {}, CKDIV8 = {}": "CKSEL = {}, SUT = {}, CKDIV8 = {}",
    "bật (/8)": "on (/8)",
    "tắt": "off",
    "Lệnh avrdude ghi fuse:": "avrdude command to write the fuses:",
    "Lệnh avrdude nạp chương trình:": "avrdude command to program the flash:",
    "Lưu ý: chip mới xuất xưởng chạy RC 8 MHz /8 (Low = 0x62). Khi đổi sang thạch anh,":
        "Note: a new chip runs on the 8 MHz RC oscillator /8 (Low = 0x62). When switching to a crystal,",
    "phải gắn thạch anh trước rồi mới ghi fuse; nếu ISP chậm hãy giảm tốc (-B 32).":
        "fit the crystal first, then write the fuses; if ISP is unreliable, slow it down (-B 32).",
    "!!! RSTDISBL đang bật: sau khi ghi sẽ mất ISP (cần High-Voltage programmer).":
        "!!! RSTDISBL is on: after writing, ISP is lost (a high-voltage programmer is needed).",
    # ------------------------------------------------------------------ devices
    "Ngắt ngoài / Pin change": "External int. / Pin change",
    "RC nội 8 MHz (calibrated)": "Internal RC 8 MHz (calibrated)",
    "RC nội 128 kHz": "Internal RC 128 kHz",
    "Thạch anh ngoài (low power, 0.4–16 MHz)": "External crystal (low power, 0.4–16 MHz)",
    "Thạch anh ngoài (full swing, 0.4–20 MHz)": "External crystal (full swing, 0.4–20 MHz)",
    "Thạch anh 32.768 kHz (low frequency)": "32.768 kHz crystal (low frequency)",
    "Clock ngoài vào XTAL1": "External clock on XTAL1",
    "PLL 16 MHz (từ RC nội 8 MHz)": "PLL 16 MHz (from internal RC 8 MHz)",
    "RC nội 6.4 MHz (ATtiny15 compat)": "Internal RC 6.4 MHz (ATtiny15 compat)",
    "Thạch anh ngoài (0.4–20 MHz)": "External crystal (0.4–20 MHz)",
    "Clock ngoài vào CLKI (PB3)": "External clock on CLKI (PB3)",
    "Dừng (không có clock)": "Stopped (no clock)",
    "Chân Tn, cạnh xuống": "Tn pin, falling edge",
    "Chân T0, cạnh xuống": "T0 pin, falling edge",
    "Chân T1, cạnh xuống": "T1 pin, falling edge",
    "Chân Tn, cạnh lên": "Tn pin, rising edge",
    "Chân T0, cạnh lên": "T0 pin, rising edge",
    "Chân T1, cạnh lên": "T1 pin, rising edge",
    "Ngắt kết nối (port thường)": "Disconnected (normal port)",
    "Toggle khi so khớp": "Toggle on compare match",
    "Clear khi so khớp / PWM không đảo": "Clear on match / non-inverting PWM",
    "Set khi so khớp / PWM đảo": "Set on match / inverting PWM",
    "AVCC (cần tụ ở AREF)": "AVCC (capacitor on AREF)",
    "AREF ngoài": "External AREF",
    "Nội 1.1 V": "Internal 1.1 V",
    "AREF ngoài (PB0)": "External AREF (PB0)",
    "Nội 2.56 V (không tụ AREF)": "Internal 2.56 V (no AREF capacitor)",
    "Nội 2.56 V (có tụ ở PB0/AREF)": "Internal 2.56 V (capacitor on PB0/AREF)",
    "Tự động (≤ 200 kHz)": "Automatic (≤ 200 kHz)",
    "ATtiny85 – RC nội 1 MHz": "ATtiny85 – internal RC 1 MHz",
    "ATtiny85 – RC nội 8 MHz": "ATtiny85 – internal RC 8 MHz",
    "ATtiny85 – thạch anh 8 MHz": "ATtiny85 – 8 MHz crystal",
    "ATtiny85 – thạch anh 16 MHz": "ATtiny85 – 16 MHz crystal",
    "ATtiny85 – thạch anh 20 MHz": "ATtiny85 – 20 MHz crystal",
    "Arduino Nano – old bootloader (16 MHz)": "Arduino Nano – old bootloader (16 MHz)",
    "Cảm biến nhiệt (ch 8)": "Temperature sensor (ch 8)",
    "Cảm biến nhiệt (MUX 1111)": "Temperature sensor (MUX 1111)",
    "Tắt BOD": "BOD off",
    "1.8 V (chỉ bản thương mại)": "1.8 V (commercial parts only)",
    "Không dùng": "Not used",
    # ------------------------------------------------------------------ model: info + warnings
    "Timer đang dừng.": "Timer is stopped.",
    "Clock từ chân ngoài – tần số phụ thuộc tín hiệu vào.": "Clock from an external pin – frequency depends on the input signal.",
    "Clock từ chân T1 – tần số phụ thuộc tín hiệu vào.": "Clock from pin T1 – frequency depends on the input signal.",
    "Tràn sau {} tick → {}  ({})": "Overflow after {} ticks → {}  ({})",
    "So khớp mỗi {} tick → {}  ({}); toggle ra chân: {}": "Match every {} ticks → {}  ({}); pin toggle: {}",
    "So khớp mỗi {} tick → {}  ({})": "Match every {} ticks → {}  ({})",
    "Ngắt/CTC": "Interrupt/CTC",
    "{}: chu kỳ {} tick → {}  ({})": "{}: period {} ticks → {}  ({})",
    "Fast PWM: {}, độ phân giải {} bước": "Fast PWM: {}, resolution {} steps",
    "F_CPU = {} vượt quá giới hạn {} của chip.": "F_CPU = {} exceeds the chip limit of {}.",
    "Bản automotive ATmega328P chỉ đảm bảo 16 MHz (4.5–5.5 V).": "The automotive ATmega328P is only rated for 16 MHz (4.5–5.5 V).",
    "Xung đột chân {}: {}": "Pin conflict {}: {}",
    "Label '{}' của {} không phải tên C hợp lệ.": "Label '{}' of {} is not a valid C name.",
    "{} không có trên gói {}.": "{} does not exist on package {}.",
    "Label '{}' bị trùng.": "Label '{}' is used twice.",
    "RSTDISBL: chân RESET thành I/O – sẽ KHÔNG nạp ISP được nữa (cần HV programmer).":
        "RSTDISBL: the RESET pin becomes I/O – ISP programming will NO longer work (HV programmer needed).",
    "SPIEN tắt: mất khả năng nạp ISP.": "SPIEN off: ISP programming is disabled.",
    "DWEN bật: debugWIRE chiếm chân RESET, ISP bị khoá cho tới khi tắt dW.":
        "DWEN on: debugWIRE takes the RESET pin, ISP is locked until dW is turned off.",
    "Fuse WDTON đang bật: watchdog luôn ở chế độ reset, cấu hình WDT bị bỏ qua.":
        "WDTON fuse is on: the watchdog is always in reset mode, the WDT settings are ignored.",
    "Clock ADC = {} (khuyến nghị 50–200 kHz cho 10-bit).": "ADC clock = {} (50–200 kHz recommended for 10 bits).",
    "Clock ADC > 1 MHz – kết quả không đáng tin.": "ADC clock > 1 MHz – results are not reliable.",
    "AC dùng ADC multiplexer (ACME) chỉ hoạt động khi ADC tắt (ADEN = 0).":
        "The comparator using the ADC multiplexer (ACME) only works while the ADC is off (ADEN = 0).",
    "USART đồng bộ: XCK tối đa fosc/2 = {}.": "Synchronous USART: XCK is at most fosc/2 = {}.",
    "Sai số baud USART = {}% (> 2%). Thử bật U2X hoặc đổi thạch anh.":
        "USART baud error = {}% (> 2%). Try U2X or another crystal.",
    "TWI slave: địa chỉ 0x{} nằm trong vùng dành riêng (dùng 0x08–0x77).":
        "TWI slave: address 0x{} is reserved (use 0x08–0x77).",
    "TWI: không đạt {}, thực tế {}.": "TWI: {} cannot be reached, actual {}.",
    "Timer2 async (TOSC) cần chip chạy RC nội – PB6/PB7 đang dùng cho thạch anh.":
        "Timer2 async (TOSC) needs the chip on the internal RC – PB6/PB7 are used by the crystal.",
    "Không dùng được LSM (PCK 32 MHz) khi clock hệ thống là PLL.":
        "LSM (PCK 32 MHz) cannot be used when the system clock is the PLL.",
    "PLL lấy nguồn từ RC nội 8 MHz; nên dùng khi clock chip là RC nội/PLL.":
        "The PLL runs from the internal 8 MHz RC; use it when the chip clock is the internal RC/PLL.",
    "USI I2C: F_CPU quá thấp cho tốc độ bus đã chọn.": "USI I2C: F_CPU is too low for the selected bus speed.",
    "Arduino: board đã chọn chạy {} nhưng cấu hình clock cho {} – chỉnh lại Chip & Clock hoặc đổi board.":
        "Arduino: the selected board runs at {} but the clock settings give {} – fix Chip & Clock or change the board.",
    "Arduino: ghi CLKPR lúc chạy làm sai millis()/delay()/Serial.":
        "Arduino: writing CLKPR at run time breaks millis()/delay()/Serial.",
    "Arduino: core đã dùng ISR TIMER0_OVF (millis) → bật ngắt Overflow Timer0 sẽ lỗi khi biên dịch.":
        "Arduino: the core already uses the TIMER0_OVF ISR (millis) → enabling the Timer0 overflow interrupt will not compile.",
    "Arduino: Timer0 phục vụ millis()/delay(); cấu hình lại Timer0 làm sai thời gian.":
        "Arduino: Timer0 drives millis()/delay(); reconfiguring Timer0 breaks timing.",
    "Arduino: không dùng Serial cùng lúc với USART do CodeWizard sinh{}":
        "Arduino: do not use Serial together with the USART code generated here{}",
    " (trùng ISR USART_RX/UDRE).": " (same USART_RX/UDRE ISRs).",
    "Arduino: không dùng thư viện Wire cùng lúc với TWI do CodeWizard sinh.":
        "Arduino: do not use the Wire library together with the TWI code generated here.",
    "Arduino: nếu dùng thư viện SPI thì không bật SPI ở đây.": "Arduino: if you use the SPI library, do not enable SPI here.",
    "Arduino: analogWrite() trên các chân của Timer1/Timer2 sẽ không đúng khi đổi cấu hình timer.":
        "Arduino: analogWrite() on Timer1/Timer2 pins will be wrong when the timer settings change.",
    "XTAL1 (clk ngoài)": "XTAL1 (ext. clock)",
    "SS (giữ output)": "SS (kept output)",
    # ------------------------------------------------------------------ pin actions
    "{} (thạch anh)": "{} (crystal)",
    "{} (ngắt đổi mức)": "{} (pin change int.)",
    "{} (PWM bù Timer1)": "{} (Timer1 complementary PWM)",
    "T0 (clock ngoài Timer0)": "T0 (Timer0 external clock)",
    "T1 (clock ngoài Timer1)": "T1 (Timer1 external clock)",
    "XCK (USART đồng bộ)": "XCK (synchronous USART)",
    "AREF (Vref ngoài)": "AREF (external Vref)",
    # ------------------------------------------------------------------ toolchain
    "Không tìm thấy avr-gcc (cài Arduino IDE hoặc Microchip Studio, hoặc thêm vào PATH).":
        "avr-gcc not found (install the Arduino IDE or Microchip Studio, or add it to PATH).",
    "Không tìm thấy avrdude (cài Arduino IDE hoặc thêm avrdude vào PATH).":
        "avrdude not found (install the Arduino IDE or add avrdude to PATH).",
    "Không tìm thấy arduino-cli (cài Arduino CLI hoặc Arduino IDE 2).":
        "arduino-cli not found (install Arduino CLI or Arduino IDE 2).",
    "Nạp qua bootloader Arduino cần cổng COM (vd COM3).": "Uploading through the Arduino bootloader needs a COM port (e.g. COM3).",
    # ------------------------------------------------------------------ pages
    "Mức thấp": "Low level",
    "Mọi thay đổi": "Any change",
    "Cạnh xuống": "Falling edge",
    "Cạnh lên": "Rising edge",
    "Tính Timer": "Timer calculator",
    "Chu kỳ ngắt mong muốn (ms):": "Wanted interrupt period (ms):",
    "Đã đặt CTC + ngắt Compare A.": "CTC + Compare A interrupt set.",
    "Chu kỳ thực tế: {} ms (sai số {}%)": "Actual period: {} ms (error {}%)",
    "Không đạt được chu kỳ này với timer đã chọn.": "This period cannot be reached with the selected timer.",
    "Clock ADC = {} (fosc/{}), ~{} mẫu/s": "ADC clock = {} (fosc/{}), ~{} samples/s",
    "Kênh đặc biệt đọc bằng read_adc(n): {}": "Special channels, read with read_adc(n): {}",
    "Chân do ngoại vi chiếm sẽ bị khoá (DDR/PORT do ngoại vi quyết định). Label sinh macro <code>LABEL_HIGH()</code>, <code>LABEL_LOW()</code>, <code>LABEL_TOGGLE()</code>, <code>LABEL_READ()</code>.":
        "Pins taken by a peripheral are locked (the peripheral decides DDR/PORT). A label generates the macros "
        "<code>LABEL_HIGH()</code>, <code>LABEL_LOW()</code>, <code>LABEL_TOGGLE()</code>, <code>LABEL_READ()</code>.",
    "Chân": "Pin",
    "Chế độ": "Mode",
    "Tất cả input": "All input",
    "Tất cả input pull-up": "All input pull-up",
    "vd LED": "e.g. LED",
    "Input (Hi-Z)": "Input (Hi-Z)",
    "Theo fuse (CKDIV8)": "From fuse (CKDIV8)",
    "/{} (ghi CLKPR lúc chạy)": "/{} (write CLKPR at run time)",
    "Dự án": "Project",
    "Tên dự án": "Project name",
    "Tác giả": "Author",
    "Ghi chú": "Comment",
    "Bỏ qua init của ngoại vi không dùng (code gọn)": "Skip init of unused peripherals (compact code)",
    "Đầu ra code": "Code output",
    "Kiểu project": "Project type",
    "AVR-GCC (main.c + Makefile, Microchip Studio)": "AVR-GCC (main.c + Makefile, Microchip Studio)",
    "Arduino (.ino sketch)": "Arduino (.ino sketch)",
    "Tách mỗi ngoại vi ra file .c/.h riêng (usart.c, timer.c…)": "One .c/.h file per peripheral (usart.c, timer.c…)",
    "Board Arduino": "Arduino board",
    "Đặt clock theo board": "Set clock from board",
    "Arduino: init chạy trong setup(), code chính viết trong loop(). Timer0 là của millis()/delay(); không dùng Serial/Wire cùng lúc với USART/TWI sinh ở đây.":
        "Arduino: init runs in setup(), your main code goes in loop(). Timer0 belongs to millis()/delay(); "
        "do not use Serial/Wire together with the USART/TWI generated here.",
    "Nguồn clock (fuse CKSEL / SUT)": "Clock source (fuses CKSEL / SUT)",
    "Nguồn clock": "Clock source",
    "Tần số thạch anh / clock ngoài": "Crystal / external clock frequency",
    "CKDIV8 – chia clock cho 8 (fuse)": "CKDIV8 – divide clock by 8 (fuse)",
    "Bộ chia lúc chạy": "Run-time prescaler",
    "Ghi CLKPR trong code: ghi đè giá trị của CKDIV8": "CLKPR written in code: overrides CKDIV8",
    "CKOUT – xuất clock ra chân {}": "CKOUT – clock output on pin {}",
    "Fuse khác": "Other fuses",
    "Brown-out (BODLEVEL)": "Brown-out (BODLEVEL)",
    "EESAVE – giữ EEPROM khi chip erase": "EESAVE – keep EEPROM on chip erase",
    "WDTON – watchdog luôn bật": "WDTON – watchdog always on",
    "SPIEN – cho phép nạp ISP (nên bật)": "SPIEN – allow ISP programming (keep on)",
    "DWEN – debugWIRE": "DWEN – debugWIRE",
    "RSTDISBL – {} thành I/O (mất ISP!)": "RSTDISBL – {} becomes I/O (ISP lost!)",
    "Boot size (BOOTSZ)": "Boot size (BOOTSZ)",
    "BOOTRST – reset vào bootloader": "BOOTRST – reset into the bootloader",
    "SELFPRGEN – cho phép tự ghi flash (bootloader)": "SELFPRGEN – allow self-programming (bootloader)",
    "Bật INT0": "Enable INT0",
    "Bật INT1": "Enable INT1",
    "Kích hoạt khi": "Trigger on",
    "Chân có ngắt đổi mức": "Pins with pin-change interrupt",
    "Mỗi nhóm port dùng chung một vector (PCINT0/1/2).": "Each port group shares one vector (PCINT0/1/2).",
    "Cả 6 chân dùng chung vector PCINT0.": "All 6 pins share the PCINT0 vector.",
    "Clock & chế độ": "Clock & mode",
    "Clock async từ thạch anh 32.768 kHz (TOSC1/2)": "Async clock from a 32.768 kHz crystal (TOSC1/2)",
    "Ngõ ra OC{}A": "Output OC{}A",
    "Ngõ ra OC{}B": "Output OC{}B",
    "Giá trị": "Values",
    "Giá trị (16-bit)": "Values (16-bit)",
    "TCNT{} ban đầu": "Initial TCNT{}",
    "TCNT1 ban đầu": "Initial TCNT1",
    "Ngắt": "Interrupts",
    "Tính theo chu kỳ ngắt…": "Calculate from interrupt period…",
    "Ngõ ra OC1A (PB1)": "Output OC1A (PB1)",
    "Ngõ ra OC1B (PB2)": "Output OC1B (PB2)",
    "Ngõ ra OC1B (PB4)": "Output OC1B (PB4)",
    "Lọc nhiễu (ICNC1)": "Noise canceler (ICNC1)",
    "Bắt cạnh lên (ICES1), bỏ chọn = cạnh xuống": "Capture on rising edge (ICES1), unchecked = falling edge",
    "Ngắt kết nối": "Disconnected",
    "OC1x + OC1x# bù nhau": "OC1x + OC1x# complementary",
    "Chỉ OC1x (không đảo)": "OC1x only (non-inverting)",
    "Chỉ OC1x (đảo)": "OC1x only (inverting)",
    "CK (clock hệ thống)": "CK (system clock)",
    "Bộ chia": "Prescaler",
    "Dừng": "Stopped",
    "Normal (tràn ở 0xFF)": "Normal (overflow at 0xFF)",
    "CTC (xoá khi = OCR1C)": "CTC (clear when = OCR1C)",
    "Clock lấy từ XCK của master (tối đa fosc/4 = {})": "Clock taken from the master's XCK (max fosc/4 = {})",
    "UBRR0 = {}, XCK thực = {} (sai số {}%)": "UBRR0 = {}, actual XCK = {} (error {}%)",
    "UBRR0 = {}, baud thực = {} (sai số {}%)": "UBRR0 = {}, actual baud = {} (error {}%)",
    "Không đồng bộ (UART)": "Asynchronous (UART)",
    "Đồng bộ – master (XCK = PD4 ra)": "Synchronous – master (XCK = PD4 out)",
    "Đồng bộ – slave (XCK = PD4 vào)": "Synchronous – slave (XCK = PD4 in)",
    "Baud rate / tần số XCK": "Baud rate / XCK frequency",
    "Cực tính XCK (UCPOL)": "XCK polarity (UCPOL)",
    "TX đổi ở cạnh lên, RX lấy mẫu cạnh xuống": "TX changes on rising edge, RX samples on falling edge",
    "TX đổi ở cạnh xuống, RX lấy mẫu cạnh lên": "TX changes on falling edge, RX samples on rising edge",
    "Số bit dữ liệu": "Data bits",
    "Ngắt & thư viện": "Interrupts & library",
    "Ngắt RX + bộ đệm vòng": "RX interrupt + ring buffer",
    "Kích thước bộ đệm RX": "RX buffer size",
    "Ngắt TX complete": "TX complete interrupt",
    "Ngắt Data register empty": "Data register empty interrupt",
    "Chuyển printf() ra USART": "Send printf() to the USART",
    "Bật SPI": "Enable SPI",
    "Vai trò": "Role",
    "Thứ tự bit": "Bit order",
    "MSB trước": "MSB first",
    "LSB trước": "LSB first",
    "Ngắt SPI (không sinh spi_transfer)": "SPI interrupt (no spi_transfer generated)",
    "Bật TWI (SDA = PC4, SCL = PC5)": "Enable TWI (SDA = PC4, SCL = PC5)",
    "Tốc độ SCL": "SCL speed",
    "Địa chỉ slave (7-bit)": "Slave address (7-bit)",
    "Nhận general call (địa chỉ 0x00)": "Accept general call (address 0x00)",
    "Kích thước bộ đệm": "Buffer size",
    "Bật pull-up nội (yếu, nên dùng 4.7k ngoài)": "Internal pull-ups (weak, use external 4.7k)",
    "TWBR = {0}, prescaler = {1}, SCL thực = {2}": "TWBR = {0}, prescaler = {1}, actual SCL = {2}",
    "Sinh hàm i2c_start(), i2c_write(), i2c_read(ack), i2c_stop().":
        "Generates i2c_start(), i2c_write(), i2c_read(ack), i2c_stop().",
    "Ngắt TWI tự xử lý: master ghi → twi_rx_buf[], twi_rx_count, cờ twi_rx_done (bật khi có STOP); master đọc ← twi_tx_buf[].":
        "The TWI interrupt does the work: master writes → twi_rx_buf[], twi_rx_count, flag twi_rx_done "
        "(set on STOP); master reads ← twi_tx_buf[].",
    "Cạnh lấy mẫu": "Sampling edge",
    "Cạnh lên (SPI mode 0)": "Rising edge (SPI mode 0)",
    "Cạnh xuống (SPI mode 1)": "Falling edge (SPI mode 1)",
    "Tốc độ I2C": "I2C speed",
    "Ngắt Counter overflow": "Counter overflow interrupt",
    "SPI: DO = PB1, DI = PB0, USCK = PB2 → hàm usi_spi_transfer().":
        "SPI: DO = PB1, DI = PB0, USCK = PB2 → function usi_spi_transfer().",
    "I2C: SDA = PB0, SCL = PB2 → usi_i2c_start/write/read/stop/probe(). Cần pull-up ngoài.":
        "I2C: SDA = PB0, SCL = PB2 → usi_i2c_start/write/read/stop/probe(). External pull-ups needed.",
    "Bật ADC": "Enable ADC",
    "Điện áp tham chiếu": "Reference voltage",
    "Clock ADC": "ADC clock",
    "Chỉ dùng 8 bit cao (ADLAR, đọc ADCH)": "Use only the 8 high bits (ADLAR, read ADCH)",
    "Chân analog dùng": "Analog pins used",
    "Tắt bộ đệm số trên chân analog (DIDR0)": "Disable digital buffers on analog pins (DIDR0)",
    "Nguồn trigger": "Trigger source",
    "Ngắt ADC (kết quả vào biến adc_data)": "ADC interrupt (result in variable adc_data)",
    "Bật Analog Comparator": "Enable Analog Comparator",
    "Ngõ vào +": "Input +",
    "Ngõ vào −": "Input −",
    "ADC{} (qua MUX, ADC phải tắt)": "ADC{} (through MUX, ADC must be off)",
    "Ngắt khi": "Interrupt on",
    "Ngõ ra đảo trạng thái": "Output toggle",
    "Bật ngắt": "Enable interrupt",
    "Nối vào Input Capture Timer1": "Connect to Timer1 Input Capture",
    "Tắt bộ đệm số AIN0/AIN1": "Disable digital buffers on AIN0/AIN1",
    "Đọc ngõ ra: AC_OUTPUT()": "Read the output: AC_OUTPUT()",
    "Tắt": "Off",
    "Reset hệ thống": "System reset",
    "Ngắt rồi reset": "Interrupt then reset",
    "Thời gian time-out": "Time-out",
    "Chế độ reset: vòng while(1) sẽ có lệnh wdr. Code tắt WDT luôn được sinh để chip không bị reset liên tục sau một lần WDT reset.":
        "Reset mode: the while(1) loop gets a wdr instruction. Code that turns the WDT off is always generated so "
        "the chip does not keep resetting after one WDT reset.",
    "Chế độ ngủ": "Sleep mode",
    "Tắt clock ngoại vi không dùng (PRR)": "Stop clocks of unused peripherals (PRR)",
    "Có chế độ ngủ → sinh hàm enter_sleep(); gọi nó khi muốn ngủ, ngắt sẽ đánh thức CPU.":
        "A sleep mode is set → enter_sleep() is generated; call it to sleep, an interrupt wakes the CPU.",
}

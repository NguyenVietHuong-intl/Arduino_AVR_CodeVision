"""Build the user guide (Word + text) for AVR CodeWizard from one content list.

    python tools/make_guide.py                -> both languages
    python tools/make_guide.py --lang vi|en [out_dir] [img_dir]

Vietnamese is the source text. In English every text goes through guide_en.EN (exact text, or a
template with {} parts); a text that is still Vietnamese stops the build and is listed.
"""
import os
import re
import sys
import textwrap

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
args = sys.argv[1:]
if "--lang" not in args:   # build both languages
    import subprocess
    rc = 0
    for lg in ("vi", "en"):
        rc |= subprocess.call([sys.executable, os.path.abspath(__file__), "--lang", lg, *args])
    sys.exit(rc)
i = args.index("--lang")
LANG = args[i + 1]
del args[i:i + 2]
OUT = args[0] if args else ROOT
IMG = args[1] if len(args) > 1 else os.path.join(ROOT, "docs", "img", LANG)
FILE = "HUONG_DAN_SU_DUNG" if LANG == "vi" else "USER_GUIDE_EN"

import guide_examples  # noqa: E402
guide_examples.LANG = LANG
from app import i18n  # noqa: E402
from guide_arduino import add_arduino_chapters, add_why_chapter  # noqa: E402
from guide_en import EN as GUIDE_EN  # noqa: E402

_VI = re.compile(r"[àáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]", re.I)
_VI_ASCII = re.compile(r"\b(la du lieu|du lieu|bien toan cuc|Bat dau|Xin chao|Nhan|Thay|truoc|dem|nhan|lay_ms|NUT)\b")
MISSING: list[str] = []
i18n.EN = GUIDE_EN
i18n.set_lang("en")
guide_examples.TR = lambda t: T(t)


def T(s):
    """Text in the output language."""
    if LANG == "vi" or not isinstance(s, str) or not s:
        return s
    t = i18n._tr(s)
    if (_VI.search(t) or _VI_ASCII.search(t) or "NUT" in t) and s not in MISSING:
        MISSING.append(s)
    return t

# ("h1"|"h2"|"p"|"b"(bullet)|"n"(numbered)|"code"|"img"|"table"|"note", payload)
C = []
NUM = [0, 0]
_strip = re.compile(r"^\d+(\.\d+)*\.\s*")


def h1(t):
    NUM[0] += 1
    NUM[1] = 0
    C.append(("h1", f"{NUM[0]}. " + T(_strip.sub("", t))))


def h2(t):
    NUM[1] += 1
    C.append(("h2", f"{NUM[0]}.{NUM[1]}. " + T(_strip.sub("", t))))


def h3(t): C.append(("h3", T(t)))
def tip(t): C.append(("tip", T(t)))
def p(t): C.append(("p", T(t)))
def b(*ts): C.extend(("b", T(t)) for t in ts)
def n(*ts): C.append(("n", [T(t) for t in ts]))
def code(t): C.append(("code", T(textwrap.dedent(t).strip("\n"))))
def code_small(t): C.append(("code_small", T(textwrap.dedent(t).strip("\n"))))
def img(f, cap): C.append(("img", (f, T(cap))))
def table(head, rows, widths=None, mono=()):
    C.append(("table", ([T(h) for h in head], [[T(x) for x in r] for r in rows], widths, mono)))
def note(t): C.append(("note", t and T(t)))

h1("1. Giới thiệu")
p("AVR CodeWizard là công cụ sinh code khởi tạo cho ATmega328P và ATtiny85, làm việc giống "
  "CodeVisionAVR CodeWizard và STM32CubeMX: bạn chọn chân, clock và ngoại vi trên giao diện, "
  "công cụ sinh code C ghi thẳng thanh ghi, tính fuse, rồi build và nạp chip.")
p("Công cụ có hai kiểu project và một tuỳ chọn tách file:")
b("AVR-GCC: main.c + Makefile, dùng với Microchip Studio hoặc avr-gcc.",
  "Arduino: sketch <Tên>.ino, phần khởi tạo nằm trong setup(), code chính viết trong loop().",
  "Tách file: mỗi ngoại vi một cặp .c/.h riêng (timer.c, usart.c, i2c.c, adc.c…). "
  "Dùng được cho cả hai kiểu trên.")
tip("Đọc theo thứ tự: mục 2 (công cụ giúp gì cho bạn), mục 4 (đối chiếu với Arduino), mục 5 (thanh ghi "
    "đằng sau) và mục 6 (9 ví dụ từng bước: Blink, nút nhấn, Serial, analogRead, PWM, ngắt ngoài, millis, "
    "I2C, ATtiny85). Các mục sau dùng để tra cứu khi cần.")

add_why_chapter(h1, h2, h3, p, b, n, code, table, note, tip, code_small)

h1("Cài đặt và chạy")
h2("Chạy công cụ")
b("Bản exe: AVR_CodeWizard\\dist\\AVRCodeWizard\\AVRCodeWizard.exe (không cần cài Python).",
  "Từ mã nguồn: nhấp đúp run_app.bat (cần Python và PySide6).")
h2("Trình biên dịch và nạp: chỉ cần cài Arduino IDE")
p("Công cụ cần avr-gcc (biên dịch) và avrdude (nạp chip). Cách đơn giản nhất là cài Arduino IDE. "
  "Công cụ tự tìm các chương trình này, không cần chỉnh PATH.")
table(["Bạn cài", "Cần làm thêm"], [
    ["Arduino IDE 1.8.x", "Không cần gì: avr-gcc và avrdude có sẵn trong thư mục cài đặt."],
    ["Arduino IDE 2.x", "Mở IDE một lần, vào Boards Manager cài \"Arduino AVR Boards\" (thường IDE tự hỏi "
                        "lúc mở lần đầu). IDE 2.x có sẵn arduino-cli bên trong nên kiểu .ino cũng build/nạp được."],
    ["Arduino CLI", "Chạy: arduino-cli core install arduino:avr"],
    ["Microchip Studio", "Chỉ có avr-gcc, KHÔNG có avrdude: build được nhưng không nạp được. Cài thêm Arduino IDE."],
])
p("Chỉ khi viết sketch .ino cho ATtiny85 mới cần thêm board ATtiny. Trong Arduino IDE: File → Preferences → "
  "Additional boards manager URLs, dán địa chỉ bên dưới, rồi vào Boards Manager cài \"attiny\". Với Arduino CLI:")
code("""
    arduino-cli core install attiny:avr --additional-urls https://raw.githubusercontent.com/damellis/attiny/ide-1.6.x-boards-manager/package_damellis_attiny_index.json
""")
p("Kiểu AVR-GCC (main.c) cho ATtiny85 không cần board này.")

add_arduino_chapters(h1, h2, h3, p, b, n, code, table, note, tip, code_small)

h1("3. Màn hình chính")
img("01_chip.png", "Hình 1 – Màn hình chính (ATmega328P, kiểu AVR-GCC)")
table(["Vùng", "Chức năng"], [
    ["Thanh công cụ trên", "Mới, Mở, Lưu, Lưu thành; chọn Chip (ATmega328P / ATtiny85) và Gói chân."],
    ["Thanh công cụ dưới", "Build (F7), Nạp flash (F8), Ghi fuse, chọn Mạch nạp và Cổng, Copy code."],
    ["Cột trái", "Danh sách trang cấu hình: Chip & Clock, Ports, Ngắt ngoài, Timer, USART, SPI, TWI, "
                 "ADC, Analog Comparator, Watchdog, Sleep/Power."],
    ["Giữa", "Form cấu hình của trang đang chọn."],
    ["Phải trên", "Hình chip. Màu chân: xanh lá = output, xanh dương = input, xanh ngọc = pull-up, "
                  "cam = ngoại vi, tím = analog, xám = hệ thống, đỏ = xung đột."],
    ["Phải dưới", "Tab Code (ô File chọn file để xem), Fuse, Makefile / arduino-cli, Cảnh báo, Output."],
    ["Thanh trạng thái", "F_CPU, giá trị fuse và số cảnh báo."],
])
p("Code được sinh lại ngay mỗi khi bạn đổi một ô cấu hình.")

h1("4. Các bước tạo một project")
n("Chọn Chip và Gói chân trên thanh công cụ.",
  "Trang Chip & Clock / Fuse: đặt tên dự án, chọn Kiểu project và có tách file hay không, chọn "
  "nguồn clock và các fuse.",
  "Cấu hình chân: click vào chân trên hình chip, hoặc dùng trang Ports (GPIO).",
  "Bật các ngoại vi cần dùng ở các trang bên trái.",
  "Xem tab Cảnh báo và sửa nếu có.",
  "Bấm Lưu (Ctrl+S). Lần đầu sẽ hỏi Tên và Thư mục; project được tạo tại <Thư mục>\\<Tên>\\<Tên>.avrw.",
  "Viết code của bạn vào giữa các cặp USER CODE BEGIN / END trong file đã sinh.",
  "Build (F7), nạp flash (F8). Ghi fuse một lần khi đổi clock hoặc fuse.")

h1("5. Trang Chip & Clock / Fuse")
h2("5.1. Dự án")
b("Tên dự án: dùng cho tên thư mục và tên sketch .ino.",
  "Bỏ qua init của ngoại vi không dùng: bật thì code gọn hơn; tắt thì mọi ngoại vi đều có hàm "
  "init ghi giá trị mặc định, giống CodeVision.")
h2("5.2. Đầu ra code")
table(["Ô", "Ý nghĩa"], [
    ["Kiểu project", "AVR-GCC (main.c + Makefile) hoặc Arduino (.ino sketch)."],
    ["Tách mỗi ngoại vi ra file .c/.h riêng", "Bật để có timer.c/h, usart.c/h… Label chân nằm trong "
     "main.h (AVR-GCC) hoặc board.h (Arduino)."],
    ["Board Arduino", "Chỉ hiện khi chọn Arduino: Uno, Nano, Nano (bootloader cũ), Pro Mini 5 V / 3.3 V; "
     "ATtiny85 RC 1/8 MHz, PLL 16 MHz, thạch anh 8/16/20 MHz."],
    ["Đặt clock theo board", "Chỉnh phần Nguồn clock cho khớp với board đã chọn."],
])
img("05_arduino.png", "Hình 2 – Kiểu Arduino, bật tách file, đang xem usart.h")
h2("5.3. Nguồn clock và fuse")
b("Nguồn clock: RC nội 8 MHz, RC 128 kHz, thạch anh ngoài, clock ngoài, PLL (ATtiny85)… "
  "Công cụ tự tính CKSEL/SUT.",
  "CKDIV8: chia clock cho 8 (fuse). Bộ chia lúc chạy: ghi CLKPR trong code.",
  "Ô F_CPU hiển thị tần số thực và giá trị fuse Low/High/Ext.",
  "Fuse khác: BOD, EESAVE, WDTON, SPIEN, DWEN, RSTDISBL, boot size, BOOTRST, SELFPRGEN.")
note("CẢNH BÁO: bật RSTDISBL hoặc DWEN, hay tắt SPIEN, sẽ làm mất khả năng nạp ISP. Muốn nạp lại "
     "phải dùng mạch nạp cao áp (HVPP/HVSP). Công cụ hỏi xác nhận trước khi ghi các fuse này.")

h1("6. Cấu hình chân")
h2("6.1. Click trên hình chip")
p("Click vào một chân để mở menu: Input, Input pull-up, Output 0/1, hoặc chức năng thay thế của "
  "chân đó (TXD, RXD, XCK, OC1A, ADC3, SDA, SCL, INT0, PCINTx…). Chọn chức năng thay thế sẽ bật "
  "ngoại vi tương ứng. Chân bị hai chức năng dùng chung sẽ tô đỏ.")
h2("6.2. Trang Ports (GPIO)")
img("02_ports.png", "Hình 3 – Trang Ports (GPIO)")
p("Mỗi chân có Chế độ, Label và PCINT. Khi đặt Label (ví dụ LED), code sinh các macro:")
code("""
    LED_HIGH();   LED_LOW();   LED_TOGGLE();   LED_READ();
    LED_PORT, LED_DDR, LED_PINREG, LED_BIT
""")

h1("7. Ngoại vi")
table(["Trang", "Nội dung chính", "Hàm / biến sinh ra"], [
    ["Ngắt ngoài / Pin change", "INT0, INT1 (cạnh lên/xuống/mức thấp), PCINT theo từng chân.",
     "ISR(INT0_vect), ISR(PCINTx_vect)"],
    ["Timer0 / Timer1 / Timer2", "Prescaler, chế độ (Normal, CTC, Fast PWM, Phase-correct), "
     "OCRxA/B, ngõ ra OCx, ngắt OVF/COMPA/COMPB, Input capture (Timer1). Timer2 có chế độ async "
     "32.768 kHz. Timer1 ATtiny85 dùng được PLL 64 MHz.", "ISR(TIMERx_..._vect)"],
    ["USART0 (ATmega328P)", "Chế độ: không đồng bộ, đồng bộ master, đồng bộ slave (chân XCK = PD4), "
     "cực tính XCK, baud (báo sai số), U2X, khung dữ liệu, ngắt RX/TX/UDRE, bộ đệm vòng RX, printf.",
     "usart_putc, usart_puts, usart_available, usart_getc, printf"],
    ["SPI (ATmega328P)", "Master/slave, mode 0–3, tốc độ SCK, thứ tự bit, ngắt.", "spi_transfer (khi không bật ngắt SPI)"],
    ["TWI (I2C) (ATmega328P)", "Master: tần số SCL, pull-up. Slave: địa chỉ 7 bit, general call, "
     "kích thước bộ đệm.", "Master: i2c_start, i2c_write, i2c_read(ack), i2c_stop. "
     "Slave: twi_rx_buf, twi_rx_count, twi_rx_done, twi_tx_buf"],
    ["USI (ATtiny85)", "SPI (DO=PB1, DI=PB0, USCK=PB2) hoặc I2C master.", "usi_spi_transfer; usi_i2c_start, usi_i2c_write, usi_i2c_read, usi_i2c_stop, usi_i2c_probe"],
    ["ADC", "Tham chiếu, prescaler, chọn kênh, căn trái 8 bit, nguồn kích, ngắt.", "read_adc(ch)"],
    ["Analog Comparator", "Ngõ vào, ngắt theo cạnh, kích Input capture.", "AC_OUTPUT()"],
    ["Watchdog", "Tắt / ngắt / reset / ngắt + reset, thời gian timeout.", "ISR(WDT_vect); chế độ reset tự thêm lệnh wdr trong vòng lặp"],
    ["Sleep / Power", "Chế độ ngủ, tắt clock ngoại vi không dùng (PRR).", "enter_sleep()"],
])
h2("7.1. Tính timer theo chu kỳ ngắt")
img("03_timer1.png", "Hình 4 – Trang Timer1")
p("Bấm \"Tính theo chu kỳ ngắt…\", nhập chu kỳ mong muốn (ví dụ 1 ms hoặc 1 s). Công cụ chọn "
  "prescaler, chế độ CTC và giá trị OCR sao cho sai số nhỏ nhất.")
h2("7.2. USART đồng bộ")
b("Master: XCK (PD4) là output, tần số XCK = F_CPU / (2·(UBRR+1)).",
  "Slave: XCK là input, clock lấy từ master; XCK không được vượt F_CPU/4.",
  "Ở chế độ đồng bộ U2X tự tắt.")
h2("7.3. TWI slave")
p("Ví dụ xử lý dữ liệu master gửi xuống, đặt trong vòng lặp chính:")
code("""
    if (twi_rx_done) {
        twi_rx_done = 0;
        /* twi_rx_buf[0 .. twi_rx_count-1] la du lieu vua nhan */
        twi_tx_buf[0] = twi_rx_buf[0] + 1;   /* du lieu tra ve khi master doc */
    }
""")

h1("8. Viết code của bạn (USER CODE)")
p("Chỉ viết code vào giữa các cặp chú thích:")
code("""
    /* USER CODE BEGIN WHILE */
        LED_TOGGLE();
        _delay_ms(500);
    /* USER CODE END WHILE */
""")
b("Mỗi lần Lưu, công cụ sinh lại file nhưng giữ nguyên code trong các khối USER CODE.",
  "Code trong một hàm ngắt đi theo hàm ngắt đó, kể cả khi đổi kiểu đầu ra (ví dụ từ main.c sang "
  "timer.c rồi sang .ino).",
  "Nếu bạn tắt một ngắt đang có code, code đó được giữ lại trong khối USER CODE 4 dưới dạng "
  "#if 0 … #endif để không mất.",
  "File sinh cũ không còn dùng (ví dụ main.c sau khi chuyển sang .ino) được chuyển vào thư mục _old/.",
  "Code viết ngoài các khối USER CODE sẽ bị ghi đè.")
table(["Khối", "Vị trí"], [
    ["Includes, Defines, Variables, Prototypes", "Đầu file"],
    ["0", "Trước main() / setup(): hàm của bạn"],
    ["1", "Đầu main() / setup(), trước khi khởi tạo"],
    ["2", "Sau khi khởi tạo và sei()"],
    ["WHILE", "Trong while(1) hoặc loop()"],
    ["Tên vector (ví dụ TIMER1_COMPA_vect)", "Trong hàm ngắt tương ứng"],
    ["4", "Cuối file"],
])

h1("9. Build, nạp chip, ghi fuse")
h2("9.1. Kiểu AVR-GCC")
b("Build (F7): lưu project rồi chạy avr-gcc, tạo build\\main.hex. Kết quả ở tab Output.",
  "Nạp flash (F8): build rồi gọi avrdude với Mạch nạp và Cổng đã chọn.",
  "Có thể build ngoài công cụ bằng lệnh make trong thư mục project, hoặc thêm các file .c vào "
  "Microchip Studio.")
h2("9.2. Kiểu Arduino")
b("Build (F7): arduino-cli compile với board đã chọn.",
  "Nạp (F8): Mạch nạp = \"Arduino bootloader\" thì nạp qua cổng COM (bắt buộc nhập Cổng, ví dụ COM3). "
  "Chọn USBasp, Arduino as ISP… thì nạp qua mạch nạp (ATtiny85 luôn dùng cách này).",
  "Thư mục project chính là thư mục sketch, mở được bằng Arduino IDE.")
h2("9.3. Mạch nạp hỗ trợ")
p("USBasp, Arduino bootloader (Uno/Nano), Arduino as ISP (stk500v1, 19200), AVRISP, "
  "STK500v2 / AVRISP mkII clone, USBtinyISP, Atmel-ICE (ISP), PICkit 4 (ISP).")
h2("9.4. Ghi fuse")
p("Bấm Ghi fuse. Công cụ hiện giá trị Low/High/Ext và F_CPU sau khi ghi, hỏi xác nhận rồi mới "
  "chạy avrdude. Lệnh avrdude cũng có sẵn ở tab Fuse để chạy tay.")
note("Chip ATtiny85/ATmega328P mới xuất xưởng chạy RC 8 MHz chia 8 = 1 MHz. Nếu bạn chọn thạch anh "
     "ngoài, chỉ ghi fuse khi thạch anh đã được gắn, nếu không chip sẽ không chạy cho tới khi có "
     "clock.")

h1("10. Dùng với Arduino – lưu ý")
img("06_warn.png", "Hình 5 – Tab Cảnh báo khi dùng kiểu Arduino")
b("Timer0 phục vụ millis() và delay(). Không bật ngắt tràn Timer0: sketch sẽ lỗi biên dịch vì trùng "
  "ISR với core.",
  "Không dùng Serial cùng lúc với USART do công cụ sinh; không dùng Wire cùng lúc với TWI.",
  "Không dùng bộ chia CLKPR lúc chạy: millis(), delay() và Serial sẽ sai.",
  "Cấu hình lại Timer1/Timer2 làm analogWrite() trên các chân đó không đúng.",
  "Clock trong công cụ phải khớp với board; nếu lệch, khi biên dịch có dòng #warning. "
  "Dùng nút \"Đặt clock theo board\".")

h1("11. File project")
table(["File", "Mô tả"], [
    ["<Tên>.avrw", "Cấu hình (JSON). Mở lại bằng nút Mở."],
    ["main.c, Makefile", "Kiểu AVR-GCC."],
    ["<Tên>.ino", "Kiểu Arduino."],
    ["main.h / board.h", "Khi tách file: label chân và include chung."],
    ["timer.c/h, usart.c/h, …", "Khi tách file: mỗi ngoại vi một cặp."],
    ["build\\", "File .elf / .hex sau khi build."],
    ["_old\\", "File sinh cũ không còn dùng."],
])

h1("12. Xử lý sự cố")
table(["Hiện tượng", "Cách xử lý"], [
    ["\"Không tìm thấy avr-gcc / avrdude\"", "Cài Arduino IDE hoặc Microchip Studio, hoặc thêm thư mục bin vào PATH."],
    ["\"Không tìm thấy arduino-cli\"", "Cài Arduino CLI hoặc Arduino IDE 2."],
    ["avrdude báo \"cannot set sck period\" / \"target doesn't answer\"",
     "Kiểm tra dây ISP, nguồn cho chip, và chip có clock (fuse thạch anh nhưng không gắn thạch anh)."],
    ["Chân hiện màu đỏ", "Hai chức năng dùng chung một chân; xem tab Cảnh báo để biết chân nào."],
    ["Build Arduino lỗi \"multiple definition of __vector_16\"", "Tắt ngắt tràn Timer0 (core Arduino đã dùng)."],
    ["Code mất sau khi lưu", "Chỉ code trong khối USER CODE được giữ. Xem khối USER CODE 4 (#if 0) và thư mục _old\\."],
])

h1("13. Kiểm thử")
p("Chạy python tests\\regress.py 150 12: sinh 150 cấu hình ngẫu nhiên mỗi chip, biên dịch kiểu "
  "1 file và tách file bằng avr-gcc -Wall -Wextra -Werror; thêm 12 cấu hình mỗi chip xuất .ino "
  "biên dịch bằng arduino-cli.")
p("Chạy python tools\\guide_examples.py: biên dịch toàn bộ ví dụ trong hướng dẫn này (kiểu AVR-GCC và "
  "Arduino). Sinh lại tài liệu: python tools\\make_guide.py.")


TITLE = T("Hướng dẫn sử dụng AVR CodeWizard")
SUBTITLE = T("Công cụ sinh code cho ATmega328P và ATtiny85 – AVR-GCC và Arduino")
TOC_TITLE = T("Mục lục")
TOC_HINT = T("Mở bằng Word: nếu chưa thấy mục lục, nhấp chuột phải vào đây → Update Field.")
SEE_WORD = T("xem bản Word")
TIP_WORD = T("Mẹo")
if MISSING:
    with open(os.path.join(HERE, "guide_missing.txt"), "w", encoding="utf-8") as f:
        f.write("\n=====\n".join(MISSING))
    print(f"{len(MISSING)} texts have no English translation -> tools/guide_missing.txt")
    sys.exit(1)

# ======================================================================== DOCX
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for m in ("left_margin", "right_margin"):
    setattr(sec, m, Cm(2))
sec.top_margin = sec.bottom_margin = Cm(2)
W = sec.page_width - sec.left_margin - sec.right_margin

st = doc.styles
st["Normal"].font.name = "Calibri"
st["Normal"].font.size = Pt(11)
st["Normal"].paragraph_format.space_after = Pt(6)
for name, size, before in (("Title", 26, 0), ("Heading 1", 16, 18), ("Heading 2", 13, 12),
                           ("Heading 3", 11, 8)):
    s = st[name]
    s.font.name = "Calibri"
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True
    rpr = s.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        rf.attrib.pop(qn(a), None)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), color)
    tcPr.append(sh)


def border_box(par, color="1F3A5F"):
    pPr = par._p.get_or_add_pPr()
    bd = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "4")
        e.set(qn("w:color"), color)
        bd.append(e)
    pPr.append(bd)


doc.add_paragraph(TITLE, style="Title")
sub = doc.add_paragraph(SUBTITLE)
sub.runs[0].italic = True
sub.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)

# table of contents (Word fills it in when the file is opened: updateFields)
toc_t = doc.add_paragraph(TOC_TITLE)
toc_t.runs[0].bold = True
toc_t.runs[0].font.size = Pt(14)
toc = doc.add_paragraph()
for tag, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None),
                 ("text", TOC_HINT),
                 ("end", None)):
    r = toc.add_run()
    if tag == "text":
        r.text = txt
    elif tag:
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), tag)
        r._r.append(e)
    else:
        e = OxmlElement("w:instrText")
        e.set(qn("xml:space"), "preserve")
        e.text = txt
        r._r.append(e)
upd = OxmlElement("w:updateFields")
upd.set(qn("w:val"), "true")
doc.settings.element.append(upd)
pb = doc.add_paragraph()
pb.add_run().add_break(__import__("docx.enum.text", fromlist=["WD_BREAK"]).WD_BREAK.PAGE)

for kind, val in C:
    if kind == "h1":
        doc.add_heading(val, level=1)
    elif kind == "h2":
        doc.add_heading(val, level=2)
    elif kind == "h3":
        hq = doc.add_heading(val, level=3)
        for r in hq.runs:
            r.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)
    elif kind == "tip":
        q = doc.add_paragraph()
        border_box(q, "2E75B6")
        pPr = q._p.get_or_add_pPr()
        sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear")
        sh.set(qn("w:color"), "auto")
        sh.set(qn("w:fill"), "EAF2FB")
        pPr.append(sh)
        q.add_run(val)
    elif kind == "p":
        doc.add_paragraph(val)
    elif kind == "b":
        doc.add_paragraph(val, style="List Bullet")
    elif kind == "n":
        for i, t in enumerate(val, 1):
            q = doc.add_paragraph(style="List Paragraph")
            q.paragraph_format.left_indent = Cm(0.9)
            q.paragraph_format.first_line_indent = Cm(-0.6)
            r = q.add_run(f"{i}.\t")
            r.bold = True
            q.add_run(t)
            q.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
    elif kind in ("code", "code_small"):
        for k, line in enumerate(val.split("\n")):
            q = doc.add_paragraph()
            pf = q.paragraph_format
            pf.space_after = Pt(0) if k < val.count("\n") else Pt(8)
            pf.space_before = Pt(0)
            pf.left_indent = Cm(0.5)
            pf.keep_with_next = k < val.count("\n") and val.count("\n") < 20   # keep short blocks on one page
            r = q.add_run(line if line else " ")
            r.font.name = "Consolas"
            r.font.size = Pt(9.5 if kind == "code" else 8.5)
            pPr = q._p.get_or_add_pPr()
            sh = OxmlElement("w:shd")
            sh.set(qn("w:val"), "clear")
            sh.set(qn("w:color"), "auto")
            sh.set(qn("w:fill"), "F2F2F2")
            pPr.append(sh)
    elif kind == "img":
        f, cap = val
        q = doc.add_paragraph()
        q.alignment = 1
        q.paragraph_format.keep_with_next = True
        q.add_run().add_picture(os.path.join(IMG, f), width=W)
        c = doc.add_paragraph(cap)
        c.alignment = 1
        c.runs[0].italic = True
        c.runs[0].font.size = Pt(9.5)
    elif kind == "note":
        q = doc.add_paragraph()
        border_box(q, "C0392B")
        r = q.add_run(val)
        r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x10)
    elif kind == "table":
        head, rows, widths, mono = val
        t = doc.add_table(rows=1, cols=len(head))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        widths = widths or {2: [0.3, 0.7], 3: [0.24, 0.46, 0.30], 4: [0.25] * 4}[len(head)]
        for i, h in enumerate(head):
            cell = t.rows[0].cells[i]
            cell.text = ""
            r = cell.paragraphs[0].add_run(h)
            r.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            shade(cell, "1F3A5F")
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = v
        for ri, row in enumerate(t.rows):
            if ri == 0:   # repeat header row on every page
                trPr = row._tr.get_or_add_trPr()
                th = OxmlElement("w:tblHeader")
                th.set(qn("w:val"), "true")
                trPr.append(th)
            for i, cell in enumerate(row.cells):
                cell.width = int(W * widths[i])
                for q in cell.paragraphs:
                    q.paragraph_format.space_after = Pt(2)
                    # small tables: keep on one page (header never alone at the bottom)
                    q.paragraph_format.keep_with_next = len(rows) <= 9 and ri < len(rows)
                    for r in q.runs:
                        r.font.size = Pt(10)
                        if ri and i in mono and cell.text.isascii():
                            r.font.name = "Consolas"
                            r.font.size = Pt(9)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

# page numbers in footer
fp = sec.footer.paragraphs[0]
fp.alignment = 1
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    r = fp.add_run()
    if tag:
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), tag)
    else:
        e = OxmlElement("w:instrText")
        e.set(qn("xml:space"), "preserve")
        e.text = txt
    r._r.append(e)

dst = os.path.join(OUT, FILE + ".docx")
try:
    doc.save(dst)
except PermissionError:   # the old file is open in Word
    dst = os.path.join(OUT, FILE + "_new.docx")
    doc.save(dst)
    print(FILE + ".docx is open in Word -> saved as", dst)

# ======================================================================== TXT
L = [TITLE.center(78), SUBTITLE.center(78), ""]
wrap = lambda t, ind="", sub="": textwrap.fill(t, 78, initial_indent=ind, subsequent_indent=sub)
for kind, val in C:
    if kind == "h1":
        L += ["", "=" * 78, val.upper(), "=" * 78]
    elif kind == "h2":
        L += ["", val, "-" * len(val)]
    elif kind == "h3":
        L += ["", "> " + val]
    elif kind == "tip":
        L += ["", wrap(TIP_WORD + ": " + val, "  * ", "    "), ""]
    elif kind == "p":
        L += [wrap(val), ""]
    elif kind == "b":
        L.append(wrap(val, "  - ", "    "))
    elif kind == "n":
        L += [wrap(t, f"  {i}. ", "     ") for i, t in enumerate(val, 1)] + [""]
    elif kind in ("code", "code_small"):
        L += [""] + ["    " + x for x in val.split("\n")] + [""]
    elif kind == "img":
        L += [f"  [{val[1]} – {SEE_WORD}]", ""]
    elif kind == "note":
        L += ["", wrap(val, "  !! ", "     "), ""]
    elif kind == "table":
        head, rows = val[0], val[1]
        for row in rows:
            L.append(wrap(row[0], "  * ", "    "))
            for h, v in zip(head[1:], row[1:]):
                if v:
                    L.append(wrap(f"{h}: {v}", "      ", "      "))
        L.append("")
txt = "\n".join(L).replace("\n\n\n", "\n\n").replace("\n\n\n", "\n\n")
with open(os.path.join(OUT, FILE + ".txt"), "w", encoding="utf-8-sig", newline="\r\n") as f:
    f.write(txt + "\n")
print("done", LANG, os.path.join(OUT, FILE))

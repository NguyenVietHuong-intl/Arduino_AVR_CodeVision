"""Examples for the user guide, written the way an Arduino user thinks.

Each example has: the Arduino code it replaces, the clicks in AVR CodeWizard, the configuration those
clicks produce (used by the test) and the code the user types into the USER CODE blocks.
`python tools/guide_examples.py` builds every example as AVR-GCC (main.c) and as an Arduino sketch
(.ino) and compiles them, so the code printed in the guide is known to compile.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LANG = "vi"   # set by make_guide
TR = lambda s: s   # make_guide sets it to the guide translator (English mode)
from app.codegen import generate_files  # noqa: E402
from app.model import default_config  # noqa: E402
from app.toolchain import find_tool  # noqa: E402


def _pin(c, pin, mode, label=""):
    c["pins"][pin].update(mode=mode, label=label)


def _serial(c, rx=True):
    c["usart"].update(tx=True, rx=rx, rxie=rx, printf=True, baud=9600)


# ---------------------------------------------------------------- configs (what the clicks do)
def cfg_blink(c):
    _pin(c, "PB5", "out0", "LED")


def cfg_button(c):
    _pin(c, "PB5", "out0", "LED")
    _pin(c, "PD2", "in_pu", TR("NUT"))


def cfg_serial(c):
    _serial(c)


def cfg_adc(c):
    _serial(c, rx=False)
    c["adc"].update(en=True, ref=1, channels=[0])


def cfg_pwm(c):
    c["t2"].update(cs=4, wgm=3, coma=2)


def cfg_int0(c):
    _pin(c, "PB5", "out0", "LED")
    _pin(c, "PD2", "in_pu", TR("NUT"))
    c["exti"].update(int0=True, int0_sense=2)


def cfg_timer(c):
    _pin(c, "PB5", "out0", "LED")
    c["t1"].update(cs=3, wgm=4, ocra=249, compa=True)


def cfg_i2c(c):
    _serial(c, rx=False)
    c["twi"].update(en=True, role="master", hz=100_000)


def cfg_tiny(c):
    _pin(c, "PB0", "out0", "LED")
    c["adc"].update(en=True, ref=0, channels=[1])


# ---------------------------------------------------------------- the examples
# blocks: {USER CODE block name: code}. Code is written with the indentation it has in the file.
EXAMPLES = [
    dict(
        key="blink", title="Nhấp nháy LED (Blink)", device="ATmega328P", cfg=cfg_blink,
        arduino="""
void setup() {
  pinMode(13, OUTPUT);
}

void loop() {
  digitalWrite(13, HIGH);
  delay(500);
  digitalWrite(13, LOW);
  delay(500);
}""",
        steps=[
            "Chân D13 của Uno là PB5 (chân 19). Click chân PB5 trên hình chip, chọn \"GPIO Output = 0\".",
            "Click lại PB5, chọn \"Đặt label…\", gõ LED.",
            "Không cần viết gì cho setup(): lệnh pinMode đã nằm sẵn trong hàm gpio_init() được sinh ra.",
        ],
        blocks={"WHILE": """
        LED_HIGH();
        _delay_ms(500);
        LED_LOW();
        _delay_ms(500);"""},
        explain=[
            "LED_HIGH() / LED_LOW() thay cho digitalWrite(13, HIGH/LOW). Có thêm LED_TOGGLE() để đảo trạng thái.",
            "_delay_ms(500) thay cho delay(500). Ở kiểu Arduino (.ino) bạn vẫn dùng delay() bình thường.",
        ],
    ),
    dict(
        key="button", title="Đọc nút nhấn (digitalRead)", device="ATmega328P", cfg=cfg_button,
        arduino="""
void setup() {
  pinMode(13, OUTPUT);
  pinMode(2, INPUT_PULLUP);
}

void loop() {
  if (digitalRead(2) == LOW)
    digitalWrite(13, HIGH);
  else
    digitalWrite(13, LOW);
}""",
        steps=[
            "PB5 (D13): \"GPIO Output = 0\", label LED (như ví dụ Blink).",
            "PD2 (D2, chân 4): click, chọn \"GPIO Input pull-up\", đặt label NUT.",
        ],
        blocks={"WHILE": """
        if (NUT_READ() == 0)
            LED_HIGH();
        else
            LED_LOW();"""},
        explain=[
            "NUT_READ() thay cho digitalRead(2): trả về 0 (LOW) hoặc 1 (HIGH).",
            "Nút nối giữa chân và GND; khi nhấn thì đọc được 0 vì đã bật pull-up.",
        ],
    ),
    dict(
        key="serial", title="Serial: gửi và nhận ký tự", device="ATmega328P", cfg=cfg_serial,
        arduino="""
void setup() {
  Serial.begin(9600);
  Serial.println("Xin chao!");
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    Serial.print("Nhan: ");
    Serial.println(c);
  }
}""",
        steps=[
            "Mở trang USART0: tick Receiver và Transmitter (hoặc click chân PD0 → RXD, PD1 → TXD).",
            "Baud rate = 9600.",
            "Tick \"Ngắt RX + bộ đệm vòng\" (để có usart_available()) và \"Chuyển printf() ra USART\".",
        ],
        blocks={
            "2": """
    printf("Xin chao!\\r\\n");""",
            "WHILE": """
        if (usart_available()) {
            char c = usart_getc();
            printf("Nhan: %c\\r\\n", c);
        }"""},
        explain=[
            "Serial.begin(9600) → nằm sẵn trong usart_init(), tốc độ chọn trên giao diện.",
            "Serial.print / println → printf(\"...\\r\\n\") hoặc usart_puts(\"...\").",
            "Serial.available() → usart_available(); Serial.read() → usart_getc().",
            "printf mặc định không in số thực (%f); in số nguyên bằng %d, %u, %ld.",
            "Ở kiểu .ino không dùng Serial cùng lúc với USART sinh ở đây (hai bên tranh nhau một phần cứng).",
        ],
    ),
    dict(
        key="adc", title="Đọc analog (analogRead)", device="ATmega328P", cfg=cfg_adc,
        arduino="""
void setup() {
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(A0);
  Serial.println(v);
  delay(200);
}""",
        steps=[
            "Click chân PC0 (A0, chân 23) → \"ADC0 (ADC)\". ADC được bật, tham chiếu AVCC giống Arduino.",
            "Bật Transmitter + printf ở trang USART0 như ví dụ Serial (không cần Receiver).",
        ],
        blocks={"WHILE": """
        unsigned int v = read_adc(0);
        printf("A0 = %u\\r\\n", v);
        _delay_ms(200);"""},
        explain=[
            "read_adc(0) thay cho analogRead(A0); số trong ngoặc là số kênh: A0 = 0 … A5 = 5.",
            "Kết quả 0 … 1023 như Arduino. Đổi ra mV: v * 5000UL / 1023.",
        ],
    ),
    dict(
        key="pwm", title="Băm xung PWM (analogWrite)", device="ATmega328P", cfg=cfg_pwm,
        arduino="""
void loop() {
  for (int i = 0; i < 256; i++) {
    analogWrite(11, i);
    delay(5);
  }
}""",
        steps=[
            "Click chân PB3 (D11, chân 17) → \"OC2A (PWM Timer2)\".",
            "Công cụ tự đặt Timer2: clk/64, Fast PWM, ngõ ra OC2A không đảo → tần số 976 Hz. "
            "Chân PB3 tự thành output.",
            "(Arduino Uno để chân 11 ở 490 Hz, chế độ PWM Phase Correct. Muốn giống hệt thì ở trang Timer2 "
            "chọn Chế độ = \"PWM Phase Correct (TOP=0xFF)\".)",
        ],
        blocks={"WHILE": """
        for (int i = 0; i < 256; i++) {
            OCR2A = i;
            _delay_ms(5);
        }"""},
        explain=[
            "OCR2A = i thay cho analogWrite(11, i): 255 = luôn bật, 128 ≈ 50 %. "
            "Riêng OCR2A = 0 vẫn còn một xung rất hẹp (1 nhịp timer); analogWrite(…, 0) của Arduino thì tắt hẳn chân.",
            "Các chân PWM khác: D6 = OCR0A, D5 = OCR0B, D9 = OCR1A, D10 = OCR1B, D3 = OCR2B "
            "(bật ngõ ra tương ứng ở trang Timer).",
            "Ở kiểu .ino không dùng Timer0 cho PWM (D5, D6) vì Timer0 là của millis().",
        ],
    ),
    dict(
        key="int0", title="Ngắt ngoài (attachInterrupt)", device="ATmega328P", cfg=cfg_int0,
        arduino="""
volatile int dem = 0;

void nhan() {
  dem++;
  digitalWrite(13, !digitalRead(13));
}

void setup() {
  pinMode(13, OUTPUT);
  pinMode(2, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(2), nhan, FALLING);
}

void loop() {
}""",
        steps=[
            "PB5: Output = 0, label LED. PD2: Input pull-up, label NUT.",
            "Click PD2 → \"INT0\". Ở trang \"Ngắt ngoài / Pin change\", \"Kích hoạt khi\" = Cạnh xuống (FALLING).",
            "Code sinh ra đã có hàm ISR(INT0_vect) với khối USER CODE INT0_vect: viết thân hàm nhan() vào đó.",
        ],
        blocks={
            "Variables": """
volatile int dem = 0;""",
            "INT0_vect": """
    dem++;
    LED_TOGGLE();"""},
        explain=[
            "attachInterrupt(…, FALLING) → bật INT0 + chọn Cạnh xuống trên giao diện; hàm ngắt là ISR(INT0_vect).",
            "Biến dùng chung giữa ngắt và vòng lặp phải khai báo volatile (giống Arduino).",
            "D3 là INT1. Chân khác dùng PCINT (ngắt đổi mức) ở trang Ports, cột PCINT.",
        ],
    ),
    dict(
        key="timer", title="Đếm thời gian 1 ms (millis)", device="ATmega328P", cfg=cfg_timer,
        arduino="""
unsigned long truoc = 0;

void loop() {
  if (millis() - truoc >= 1000) {
    truoc += 1000;
    digitalWrite(13, !digitalRead(13));
  }
}""",
        steps=[
            "PB5: Output = 0, label LED.",
            "Trang Timer1: bấm \"Tính theo chu kỳ ngắt…\", nhập 1 (ms). Công cụ đặt clk/64, CTC, OCR1A = 249 "
            "và bật ngắt Compare Match A.",
        ],
        blocks={
            "Variables": """
volatile unsigned long tick_ms = 0;""",
            "0": """
unsigned long lay_ms(void)
{
    unsigned long t;
    cli();
    t = tick_ms;
    sei();
    return t;
}""",
            "TIMER1_COMPA_vect": """
    tick_ms++;""",
            "WHILE": """
        static unsigned long truoc = 0;
        if (lay_ms() - truoc >= 1000) {
            truoc += 1000;
            LED_TOGGLE();
        }"""},
        explain=[
            "Ngắt Timer1 chạy mỗi 1 ms và tăng tick_ms; lay_ms() đóng vai trò millis().",
            "cli()/sei() khi đọc biến 4 byte để không bị ngắt chen vào giữa.",
            "Ở kiểu .ino đã có millis() sẵn; dùng cách này khi cần một nhịp riêng (ví dụ 100 µs).",
        ],
    ),
    dict(
        key="i2c", title="I2C: quét địa chỉ (Wire)", device="ATmega328P", cfg=cfg_i2c,
        arduino="""
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("Thay: 0x");
      Serial.println(a, HEX);
    }
  }
}""",
        steps=[
            "Click chân PC4 (A4) → \"SDA (TWI/I2C)\". Trang TWI: Vai trò = Master, tần số 100 kHz.",
            "Bật Transmitter + printf ở trang USART0.",
        ],
        blocks={"2": """
    for (unsigned char a = 1; a < 127; a++) {
        if (i2c_start(a << 1))
            printf("Thay: 0x%02X\\r\\n", a);
        i2c_stop();
    }"""},
        explain=[
            "i2c_start(dia_chi << 1) bắt đầu và gửi địa chỉ ghi; trả về 1 nếu thiết bị trả lời (ACK).",
            "Đọc: i2c_start((dia_chi << 1) | 1), rồi i2c_read(1) cho các byte giữa, i2c_read(0) cho byte cuối, "
            "cuối cùng i2c_stop().",
            "Ghi: i2c_start(dia_chi << 1); i2c_write(byte); …; i2c_stop().",
        ],
    ),
    dict(
        key="tiny", title="ATtiny85: LED sáng theo biến trở", device="ATtiny85", cfg=cfg_tiny,
        arduino="""
void setup() {
  pinMode(0, OUTPUT);
}

void loop() {
  if (analogRead(A1) > 512)
    digitalWrite(0, HIGH);
  else
    digitalWrite(0, LOW);
}""",
        steps=[
            "Chọn Chip = ATtiny85. Nguồn clock mặc định RC nội 8 MHz.",
            "PB0 (chân 5): Output = 0, label LED.",
            "Click PB2 (chân 7) → \"ADC1 (ADC)\". Tham chiếu VCC.",
        ],
        blocks={"WHILE": """
        if (read_adc(1) > 512)
            LED_HIGH();
        else
            LED_LOW();"""},
        explain=[
            "Trên ATtiny85: A1 = PB2, A2 = PB4, A3 = PB3; số kênh của read_adc() là số sau chữ A.",
            "Nhớ ghi fuse một lần (nút Ghi fuse) để chip chạy đúng 8 MHz; chip mới chạy 1 MHz.",
        ],
    ),
]


def make_cfg(ex: dict, target: str = "gcc") -> dict:
    c = default_config(ex["device"])
    c["project"]["name"] = ex["key"]
    ex["cfg"](c)
    c["output"]["target"] = target
    if ex["device"] == "ATtiny85":
        c["output"]["fqbn"] = "attiny:avr:ATtinyX5:cpu=attiny85,clock=internal8"
    return c


def tr_block(name: str, body: str) -> str:
    """Body of a USER CODE block in the guide language (the guide translates the whole block as one text)."""
    import textwrap
    wrapped = f"/* USER CODE BEGIN {name} */\n{textwrap.dedent(body.strip(chr(10)))}\n/* USER CODE END {name} */"
    t = TR(wrapped)
    return body if t == wrapped else "\n" + "\n".join(t.split("\n")[1:-1])


def fill(text: str, blocks: dict[str, str]) -> str:
    for name, body in blocks.items():
        body = tr_block(name, body)
        tag = f"/* USER CODE BEGIN {name} */"
        assert text.count(tag) == 1, (name, text.count(tag))
        text = text.replace(tag, tag + body.rstrip(), 1)
    return text


def build(ex: dict, target: str) -> dict[str, str]:
    files = generate_files(make_cfg(ex, target), ex["key"])
    main = next(iter(files))
    files[main] = fill(files[main], ex["blocks"])
    return files


def main() -> int:
    global TR
    if "--lang" in sys.argv and sys.argv[sys.argv.index("--lang") + 1] == "en":   # compile the English examples
        from app import i18n
        from guide_en import EN
        i18n.EN = EN
        i18n.set_lang("en")
        TR = i18n._tr
    gcc, cli = find_tool("avr-gcc"), find_tool("arduino-cli")
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        for ex in EXAMPLES:
            mmcu = "atmega328p" if ex["device"] == "ATmega328P" else "attiny85"
            for target in ("gcc", "arduino"):
                d = os.path.join(td, target, ex["key"])
                os.makedirs(d)
                files = build(ex, target)
                for n, t in files.items():
                    with open(os.path.join(d, n), "w", encoding="ascii", newline="\n") as f:
                        f.write(t)
                if target == "gcc":
                    cmd = [gcc, f"-mmcu={mmcu}", "-Os", "-std=gnu99", "-Wall", "-Wextra", "-Werror",
                           "-Wno-unused-function", "-o", os.path.join(d, "a.elf"),
                           *[os.path.join(d, n) for n in files if n.endswith(".c")]]
                else:
                    if not cli:
                        continue
                    cmd = [cli, "compile", "--fqbn", make_cfg(ex, target)["output"]["fqbn"], d]
                r = subprocess.run(cmd, capture_output=True, text=True)
                ok = r.returncode == 0
                bad += not ok
                print(f"{'OK  ' if ok else 'FAIL'} {ex['key']:7s} {target}")
                if not ok:
                    print((r.stdout + r.stderr)[-2500:])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

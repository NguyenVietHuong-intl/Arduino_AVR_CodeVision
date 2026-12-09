"""'What is behind it' for every guide example: register code cut from the real generated file
plus a plain explanation for students. The code shown is extracted from generate_files() at the time
the guide is built, so it always matches what the tool produces."""
from __future__ import annotations

import guide_examples
from guide_examples import build

# what to cut out of the generated main.c:
#   "fn:<start of a line>"  -> that function / ISR up to the closing "}" (with the comment line above)
#   "line:<prefix>"         -> every line starting with prefix (leading spaces removed)
REGS = {
    "blink": ["line:#define LED_HIGH", "line:#define LED_LOW", "line:#define LED_TOGGLE",
              "line:/* Port B:", "line:DDRB =", "line:PORTB ="],
    "button": ["line:#define NUT_READ", "line:/* Port D:", "line:DDRD =", "line:PORTD ="],
    "serial": ["fn:static void usart_init", "fn:ISR(USART_RX_vect)", "fn:void usart_putc"],
    "adc": ["line:#define ADC_VREF_TYPE", "fn:static void adc_init", "fn:unsigned int read_adc"],
    "pwm": ["fn:static void timer2_init"],
    "int0": ["line:/* INT0:", "line:EICRA =", "line:EIMSK =", "line:EIFR =", "fn:ISR(INT0_vect)"],
    "timer": ["fn:static void timer1_init"],
    "i2c": ["fn:static void i2c_init", "fn:unsigned char i2c_start"],
    "tiny": ["line:DDRB =", "line:#define ADC_VREF_TYPE", "fn:static void adc_init"],
}

EXPLAIN = {
    "blink": [
        "DDRB (Data Direction Register B): mỗi bit chọn hướng của một chân port B, 1 = output, 0 = input. "
        "(1<<DDB5) làm PB5 thành output, chính là pinMode(13, OUTPUT).",
        "PORTB: khi chân là output, bit = mức điện áp ra (1 = 5 V, 0 = 0 V). Ban đầu bằng 0 nên LED tắt.",
        "LED_HIGH() = PORTB |= (1<<5): OR với 0b00100000, chỉ bật bit 5, các bit khác giữ nguyên. "
        "Trình biên dịch dịch ra đúng 1 lệnh máy sbi 0x05,5 (2 chu kỳ = 0,125 µs ở 16 MHz).",
        "LED_LOW() = PORTB &= ~(1<<5): AND với 0b11011111, xoá riêng bit 5 (lệnh cbi).",
        "LED_TOGGLE() = PINB = (1<<5): trên ATmega328P/ATtiny85, ghi 1 vào một bit của PINx thì phần cứng "
        "đảo bit PORTx tương ứng (datasheet, chương I/O-Ports, \"Toggling the Pin\").",
    ],
    "button": [
        "PD2 là input (bit 2 của DDRD = 0) và bit 2 của PORTD = 1: với chân input, PORTx = 1 nghĩa là bật "
        "điện trở kéo lên bên trong chip (20–50 kΩ). Hai dòng này chính là pinMode(2, INPUT_PULLUP).",
        "PIND là thanh ghi chỉ đọc mức điện áp thật trên các chân port D.",
        "NUT_READ() = ((PIND >> 2) & 1): dịch phải 2 bit để bit 2 về vị trí 0, rồi & 1 để bỏ các bit khác. "
        "Kết quả 0 hoặc 1, giống digitalRead(2).",
    ],
    "serial": [
        "UBRR0 = 103 quyết định tốc độ baud. Công thức trong datasheet (chế độ thường): "
        "UBRR = F_CPU / (16 × baud) − 1 = 16 000 000 / (16 × 9600) − 1 ≈ 103. Baud thật = 16 000 000 / "
        "(16 × 104) = 9615, sai số +0,16 % (dưới khoảng 2 % là truyền ổn). Công cụ tự tính và in sai số "
        "ngay trong chú thích.",
        "UCSR0B: RXEN0 / TXEN0 bật bộ nhận / bộ phát (lúc này chân PD0 / PD1 do USART điều khiển). "
        "RXCIE0 bật ngắt \"nhận xong 1 byte\".",
        "UCSR0C: UCSZ01:UCSZ00 = 11 → 8 bit dữ liệu; UPM01:UPM00 = 00 → không parity; USBS0 = 0 → 1 stop bit. "
        "Tức là khung 8N1, giống Serial.begin(9600).",
        "ISR(USART_RX_vect): mỗi khi nhận đủ một byte, phần cứng gọi hàm này. Hàm đọc UDR0 và cất vào bộ "
        "đệm vòng rx_buffer. usart_available() chỉ trả về số byte đang chờ trong bộ đệm. Serial của Arduino "
        "cũng làm đúng như vậy.",
        "usart_putc(): chờ cờ UDRE0 (thanh ghi dữ liệu đã trống) rồi ghi byte vào UDR0. Phần cứng tự đẩy "
        "từng bit ra chân TX.",
    ],
    "adc": [
        "ADMUX: REFS1:REFS0 = 01 → điện áp tham chiếu là AVCC (5 V), giống Arduino. 4 bit thấp (MUX3:0) "
        "là số kênh, nên read_adc(0) chọn ADC0 = chân PC0 = A0.",
        "ADCSRA: ADEN = 1 bật bộ ADC. ADPS2:0 = 111 → chia clock cho 128: 16 MHz / 128 = 125 kHz. "
        "Datasheet yêu cầu 50–200 kHz để đạt đủ 10 bit; công cụ tự chọn bộ chia phù hợp với F_CPU.",
        "read_adc(): ghi ADSC = 1 để bắt đầu đo, chờ cờ ADIF lên 1 (đo xong), xoá ADIF bằng cách ghi 1 "
        "vào nó (quy tắc của AVR: cờ ngắt được xoá bằng cách ghi 1), rồi đọc ADCW (ADCL và ADCH ghép lại thành 10 bit).",
        "DIDR0: tắt bộ đệm số trên chân ADC0, giảm nhiễu và dòng tiêu thụ khi chân chỉ dùng cho analog.",
    ],
    "pwm": [
        "TCCR2A: WGM21:WGM20 = 11 (và WGM22 = 0 ở TCCR2B) → chế độ Fast PWM: bộ đếm TCNT2 đếm 0 → 255 rồi "
        "quay lại 0.",
        "COM2A1:COM2A0 = 10 → PWM không đảo: chân OC2A lên 1 khi bộ đếm về 0, xuống 0 khi bộ đếm bằng OCR2A. "
        "Vì vậy OCR2A càng lớn, xung càng rộng, LED càng sáng.",
        "TCCR2B: CS22:CS20 = 100 → clk/64: bộ đếm tăng mỗi 4 µs, 256 bước = 1,024 ms → tần số 976,6 Hz. "
        "Công cụ in sẵn tần số này trong chú thích.",
        "TIMSK2 = 0: không cần ngắt, phần cứng tự tạo xung, CPU rảnh hoàn toàn.",
    ],
    "int0": [
        "EICRA: ISC01:ISC00 = 10 → ngắt INT0 xảy ra ở cạnh xuống (FALLING). Các giá trị khác: 00 = mức thấp, "
        "01 = mọi thay đổi (CHANGE), 11 = cạnh lên (RISING).",
        "EIMSK: bit INT0 = 1 cho phép ngắt INT0.",
        "EIFR: ghi 1 vào INTF0 để xoá cờ cũ (nếu có), tránh nhảy vào ngắt ngay khi vừa bật.",
        "sei() bật bit I trong thanh ghi SREG, là \"công tắc tổng\" của mọi ngắt.",
        "ISR(INT0_vect): avr-gcc đặt địa chỉ hàm này vào ô INT0 của bảng vector ngắt. Khi có cạnh xuống, CPU "
        "tự nhảy tới đây. attachInterrupt() của Arduino làm cùng việc nhưng thêm một lần gọi hàm qua con trỏ.",
    ],
    "timer": [
        "TCCR1B: WGM13:WGM10 = 0100 (bit WGM12 = 1) → chế độ CTC: bộ đếm đếm tới OCR1A rồi tự về 0. "
        "CS12:CS10 = 011 → clk/64: 16 MHz / 64 = 250 kHz, mỗi nhịp 4 µs.",
        "OCR1A = 249 (0x00F9): đếm 0, 1, …, 249 là 250 nhịp × 4 µs = 1 ms. Là 249 chứ không phải 250 vì "
        "bộ đếm bắt đầu từ 0. Nút \"Tính theo chu kỳ ngắt…\" tự tính giá trị này.",
        "TIMSK1: OCIE1A = 1 → mỗi lần khớp, phần cứng gọi ISR(TIMER1_COMPA_vect).",
        "Thanh ghi 16 bit được ghi thành 2 nửa, byte cao (H) trước, byte thấp (L) sau. Datasheet yêu cầu thứ "
        "tự này vì AVR dùng một thanh ghi tạm chung cho các thanh ghi 16 bit.",
        "Trong lay_ms(), cli() / sei() cần thiết vì đọc biến 32 bit tốn 4 lệnh. Nếu ngắt chen vào giữa thì "
        "đọc được nửa cũ nửa mới. millis() của Arduino cũng tắt ngắt khi đọc.",
    ],
    "i2c": [
        "TWBR = 72, bộ chia trước (TWPS) = 1: SCL = F_CPU / (16 + 2 × TWBR × 4^TWPS) = 16 000 000 / (16 + 144) "
        "= 100 kHz. Bạn chỉ nhập 100 kHz, công cụ tự tìm TWBR và TWPS.",
        "TWCR là \"bảng điều khiển\" của I2C. Mỗi bước gửi lệnh bằng cách ghi TWINT = 1 (xoá cờ) cùng với "
        "TWSTA (tạo START), TWSTO (tạo STOP) hoặc TWEA (trả ACK), rồi chờ TWINT lên 1 lại, nghĩa là phần cứng "
        "đã làm xong bước đó.",
        "TWSR & 0xF8 là mã trạng thái (bảng trong datasheet, chương 2-wire Serial Interface): 0x08 = đã gửi "
        "START, 0x18 = địa chỉ + ghi được ACK, 0x40 = địa chỉ + đọc được ACK, 0x28 = byte dữ liệu được ACK. "
        "i2c_start() trả về 1 khi nhận được 0x18 hoặc 0x40.",
    ],
    "tiny": [
        "ATtiny85 chỉ có port B (PB0…PB5) nên chỉ có DDRB / PORTB / PINB. Bit 0 của DDRB = 1 → PB0 là output.",
        "ADMUX: REFS2:REFS0 = 000 → tham chiếu là VCC. MUX3:0 = 0001 → kênh ADC1 = chân PB2.",
        "ADCSRA: ADPS2:0 = 110 → chia 64: 8 MHz / 64 = 125 kHz (nằm trong 50–200 kHz).",
        "Tên thanh ghi giống ATmega328P (ADMUX, ADCSRA) nhưng vị trí và ý nghĩa vài bit khác nhau. Ví dụ "
        "ATtiny85 có thêm REFS2, và bảng kênh MUX cũng khác. Viết tay rất dễ nhầm; công cụ sinh đúng theo "
        "từng chip.",
    ],
}


def reg_code(ex: dict) -> str:
    """Cut the register code listed in REGS out of the example's generated main.c."""
    lines = build(ex, "gcc")[next(iter(build(ex, "gcc")))].split("\n")
    out: list[str] = []
    for spec in REGS[ex["key"]]:
        kind, key = spec.split(":", 1)
        key = key.replace("NUT", guide_examples.TR("NUT"))
        found = False
        for i, ln in enumerate(lines):
            if kind == "line" and ln.strip().startswith(key):
                out.append(ln.strip())
                found = True
            elif kind == "fn" and ln.startswith(key) and i + 1 < len(lines) and lines[i + 1] == "{":
                start = i - 1 if i and lines[i - 1].startswith("/*") else i
                j = i
                while lines[j] != "}":
                    j += 1
                if out:
                    out.append("")
                out += lines[start:j + 1]
                found = True
                break
        assert found, (ex["key"], spec)
    return "\n".join(wrap_long(x) for x in out)


def wrap_long(line: str, width: int = 92) -> str:
    """Break a long register line after a '|' so it fits the page (still valid C)."""
    if len(line) <= width or " | " not in line:
        return line
    ind = len(line) - len(line.lstrip())
    cont = " " * (line.index("=") + 2) if "=" in line else " " * (ind + 4)
    parts, cur = [], ""
    for tok in line.split(" | "):
        piece = tok if not cur else cur + " | " + tok
        if len(piece) > width and cur:
            parts.append(cur + " |")
            cur = cont + tok.lstrip()
        else:
            cur = piece
    parts.append(cur)
    return "\n".join(parts)

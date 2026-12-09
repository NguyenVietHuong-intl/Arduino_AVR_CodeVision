"""Guide chapters for Arduino users: pin map, command map, where setup()/loop() go, worked examples.

Called from make_guide.py with its content helpers, so the text lives in one place.
The example code comes from guide_examples.py, which also compiles it.
"""
import textwrap

from guide_examples import EXAMPLES
from guide_registers import EXPLAIN, reg_code


def add_arduino_chapters(h1, h2, h3, p, b, n, code, table, note, tip, code_small):
    h1("Bắt đầu nhanh cho người quen Arduino")
    p("Nếu bạn đã viết code Arduino thì bạn đã biết gần hết. Khác biệt chính chỉ có ba điều:")
    n("pinMode(), Serial.begin(), cấu hình timer… không gõ bằng tay nữa mà chọn trên giao diện. "
      "Công cụ sinh sẵn các hàm khởi tạo (gpio_init(), usart_init()…) và gọi chúng giúp bạn.",
      "Chân được gọi theo tên của chip (PB5, PD2, PC0…) chứ không theo số D13, D2, A0. "
      "Bảng ở mục dưới cho biết chân nào là chân nào. Đặt label cho chân thì dùng tên đó luôn.",
      "Code của bạn viết vào các ô có sẵn, nằm giữa hai dòng /* USER CODE BEGIN … */ và "
      "/* USER CODE END … */. Ô WHILE tương đương loop(), ô 2 tương đương phần cuối của setup().")

    h2("Chân Arduino tương ứng với chân nào của chip")
    p("Arduino Uno, Nano và Pro Mini đều dùng ATmega328P với cách đánh số như sau "
      "(số chân là số trên vỏ DIP-28):")
    table(["Arduino", "Chân chip", "Chức năng thường dùng"], [
        ["D0 / D1", "PD0 / PD1 (chân 2, 3)", "RX / TX của Serial (USART)"],
        ["D2 / D3", "PD2 / PD3 (chân 4, 5)", "Ngắt ngoài INT0 / INT1; D3 có PWM (OC2B)"],
        ["D4", "PD4 (chân 6)", "XCK (USART đồng bộ)"],
        ["D5 / D6", "PD5 / PD6 (chân 11, 12)", "PWM Timer0 (OC0B / OC0A)"],
        ["D7", "PD7 (chân 13)", "Analog comparator AIN1"],
        ["D8", "PB0 (chân 14)", "Input capture ICP1, CLKO"],
        ["D9 / D10", "PB1 / PB2 (chân 15, 16)", "PWM Timer1 (OC1A / OC1B); D10 = SS của SPI"],
        ["D11 / D12 / D13", "PB3 / PB4 / PB5 (chân 17, 18, 19)", "SPI MOSI / MISO / SCK; D11 có PWM (OC2A); "
                                                                   "D13 có LED trên board"],
        ["A0 … A3", "PC0 … PC3 (chân 23 … 26)", "ADC kênh 0 … 3"],
        ["A4 / A5", "PC4 / PC5 (chân 27, 28)", "ADC 4 / 5; SDA / SCL của I2C"],
        ["RESET", "PC6 (chân 1)", "Chân reset"],
    ])
    p("ATtiny85 (core attiny của Arduino IDE):")
    table(["Arduino", "Chân chip", "Chức năng thường dùng"], [
        ["D0", "PB0 (chân 5)", "PWM (OC0A), SDA / DI"],
        ["D1", "PB1 (chân 6)", "PWM (OC0B / OC1A), DO"],
        ["D2 / A1", "PB2 (chân 7)", "ADC1, SCL / USCK, ngắt INT0"],
        ["D3 / A3", "PB3 (chân 2)", "ADC3, XTAL1"],
        ["D4 / A2", "PB4 (chân 3)", "ADC2, PWM (OC1B), XTAL2"],
        ["D5 / A0", "PB5 (chân 1)", "RESET (chỉ dùng làm I/O khi bật RSTDISBL – mất ISP!)"],
    ])

    h2("Lệnh Arduino và cách làm tương ứng")
    p("Cột giữa là việc bạn làm trên giao diện (chỉ làm một lần), cột phải là lệnh bạn gõ trong code.")
    table(["Arduino", "Trên giao diện", "Trong code"], [
        ["pinMode(13, OUTPUT)", "Click chân PB5 → GPIO Output = 0, Đặt label… LED", "(không cần gõ)"],
        ["pinMode(2, INPUT_PULLUP)", "Click PD2 → GPIO Input pull-up, label NUT", "(không cần gõ)"],
        ["digitalWrite(13, HIGH / LOW)", "", "LED_HIGH();  LED_LOW();"],
        ["digitalWrite(13, !digitalRead(13))", "", "LED_TOGGLE();"],
        ["digitalRead(2)", "", "NUT_READ()  (trả về 0 hoặc 1)"],
        ["delay(500)", "", "_delay_ms(500);  (kiểu .ino: delay(500) vẫn dùng được)"],
        ["delayMicroseconds(10)", "", "_delay_us(10);"],
        ["Serial.begin(9600)", "Trang USART0: Receiver, Transmitter, Baud = 9600, tick printf", "(không cần gõ)"],
        ["Serial.print(\"abc\")", "", "printf(\"abc\");  hoặc  usart_puts(\"abc\");"],
        ["Serial.println(x)", "", "printf(\"%d\\r\\n\", x);"],
        ["Serial.available()", "Tick \"Ngắt RX + bộ đệm vòng\"", "usart_available()"],
        ["Serial.read()", "", "usart_getc()"],
        ["analogRead(A0)", "Click PC0 → ADC0 (ADC)", "read_adc(0)"],
        ["analogWrite(11, 128)", "Click PB3 → OC2A (PWM Timer2)", "OCR2A = 128;"],
        ["attachInterrupt(0, ham, FALLING)", "Click PD2 → INT0, Kích hoạt khi = Cạnh xuống",
         "viết thân hàm vào ô USER CODE INT0_vect"],
        ["millis()", "Timer1 → Tính theo chu kỳ ngắt… = 1 ms", "tự đếm trong ô TIMER1_COMPA_vect (ví dụ 7)"],
        ["Wire.begin()", "Click PC4 → SDA (TWI/I2C), Master", "(không cần gõ)"],
        ["Wire.beginTransmission(a) / write / endTransmission()", "",
         "i2c_start(a << 1); i2c_write(x); i2c_stop();"],
        ["Wire.requestFrom(a, n) / read()", "", "i2c_start((a << 1) | 1); i2c_read(1) … i2c_read(0); i2c_stop();"],
        ["SPI.begin() / SPI.transfer(x)", "Trang SPI: Bật SPI, Master, mode, tốc độ", "spi_transfer(x)"],
        ["noInterrupts() / interrupts()", "", "cli(); / sei();"],
    ], widths=[0.31, 0.34, 0.35], mono=(0, 2))
    tip("Label do bạn đặt sẽ được viết HOA trong code: đặt label \"led\" thì dùng LED_HIGH(). "
        "Label phải là tên C hợp lệ (chữ, số, gạch dưới, không dấu, không bắt đầu bằng số).")

    h2("setup() và loop() nằm ở đâu")
    p("Kiểu AVR-GCC sinh ra hàm main(). Nó làm đúng việc mà Arduino làm ngầm: gọi setup() một lần, "
      "rồi gọi loop() mãi mãi. Bạn chỉ viết vào các ô USER CODE:")
    code("""
        /* USER CODE BEGIN Variables */
        volatile int dem = 0;           ← biến toàn cục (như đầu sketch Arduino)
        /* USER CODE END Variables */

        ISR(TIMER1_COMPA_vect)          ← hàm ngắt (như hàm trong attachInterrupt)
        {
            /* USER CODE BEGIN TIMER1_COMPA_vect */
            dem++;
            /* USER CODE END TIMER1_COMPA_vect */
        }

        /* USER CODE BEGIN 0 */
        void ham_cua_ban(void) { ... }  ← các hàm bạn tự viết
        /* USER CODE END 0 */

        int main(void)
        {
            gpio_init();                ← = pinMode(...)     : tự sinh
            usart_init();               ← = Serial.begin(...) : tự sinh
            sei();                      ← bật ngắt toàn cục

            /* USER CODE BEGIN 2 */
            printf("Bat dau\\r\\n");     ← phần còn lại của setup()
            /* USER CODE END 2 */

            while (1)
            {
                /* USER CODE BEGIN WHILE */
                LED_TOGGLE();           ← nội dung loop()
                _delay_ms(500);
                /* USER CODE END WHILE */
            }
        }
    """)
    table(["Ô USER CODE", "Tương đương trong Arduino"], [
        ["Includes", "Các dòng #include ở đầu sketch"],
        ["Variables", "Biến toàn cục ở đầu sketch"],
        ["0", "Các hàm bạn tự viết"],
        ["1", "Đầu setup(), trước khi các ngoại vi được khởi tạo (hiếm khi dùng)"],
        ["2", "Phần còn lại của setup()"],
        ["WHILE", "loop()"],
        ["<tên vector>_vect", "Hàm xử lý ngắt (attachInterrupt, ISR)"],
        ["4", "Cuối file: hàm phụ, code cũ được giữ lại"],
    ])
    p("Kiểu Arduino (.ino) thì giữ nguyên setup() và loop(): các hàm khởi tạo được gọi ở đầu setup(), "
      "ô 2 nằm ngay sau đó, ô WHILE nằm trong loop().")
    note("Chỉ viết trong các ô USER CODE. Phần nằm ngoài sẽ bị ghi đè khi bạn bấm Lưu lần sau "
         "(ví dụ sau khi đổi cấu hình). Muốn đổi pinMode, tốc độ Serial… thì đổi trên giao diện rồi Lưu.")

    h2("Nên chọn AVR-GCC hay Arduino (.ino)?")
    table(["", "AVR-GCC (main.c)", "Arduino (.ino)"], [
        ["Mở bằng", "Microchip Studio, VS Code + make, hoặc bấm Build ngay trong công cụ",
         "Arduino IDE, hoặc bấm Build ngay trong công cụ"],
        ["Dùng thư viện Arduino (Servo, LiquidCrystal…)", "Không", "Có"],
        ["delay(), millis(), Serial", "Không có, dùng _delay_ms, Timer, printf", "Có sẵn"],
        ["Timer0", "Dùng tự do", "Đã bị millis() dùng, không nên đổi"],
        ["Kích thước code", "Nhỏ nhất", "Lớn hơn (thêm core Arduino)"],
        ["Nạp", "USBasp, Arduino as ISP… (không cần bootloader)", "Qua cổng COM (bootloader) hoặc mạch nạp"],
    ])
    p("Gợi ý: mới chuyển từ Arduino và còn cần thư viện Arduino thì chọn .ino; muốn code gọn, "
      "chạy nhanh, hiểu rõ thanh ghi thì chọn AVR-GCC. Đổi qua lại bất cứ lúc nào: code trong các ô "
      "USER CODE được chuyển theo.")

    add_register_chapter(h1, h2, h3, p, b, n, code, table, note, tip, code_small)

    # ------------------------------------------------------------------ worked examples
    h1("Ví dụ từng bước (so sánh với code Arduino)")
    p("Mỗi ví dụ gồm: code Arduino quen thuộc → các bước bấm trên giao diện → đoạn code bạn gõ vào "
      "ô USER CODE → giải thích → thanh ghi đằng sau (phần cứng thực sự được cấu hình thế nào). Tất cả ví dụ dùng ATmega328P chạy thạch anh 16 MHz (như Arduino Uno), "
      "trừ ví dụ cuối dùng ATtiny85.")
    p("Các bước chung cho mọi ví dụ:")
    n("Bấm Mới, chọn Chip (ATmega328P hoặc ATtiny85).",
      "Ở trang Chip & Clock / Fuse: gõ Tên dự án, chọn Kiểu project (AVR-GCC hoặc Arduino .ino).",
      "Làm các bước riêng của ví dụ (bên dưới).",
      "Bấm Lưu, chọn thư mục. Mở file main.c (hoặc .ino) bằng trình soạn thảo, hoặc chép đoạn code vào "
      "đúng ô USER CODE rồi lưu file.",
      "Bấm Build (F7) để biên dịch, Nạp flash (F8) để nạp. Lần đầu với chip mới: bấm Ghi fuse.")
    tip("Mẹo: sau khi Lưu, bạn có thể sửa file code trong bất kỳ trình soạn thảo nào (Notepad++, VS Code, "
        "Arduino IDE). Lần Lưu sau, công cụ đọc lại file và giữ nguyên những gì bạn viết trong các ô USER CODE.")

    for i, ex in enumerate(EXAMPLES, 1):
        h2(f"Ví dụ {i}: {ex['title']}")
        h3("Code Arduino quen thuộc")
        code(ex["arduino"])
        h3("Bấm trên AVR CodeWizard")
        n(*ex["steps"])
        h3("Code bạn gõ vào các ô USER CODE")
        for name, body in ex["blocks"].items():
            body = textwrap.dedent(body.strip("\n"))
            code(f"/* USER CODE BEGIN {name} */\n{body}\n/* USER CODE END {name} */")
        h3("Giải thích")
        b(*ex["explain"])
        h3("Đằng sau là thanh ghi nào?")
        p("Đây là đoạn code công cụ sinh ra cho ví dụ này (trích từ file sinh ra; dòng dài được ngắt cho vừa trang):")
        code_small(reg_code(ex))
        b(*EXPLAIN[ex["key"]])
    p("Tất cả các ví dụ trên đã được biên dịch thử ở cả hai kiểu AVR-GCC và Arduino (.ino) bằng "
      "lệnh python tools\\guide_examples.py.")


# =============================================================================== why this tool
def add_why_chapter(h1, h2, h3, p, b, n, code, table, note, tip, code_small):
    h1("Công cụ này giúp gì cho bạn?")
    p("Có ba cách để lập trình một con AVR:")
    b("Arduino: nhanh, dễ, nhưng mọi thứ bị giấu trong thư viện. Bạn gọi digitalWrite() mà không biết "
      "chip thật sự làm gì.",
      "Viết tay từ datasheet: hiểu sâu nhất, nhưng phải tự tra hàng trăm trang, tự tính từng con số. "
      "Chỉ cần sai một bit là chương trình chạy sai mà rất khó tìm.",
      "AVR CodeWizard: bạn chọn trên giao diện như Arduino, công cụ viết ra code thanh ghi giống như viết "
      "tay từ datasheet, có chú thích từng bit. Vừa nhanh, vừa thấy rõ phần cứng.")
    table(["", "Arduino", "Viết tay từ datasheet", "AVR CodeWizard"], [
        ["Thấy thanh ghi", "Không, bị giấu trong core", "Có, nhưng tự tra từng bit",
         "Có: mỗi lựa chọn hiện thành một dòng thanh ghi có chú thích"],
        ["Tính UBRR, OCR, bộ chia, TWBR", "Tự động nhưng không thấy", "Tự tính tay, dễ sai",
         "Tự động, in cả kết quả và sai số"],
        ["Fuse (clock, BOD…)", "IDE đặt sẵn theo board", "Tự tính từng bit, dễ khoá chip",
         "Tính từ lựa chọn, cảnh báo fuse nguy hiểm"],
        ["Hai chức năng dùng chung một chân", "Không báo", "Không báo", "Tô đỏ chân + cảnh báo"],
        ["Kích thước và tốc độ", "Lớn hơn, chậm hơn", "Nhỏ, nhanh nhất", "Nhỏ, nhanh như viết tay"],
        ["Đổi cấu hình sau này", "Sửa code", "Sửa nhiều chỗ, dễ sót", "Đổi trên giao diện, code của bạn được giữ"],
    ], widths=[0.19, 0.24, 0.27, 0.30])

    h2("Những ưu điểm cụ thể")
    n("Học thanh ghi bằng cách nhìn: đổi một ô trên giao diện, khung Code bên phải đổi ngay. Ví dụ đổi "
      "Clock của Timer1 từ clk/64 sang clk/256, bạn thấy ba bit CS12:CS11:CS10 đổi từ 011 thành 100, và "
      "chú thích đổi từ \"tick 4 us\" thành \"tick 16 us\". Không cần đọc hết datasheet mới bắt đầu được.",
      "Không phải tính tay: tốc độ baud (UBRR) kèm sai số, giá trị timer theo chu kỳ mong muốn, tần số "
      "PWM, tần số I2C (TWBR), bộ chia ADC nằm trong 50–200 kHz, và cả ba byte fuse. "
      "Đây là những chỗ sinh viên hay tính sai nhất.",
      "Báo lỗi trước khi nạp: chân bị hai chức năng dùng chung thì tô đỏ. Tab Cảnh báo liệt kê các trường hợp "
      "như sai số baud quá lớn, fuse làm mất khả năng nạp, hay dùng chung với core Arduino.",
      "Code nhỏ và nhanh như viết tay. Đo thật bằng avr-gcc trên máy: chương trình Blink ở ví dụ 1 chiếm "
      "214 byte flash, còn Blink của Arduino IDE (board Uno) chiếm 924 byte. LED_HIGH() dịch ra 1 lệnh máy "
      "(2 chu kỳ); digitalWrite() là một hàm 66 lệnh, mỗi lần gọi mất khoảng 50 chu kỳ.",
      "Code dễ đọc như tài liệu: mỗi hàm init có chú thích nói rõ cấu hình (\"8N1, Baud 9600, error "
      "+0.16%\", \"Fast PWM: 976.562 Hz\"…). Mỗi thanh ghi được viết đủ 8 bit với đúng tên trong datasheet.",
      "Không mất code khi sửa cấu hình: code bạn viết trong các ô USER CODE được giữ lại mỗi lần sinh lại.",
      "Một cấu hình, hai đầu ra: xuất sketch .ino để dùng tiếp thư viện Arduino, hoặc main.c thuần C để "
      "học và làm sản phẩm. Có thể chuyển dần từ Arduino sang lập trình thanh ghi mà không phải viết lại.",
      "Tất cả trong một chỗ: chọn chân, sinh code, build, nạp flash, ghi fuse; không phải gõ lệnh avrdude.")

    h2("Học thanh ghi với công cụ này như thế nào?")
    p("Lộ trình gợi ý cho học sinh, sinh viên:")
    n("Làm các ví dụ ở mục 6 với kiểu Arduino (.ino) để thấy chương trình chạy giống như Arduino quen thuộc.",
      "Chuyển Kiểu project sang AVR-GCC, mở main.c, đọc các hàm *_init() và chú thích phía trên chúng.",
      "Đổi từng lựa chọn một trên giao diện và nhìn dòng nào trong khung Code thay đổi.",
      "Gặp tên bit lạ (CS12, UCSZ01, REFS0…), mở datasheet và tìm (Ctrl+F) đúng tên đó để đọc bảng giải thích.",
      "Tự kiểm tra: tính tay một con số rồi so với công cụ (xem bài tập bên dưới).")
    h3("Bài tập: tốc độ baud 115200 ở 16 MHz")
    p("Tính UBRR = 16 000 000 / (16 × 115200) − 1 ≈ 7,68. Công cụ làm tròn 16 000 000 / (16 × 115200) = 8,68 "
      "thành 9, nên UBRR = 8 và baud thật = 16 000 000 / (16 × 9) = 111 111, sai số −3,5 %. "
      "Sai số này quá lớn, dễ nhận sai ký tự, và công cụ sẽ báo trong tab Cảnh báo.")
    p("Tick \"Double speed (U2X)\" thì công thức dùng 8 thay cho 16: UBRR = 16, baud thật = 117 647, sai số "
      "+2,1 %, chấp nhận được. Đây chính là lý do Serial của Arduino luôn thử bật U2X trước (xem HardwareSerial.cpp trong core Arduino). Bạn tự thấy điều đó chỉ "
      "bằng một cú tick.")


# =============================================================================== registers
def add_register_chapter(h1, h2, h3, p, b, n, code, table, note, tip, code_small):
    h1("Thanh ghi đằng sau: đọc hiểu code sinh ra")
    p("Các hàm như LED_HIGH(), read_adc(), i2c_start() chỉ là lớp vỏ cho dễ dùng. Bên trong, mọi thứ "
      "đều là đọc và ghi thanh ghi. Hiểu thanh ghi thì bạn hiểu chip thật sự làm gì, và đọc được mọi "
      "code AVR khác.")

    h2("Thanh ghi là gì?")
    p("Thanh ghi là một ô nhớ 8 bit đặc biệt, nối thẳng vào phần cứng. Hãy hình dung nó như một dãy "
      "8 công tắc, đánh số từ bit 7 (trái) đến bit 0 (phải). Gạt công tắc lên (1) hay xuống (0) sẽ bật/tắt "
      "một chức năng thật: chân thành output, timer chạy, ngắt được phép…")
    code_small("""
bit:     7   6   5   4   3   2   1   0
DDRB = [ 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 ]  = 0b00100000 = 0x20 = 32
                 ^
                 bit 5 = 1  ->  chân PB5 là output
""")
    p("Mỗi bit có tên riêng trong datasheet (DDB5, CS12, TXEN0…). Tên đó được khai báo sẵn trong "
      "<avr/io.h> bằng chính số thứ tự của bit, ví dụ DDB5 = 5, nên có thể viết (1<<DDB5).")

    h2("Bốn phép toán bit cần nhớ")
    table(["Muốn", "Viết", "Ví dụ (bit 5 của PORTB)"], [
        ["Tạo mặt nạ bit n", "(1<<n)", "(1<<5) = 0b00100000"],
        ["Bật bit n, giữ các bit khác", "REG |= (1<<n);", "PORTB |= (1<<5);   // LED_HIGH()"],
        ["Tắt bit n, giữ các bit khác", "REG &= ~(1<<n);", "PORTB &= ~(1<<5);  // LED_LOW()"],
        ["Đảo bit n", "REG ^= (1<<n);", "PORTB ^= (1<<5);"],
        ["Đọc bit n (0 hoặc 1)", "(REG >> n) & 1", "(PINB >> 5) & 1    // LED_READ()"],
    ], widths=[0.30, 0.25, 0.45], mono=(1, 2))
    p("Ví dụ: PORTB đang là 0b00000001. Sau PORTB |= (1<<5) thì PORTB = 0b00100001: bit 5 được bật, "
      "bit 0 vẫn giữ nguyên. Nếu viết PORTB = (1<<5) thì bit 0 bị xoá mất. Đây là lỗi sinh viên hay gặp.")

    h2("GPIO: ba thanh ghi DDRx, PORTx, PINx")
    p("Mỗi port (B, C, D) có ba thanh ghi, mỗi bit ứng với một chân:")
    b("DDRx (Data Direction): 1 = output, 0 = input.",
      "PORTx: với output thì là mức ra (1 = 5 V, 0 = 0 V); với input thì 1 = bật điện trở kéo lên.",
      "PINx: đọc mức điện áp thật trên chân. Ghi 1 vào PINx thì đảo bit PORTx tương ứng (cách LED_TOGGLE() hoạt động).")
    table(["DDRxn", "PORTxn", "Chân trở thành", "Arduino"], [
        ["0", "0", "Input, thả nổi (Hi-Z)", "pinMode(n, INPUT)"],
        ["0", "1", "Input có pull-up", "pinMode(n, INPUT_PULLUP)"],
        ["1", "0", "Output mức 0 (0 V)", "pinMode(n, OUTPUT); digitalWrite(n, LOW)"],
        ["1", "1", "Output mức 1 (5 V)", "pinMode(n, OUTPUT); digitalWrite(n, HIGH)"],
    ], widths=[0.12, 0.12, 0.34, 0.42], mono=(0, 1, 3))
    p("Bốn dòng này chính là bốn lựa chọn \"GPIO Input / Input pull-up / Output = 0 / Output = 1\" "
      "khi click vào một chân.")

    h2("Đọc một dòng thanh ghi do công cụ sinh ra")
    code_small("""
/* Port B: Bit7=In(XTAL2) Bit6=In(XTAL1) Bit5=Out(LED) Bit4=In ... Bit0=In */
DDRB = (0<<DDB7) | (0<<DDB6) | (1<<DDB5) | (0<<DDB4) | (0<<DDB3) | (0<<DDB2) |
       (0<<DDB1) | (0<<DDB0);
""")
    b("Dòng chú thích phía trên cho biết từng chân đang làm gì, kể cả tên label bạn đặt (LED).",
      "Công cụ viết đủ 8 bit, kể cả bit bằng 0, để dòng code đọc như một bảng: nhìn vào là biết bit nào bật. "
      "Muốn đổi thì chỉ cần sửa 0 thành 1.",
      "Viết dài như vậy không làm chương trình chậm hay to hơn. Trình biên dịch tính sẵn cả biểu thức thành "
      "một hằng số. Dịch ngược file .elf thật ra được đúng 2 lệnh: ldi r24, 0x20 rồi out 0x04, r24 "
      "(0x04 là địa chỉ của DDRB).")

    h2("Lựa chọn trên giao diện ứng với thanh ghi nào")
    p("Bảng tra cho ATmega328P (ATtiny85 tương tự, tên có thể khác một chút). Mở datasheet, tìm đúng tên "
      "thanh ghi để đọc chi tiết.")
    table(["Trang / lựa chọn", "Thanh ghi", "Bit"], [
        ["Ports: chế độ chân", "DDRx, PORTx", "DDxn, PORTxn"],
        ["Ngắt ngoài: Kích hoạt khi", "EICRA", "ISC01:ISC00, ISC11:ISC10"],
        ["Ngắt ngoài: Bật INT0/INT1", "EIMSK", "INT0, INT1"],
        ["Pin change (PCINT)", "PCMSK0/1/2, PCICR", "PCINTn, PCIE0/1/2"],
        ["Timer: Clock (bộ chia)", "TCCRnB", "CSn2:CSn0"],
        ["Timer: Chế độ (Normal, CTC, PWM)", "TCCRnA, TCCRnB", "WGMn3:WGMn0"],
        ["Timer: Ngõ ra OCnA / OCnB", "TCCRnA", "COMnA1:0, COMnB1:0"],
        ["Timer: Giá trị", "TCNTn, OCRnA, OCRnB, ICR1", "(cả thanh ghi)"],
        ["Timer: Ngắt", "TIMSKn", "TOIEn, OCIEnA, OCIEnB, ICIE1"],
        ["USART: Receiver / Transmitter", "UCSR0B", "RXEN0, TXEN0"],
        ["USART: Baud, Double speed", "UBRR0H/L, UCSR0A", "U2X0"],
        ["USART: Số bit, Parity, Stop", "UCSR0C", "UCSZ01:00, UPM01:00, USBS0"],
        ["USART: Chế độ đồng bộ, XCK", "UCSR0C", "UMSEL01:00, UCPOL0"],
        ["USART: Ngắt", "UCSR0B", "RXCIE0, TXCIE0, UDRIE0"],
        ["SPI", "SPCR, SPSR", "SPE, MSTR, CPOL, CPHA, DORD, SPR1:0, SPI2X"],
        ["TWI: tần số / địa chỉ slave", "TWBR, TWSR, TWAR", "TWPS1:0, TWGCE"],
        ["ADC: tham chiếu, kênh", "ADMUX", "REFS1:0, MUX3:0, ADLAR"],
        ["ADC: clock, ngắt, auto trigger", "ADCSRA, ADCSRB", "ADPS2:0, ADIE, ADATE, ADTS2:0"],
        ["Watchdog", "WDTCSR", "WDE, WDIE, WDP3:0"],
        ["Sleep / Power", "SMCR, PRR", "SM2:0, SE, PRxxx"],
        ["Nguồn clock (fuse)", "Fuse Low", "CKSEL3:0, SUT1:0, CKDIV8, CKOUT"],
        ["Brown-out, EESAVE, RSTDISBL…", "Fuse Extended / High", "BODLEVEL2:0, EESAVE, RSTDISBL, SPIEN"],
    ], widths=[0.36, 0.28, 0.36], mono=(1, 2))

    h2("Hàm \"bọc\" cũng chỉ là thanh ghi, nhưng không tốn thêm gì")
    p("Các macro mà công cụ sinh ra (LED_HIGH, LED_READ…) là phép thay chữ, không phải hàm thật. Khi biên "
      "dịch, chúng biến mất và chỉ còn lệnh thanh ghi. So sánh đo thật trên máy (avr-gcc, ATmega328P, -Os):")
    table(["", "Arduino", "AVR CodeWizard"], [
        ["Bật LED chân 13", "digitalWrite(13, HIGH);", "LED_HIGH();"],
        ["Trình biên dịch dịch ra", "gọi hàm digitalWrite (66 lệnh): tra 3 bảng trong flash, "
         "kiểm tra timer PWM, tắt/bật ngắt", "1 lệnh: sbi 0x05, 5"],
        ["Thời gian mỗi lần", "khoảng 50 chu kỳ ≈ 3 µs", "2 chu kỳ = 0,125 µs"],
        ["Cả chương trình Blink", "924 byte flash", "214 byte flash"],
    ], widths=[0.24, 0.40, 0.36], mono=())
    p("Những hàm thật như read_adc() hay usart_putc() chỉ vài dòng, và bạn đọc được toàn bộ (xem mục "
      "\"Đằng sau là thanh ghi nào?\" trong từng ví dụ). Không có gì bị giấu như trong thư viện Arduino.")
    tip("Bạn luôn có thể bỏ qua các hàm bọc và viết thẳng thanh ghi trong ô USER CODE, ví dụ "
        "PORTB |= (1<<PORTB5); thay cho LED_HIGH();. Hai cách cho ra cùng một lệnh máy.")

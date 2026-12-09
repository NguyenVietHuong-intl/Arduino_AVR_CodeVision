"""English text of the user guide: Vietnamese source text -> English (see make_guide.py)."""

EN: dict[str, str] = {
    'Giới thiệu':
        'Introduction',
    'AVR CodeWizard là công cụ sinh code khởi tạo cho ATmega328P và ATtiny85, làm việc giống CodeVisionAVR CodeWizard và STM32CubeMX: bạn chọn chân, clock và ngoại vi trên giao diện, công cụ sinh code C ghi thẳng thanh ghi, tính fuse, rồi build và nạp chip.':
        'AVR CodeWizard is a code generator for the ATmega328P and ATtiny85, in the spirit of CodeVisionAVR CodeWizard and STM32CubeMX: you choose pins, clock and peripherals in a window, and the tool writes C code that sets the registers directly, calculates the fuses, and builds and programs the chip.',
    'Công cụ có hai kiểu project và một tuỳ chọn tách file:':
        'The tool has two project types and one option to split the files:',
    'AVR-GCC: main.c + Makefile, dùng với Microchip Studio hoặc avr-gcc.':
        'AVR-GCC: main.c + Makefile, for Microchip Studio or plain avr-gcc.',
    'Arduino: sketch <Tên>.ino, phần khởi tạo nằm trong setup(), code chính viết trong loop().':
        'Arduino: a sketch <Name>.ino, the initialisation is in setup() and your main code goes in loop().',
    'Tách file: mỗi ngoại vi một cặp .c/.h riêng (timer.c, usart.c, i2c.c, adc.c…). Dùng được cho cả hai kiểu trên.':
        'Split files: one .c/.h pair per peripheral (timer.c, usart.c, i2c.c, adc.c…). It works with both project types.',
    'Đọc theo thứ tự: mục 2 (công cụ giúp gì cho bạn), mục 4 (đối chiếu với Arduino), mục 5 (thanh ghi đằng sau) và mục 6 (9 ví dụ từng bước: Blink, nút nhấn, Serial, analogRead, PWM, ngắt ngoài, millis, I2C, ATtiny85). Các mục sau dùng để tra cứu khi cần.':
        'Suggested reading order: section 2 (what the tool does for you), section 4 (comparison with Arduino), section 5 (the registers behind it) and section 6 (9 step-by-step examples: Blink, push button, Serial, analogRead, PWM, external interrupt, millis, I2C, ATtiny85). The later sections are for reference.',
    'Công cụ này giúp gì cho bạn?':
        'What does this tool do for you?',
    'Có ba cách để lập trình một con AVR:':
        'There are three ways to program an AVR:',
    'Arduino: nhanh, dễ, nhưng mọi thứ bị giấu trong thư viện. Bạn gọi digitalWrite() mà không biết chip thật sự làm gì.':
        'Arduino: fast and easy, but everything is hidden inside libraries. You call digitalWrite() without knowing what the chip really does.',
    'Viết tay từ datasheet: hiểu sâu nhất, nhưng phải tự tra hàng trăm trang, tự tính từng con số. Chỉ cần sai một bit là chương trình chạy sai mà rất khó tìm.':
        'Writing by hand from the datasheet: you learn the most, but you must look up hundreds of pages and calculate every number yourself. One wrong bit and the program misbehaves in a way that is very hard to find.',
    'AVR CodeWizard: bạn chọn trên giao diện như Arduino, công cụ viết ra code thanh ghi giống như viết tay từ datasheet, có chú thích từng bit. Vừa nhanh, vừa thấy rõ phần cứng.':
        'AVR CodeWizard: you choose options in a window like in Arduino, and the tool writes register code just like you would by hand from the datasheet, with a comment for every bit. It is fast, and you still see the hardware.',
    'Viết tay từ datasheet':
        'Writing by hand from the datasheet',
    'Thấy thanh ghi':
        'See the registers',
    'Không, bị giấu trong core':
        'No, hidden in the core',
    'Có, nhưng tự tra từng bit':
        'Yes, but you look up every bit yourself',
    'Có: mỗi lựa chọn hiện thành một dòng thanh ghi có chú thích':
        'Yes: every option becomes a commented register line',
    'Tính UBRR, OCR, bộ chia, TWBR':
        'Calculate UBRR, OCR, prescalers, TWBR',
    'Tự động nhưng không thấy':
        'Automatic but invisible',
    'Tự tính tay, dễ sai':
        'Calculated by hand, easy to get wrong',
    'Tự động, in cả kết quả và sai số':
        'Automatic, with the result and the error shown',
    'IDE đặt sẵn theo board':
        'Set by the IDE for the board',
    'Tự tính từng bit, dễ khoá chip':
        'Calculated bit by bit, easy to lock the chip',
    'Tính từ lựa chọn, cảnh báo fuse nguy hiểm':
        'Calculated from your choices, with warnings about dangerous fuses',
    'Hai chức năng dùng chung một chân':
        'Two functions on the same pin',
    'Không báo':
        'Not reported',
    'Tô đỏ chân + cảnh báo':
        'Pin turns red + a warning',
    'Kích thước và tốc độ':
        'Size and speed',
    'Lớn hơn, chậm hơn':
        'Larger, slower',
    'Nhỏ, nhanh nhất':
        'Small, fastest',
    'Nhỏ, nhanh như viết tay':
        'Small, as fast as hand-written',
    'Đổi cấu hình sau này':
        'Changing the configuration later',
    'Sửa code':
        'Edit the code',
    'Sửa nhiều chỗ, dễ sót':
        'Edit many places, easy to miss one',
    'Đổi trên giao diện, code của bạn được giữ':
        'Change it in the window, your own code is kept',
    'Những ưu điểm cụ thể':
        'Specific advantages',
    'Học thanh ghi bằng cách nhìn: đổi một ô trên giao diện, khung Code bên phải đổi ngay. Ví dụ đổi Clock của Timer1 từ clk/64 sang clk/256, bạn thấy ba bit CS12:CS11:CS10 đổi từ 011 thành 100, và chú thích đổi từ "tick 4 us" thành "tick 16 us". Không cần đọc hết datasheet mới bắt đầu được.':
        'Learn registers by looking: change one box in the window and the Code panel on the right changes at once. For example, change the Timer1 clock from clk/64 to clk/256: you see the three bits CS12:CS11:CS10 change from 011 to 100, and the comment change from "tick 4 us" to "tick 16 us". You do not need to read the whole datasheet before you start.',
    'Không phải tính tay: tốc độ baud (UBRR) kèm sai số, giá trị timer theo chu kỳ mong muốn, tần số PWM, tần số I2C (TWBR), bộ chia ADC nằm trong 50–200 kHz, và cả ba byte fuse. Đây là những chỗ sinh viên hay tính sai nhất.':
        'No hand calculation: the baud rate (UBRR) with its error, timer values for a wanted period, PWM frequency, I2C frequency (TWBR), the ADC prescaler that keeps the clock within 50–200 kHz, and all three fuse bytes. These are the places where students make the most mistakes.',
    'Báo lỗi trước khi nạp: chân bị hai chức năng dùng chung thì tô đỏ. Tab Cảnh báo liệt kê các trường hợp như sai số baud quá lớn, fuse làm mất khả năng nạp, hay dùng chung với core Arduino.':
        'Errors are reported before you program: a pin used by two functions turns red. The Warnings tab lists cases such as a baud error that is too large, fuses that lock you out of programming, or a clash with the Arduino core.',
    'Code nhỏ và nhanh như viết tay. Đo thật bằng avr-gcc trên máy: chương trình Blink ở ví dụ 1 chiếm 214 byte flash, còn Blink của Arduino IDE (board Uno) chiếm 924 byte. LED_HIGH() dịch ra 1 lệnh máy (2 chu kỳ); digitalWrite() là một hàm 66 lệnh, mỗi lần gọi mất khoảng 50 chu kỳ.':
        'Small and fast code, like hand-written code. Measured with avr-gcc on this machine: the Blink program of example 1 takes 214 bytes of flash, while the Arduino IDE Blink (Uno board) takes 924 bytes. LED_HIGH() compiles to 1 machine instruction (2 cycles); digitalWrite() is a function of 66 instructions and takes about 50 cycles per call.',
    'Code dễ đọc như tài liệu: mỗi hàm init có chú thích nói rõ cấu hình ("8N1, Baud 9600, error +0.16%", "Fast PWM: 976.562 Hz"…). Mỗi thanh ghi được viết đủ 8 bit với đúng tên trong datasheet.':
        'Code that reads like documentation: every init function has a comment that states the configuration ("8N1, Baud 9600, error +0.16%", "Fast PWM: 976.562 Hz"…). Every register is written with all 8 bits, using the exact names from the datasheet.',
    'Không mất code khi sửa cấu hình: code bạn viết trong các ô USER CODE được giữ lại mỗi lần sinh lại.':
        'Your code is not lost when you change the configuration: the code you write inside the USER CODE blocks is kept every time the files are regenerated.',
    'Một cấu hình, hai đầu ra: xuất sketch .ino để dùng tiếp thư viện Arduino, hoặc main.c thuần C để học và làm sản phẩm. Có thể chuyển dần từ Arduino sang lập trình thanh ghi mà không phải viết lại.':
        'One configuration, two outputs: export an .ino sketch to keep using Arduino libraries, or plain C main.c for learning and for products. You can move step by step from Arduino to register programming without rewriting anything.',
    'Tất cả trong một chỗ: chọn chân, sinh code, build, nạp flash, ghi fuse; không phải gõ lệnh avrdude.':
        'Everything in one place: choose pins, generate code, build, program the flash, write the fuses; no need to type avrdude commands.',
    'Học thanh ghi với công cụ này như thế nào?':
        'How to learn registers with this tool',
    'Lộ trình gợi ý cho học sinh, sinh viên:':
        'A suggested path for students:',
    'Làm các ví dụ ở mục 6 với kiểu Arduino (.ino) để thấy chương trình chạy giống như Arduino quen thuộc.':
        'Do the examples in section 6 with the Arduino (.ino) project type to see the program work like the Arduino you know.',
    'Chuyển Kiểu project sang AVR-GCC, mở main.c, đọc các hàm *_init() và chú thích phía trên chúng.':
        'Switch Project type to AVR-GCC, open main.c, and read the *_init() functions and the comments above them.',
    'Đổi từng lựa chọn một trên giao diện và nhìn dòng nào trong khung Code thay đổi.':
        'Change one option at a time in the window and watch which line in the Code panel changes.',
    'Gặp tên bit lạ (CS12, UCSZ01, REFS0…), mở datasheet và tìm (Ctrl+F) đúng tên đó để đọc bảng giải thích.':
        'When you meet an unknown bit name (CS12, UCSZ01, REFS0…), open the datasheet and search (Ctrl+F) for exactly that name to read its table.',
    'Tự kiểm tra: tính tay một con số rồi so với công cụ (xem bài tập bên dưới).':
        'Check yourself: calculate one number by hand and compare it with the tool (see the exercise below).',
    'Bài tập: tốc độ baud 115200 ở 16 MHz':
        'Exercise: baud rate 115200 at 16 MHz',
    'Tính UBRR = 16 000 000 / (16 × 115200) − 1 ≈ 7,68. Công cụ làm tròn 16 000 000 / (16 × 115200) = 8,68 thành 9, nên UBRR = 8 và baud thật = 16 000 000 / (16 × 9) = 111 111, sai số −3,5 %. Sai số này quá lớn, dễ nhận sai ký tự, và công cụ sẽ báo trong tab Cảnh báo.':
        'Calculate UBRR = 16 000 000 / (16 × 115200) − 1 ≈ 7.68. The tool rounds 16 000 000 / (16 × 115200) = 8.68 to 9, so UBRR = 8 and the real baud rate = 16 000 000 / (16 × 9) = 111 111, an error of −3.5 %. This error is too large and characters are easily received wrongly, and the tool reports it in the Warnings tab.',
    'Tick "Double speed (U2X)" thì công thức dùng 8 thay cho 16: UBRR = 16, baud thật = 117 647, sai số +2,1 %, chấp nhận được. Đây chính là lý do Serial của Arduino luôn thử bật U2X trước (xem HardwareSerial.cpp trong core Arduino). Bạn tự thấy điều đó chỉ bằng một cú tick.':
        'Tick "Double speed (U2X)" and the formula uses 8 instead of 16: UBRR = 16, real baud rate = 117 647, error +2.1 %, which is acceptable. This is exactly why the Arduino Serial always tries to turn on U2X first (see HardwareSerial.cpp in the Arduino core). You can see it with a single tick.',
    'Cài đặt và chạy':
        'Installation and running',
    'Chạy công cụ':
        'Running the tool',
    'Bản exe: AVR_CodeWizard\\dist\\AVRCodeWizard\\AVRCodeWizard.exe (không cần cài Python).':
        'The exe: AVR_CodeWizard\\dist\\AVRCodeWizard\\AVRCodeWizard.exe (Python is not needed).',
    'Từ mã nguồn: nhấp đúp run_app.bat (cần Python và PySide6).':
        'From source: double-click run_app.bat (needs Python and PySide6).',
    'Trình biên dịch và nạp: chỉ cần cài Arduino IDE':
        'Compiler and programmer: installing the Arduino IDE is enough',
    'Công cụ cần avr-gcc (biên dịch) và avrdude (nạp chip). Cách đơn giản nhất là cài Arduino IDE. Công cụ tự tìm các chương trình này, không cần chỉnh PATH.':
        'The tool needs avr-gcc (compiler) and avrdude (programmer). The simplest way is to install the Arduino IDE. The tool finds these programs itself, you do not need to edit PATH.',
    'Bạn cài':
        'You install',
    'Cần làm thêm':
        'What else you need',
    'Không cần gì: avr-gcc và avrdude có sẵn trong thư mục cài đặt.':
        'Nothing: avr-gcc and avrdude are already in the installation folder.',
    'Mở IDE một lần, vào Boards Manager cài "Arduino AVR Boards" (thường IDE tự hỏi lúc mở lần đầu). IDE 2.x có sẵn arduino-cli bên trong nên kiểu .ino cũng build/nạp được.':
        'Open the IDE once and install "Arduino AVR Boards" from the Boards Manager (the IDE usually offers it the first time you start it). IDE 2.x contains arduino-cli, so the .ino project type can build and upload too.',
    'Chạy: arduino-cli core install arduino:avr':
        'Run: arduino-cli core install arduino:avr',
    'Chỉ có avr-gcc, KHÔNG có avrdude: build được nhưng không nạp được. Cài thêm Arduino IDE.':
        'It only has avr-gcc and NO avrdude: you can build but not program. Install the Arduino IDE as well.',
    'Chỉ khi viết sketch .ino cho ATtiny85 mới cần thêm board ATtiny. Trong Arduino IDE: File → Preferences → Additional boards manager URLs, dán địa chỉ bên dưới, rồi vào Boards Manager cài "attiny". Với Arduino CLI:':
        'You only need the ATtiny board package when you write an .ino sketch for the ATtiny85. In the Arduino IDE: File → Preferences → Additional boards manager URLs, paste the address below, then install "attiny" from the Boards Manager. With Arduino CLI:',
    'Kiểu AVR-GCC (main.c) cho ATtiny85 không cần board này.':
        'The AVR-GCC project type (main.c) does not need this package for the ATtiny85.',
    'Bắt đầu nhanh cho người quen Arduino':
        'Quick start for Arduino users',
    'Nếu bạn đã viết code Arduino thì bạn đã biết gần hết. Khác biệt chính chỉ có ba điều:':
        'If you have written Arduino code, you already know most of it. There are only three main differences:',
    'pinMode(), Serial.begin(), cấu hình timer… không gõ bằng tay nữa mà chọn trên giao diện. Công cụ sinh sẵn các hàm khởi tạo (gpio_init(), usart_init()…) và gọi chúng giúp bạn.':
        'pinMode(), Serial.begin(), timer setup… are no longer typed by hand but chosen in the window. The tool generates the init functions (gpio_init(), usart_init()…) and calls them for you.',
    'Chân được gọi theo tên của chip (PB5, PD2, PC0…) chứ không theo số D13, D2, A0. Bảng ở mục dưới cho biết chân nào là chân nào. Đặt label cho chân thì dùng tên đó luôn.':
        'Pins are named after the chip (PB5, PD2, PC0…) and not by the numbers D13, D2, A0. The table in the next section shows which is which. When you give a pin a label, use that name.',
    'Code của bạn viết vào các ô có sẵn, nằm giữa hai dòng /* USER CODE BEGIN … */ và /* USER CODE END … */. Ô WHILE tương đương loop(), ô 2 tương đương phần cuối của setup().':
        'Your code goes into ready-made boxes between the lines /* USER CODE BEGIN … */ and /* USER CODE END … */. The WHILE box is the equivalent of loop(), and box 2 is the equivalent of the end of setup().',
    'Chân Arduino tương ứng với chân nào của chip':
        'Which chip pin matches which Arduino pin',
    'Arduino Uno, Nano và Pro Mini đều dùng ATmega328P với cách đánh số như sau (số chân là số trên vỏ DIP-28):':
        'Arduino Uno, Nano and Pro Mini all use the ATmega328P with the numbering below (pin numbers are those of the DIP-28 package):',
    'Chân chip':
        'Chip pin',
    'Chức năng thường dùng':
        'Common functions',
    'PD0 / PD1 (chân 2, 3)':
        'PD0 / PD1 (pins 2, 3)',
    'RX / TX của Serial (USART)':
        'Serial RX / TX (USART)',
    'PD2 / PD3 (chân 4, 5)':
        'PD2 / PD3 (pins 4, 5)',
    'Ngắt ngoài INT0 / INT1; D3 có PWM (OC2B)':
        'External interrupts INT0 / INT1; D3 has PWM (OC2B)',
    'PD4 (chân 6)':
        'PD4 (pin 6)',
    'XCK (USART đồng bộ)':
        'XCK (synchronous USART)',
    'PD5 / PD6 (chân 11, 12)':
        'PD5 / PD6 (pins 11, 12)',
    'PD7 (chân 13)':
        'PD7 (pin 13)',
    'PB0 (chân 14)':
        'PB0 (pin 14)',
    'PB1 / PB2 (chân 15, 16)':
        'PB1 / PB2 (pins 15, 16)',
    'PWM Timer1 (OC1A / OC1B); D10 = SS của SPI':
        'Timer1 PWM (OC1A / OC1B); D10 = SPI SS',
    'PB3 / PB4 / PB5 (chân 17, 18, 19)':
        'PB3 / PB4 / PB5 (pins 17, 18, 19)',
    'SPI MOSI / MISO / SCK; D11 có PWM (OC2A); D13 có LED trên board':
        'SPI MOSI / MISO / SCK; D11 has PWM (OC2A); D13 has the on-board LED',
    'PC0 … PC3 (chân 23 … 26)':
        'PC0 … PC3 (pins 23 … 26)',
    'ADC kênh 0 … 3':
        'ADC channels 0 … 3',
    'PC4 / PC5 (chân 27, 28)':
        'PC4 / PC5 (pins 27, 28)',
    'ADC 4 / 5; SDA / SCL của I2C':
        'ADC 4 / 5; I2C SDA / SCL',
    'PC6 (chân 1)':
        'PC6 (pin 1)',
    'Chân reset':
        'Reset pin',
    'ATtiny85 (core attiny của Arduino IDE):':
        'ATtiny85 (attiny core of the Arduino IDE):',
    'PB0 (chân 5)':
        'PB0 (pin 5)',
    'PB1 (chân 6)':
        'PB1 (pin 6)',
    'PB2 (chân 7)':
        'PB2 (pin 7)',
    'ADC1, SCL / USCK, ngắt INT0':
        'ADC1, SCL / USCK, INT0 interrupt',
    'PB3 (chân 2)':
        'PB3 (pin 2)',
    'PB4 (chân 3)':
        'PB4 (pin 3)',
    'PB5 (chân 1)':
        'PB5 (pin 1)',
    'RESET (chỉ dùng làm I/O khi bật RSTDISBL – mất ISP!)':
        'RESET (can only be used as I/O if RSTDISBL is set – you lose ISP!)',
    'Lệnh Arduino và cách làm tương ứng':
        'Arduino commands and what to do instead',
    'Cột giữa là việc bạn làm trên giao diện (chỉ làm một lần), cột phải là lệnh bạn gõ trong code.':
        'The middle column is what you do in the window (only once); the right column is the command you type in your code.',
    'Trên giao diện':
        'In the window',
    'Click chân PB5 → GPIO Output = 0, Đặt label… LED':
        'Click pin PB5 → GPIO Output = 0, Set label… LED',
    '(không cần gõ)':
        '(nothing to type)',
    'Click PD2 → GPIO Input pull-up, label NUT':
        'Click PD2 → GPIO Input pull-up, label BUTTON',
    'NUT_READ()  (trả về 0 hoặc 1)':
        'BUTTON_READ()  (returns 0 or 1)',
    '_delay_ms(500);  (kiểu .ino: delay(500) vẫn dùng được)':
        '_delay_ms(500);  (in the .ino type delay(500) still works)',
    'printf("abc");  hoặc  usart_puts("abc");':
        'printf("abc");  or  usart_puts("abc");',
    'Tick "Ngắt RX + bộ đệm vòng"':
        'Tick "RX interrupt + ring buffer"',
    'Click PD2 → INT0, Kích hoạt khi = Cạnh xuống':
        'Click PD2 → INT0, Trigger on = Falling edge',
    'viết thân hàm vào ô USER CODE INT0_vect':
        'write the function body in the USER CODE box INT0_vect',
    'Timer1 → Tính theo chu kỳ ngắt… = 1 ms':
        'Timer1 → Calculate from interrupt period… = 1 ms',
    'tự đếm trong ô TIMER1_COMPA_vect (ví dụ 7)':
        'count it yourself in the TIMER1_COMPA_vect box (example 7)',
    'Trang SPI: Bật SPI, Master, mode, tốc độ':
        'SPI page: Enable SPI, Master, mode, speed',
    'Label do bạn đặt sẽ được viết HOA trong code: đặt label "led" thì dùng LED_HIGH(). Label phải là tên C hợp lệ (chữ, số, gạch dưới, không dấu, không bắt đầu bằng số).':
        'The label you set is written in CAPITALS in the code: label "led" gives LED_HIGH(). A label must be a valid C name (letters, digits, underscore, no accents, not starting with a digit).',
    'setup() và loop() nằm ở đâu':
        'Where are setup() and loop()',
    'Kiểu AVR-GCC sinh ra hàm main(). Nó làm đúng việc mà Arduino làm ngầm: gọi setup() một lần, rồi gọi loop() mãi mãi. Bạn chỉ viết vào các ô USER CODE:':
        'The AVR-GCC project type generates a main() function. It does exactly what Arduino does behind the scenes: call setup() once, then call loop() forever. You only write inside the USER CODE boxes:',
    '/* USER CODE BEGIN Variables */\nvolatile int dem = 0;           ← biến toàn cục (như đầu sketch Arduino)\n/* USER CODE END Variables */\n\nISR(TIMER1_COMPA_vect)          ← hàm ngắt (như hàm trong attachInterrupt)\n{\n    /* USER CODE BEGIN TIMER1_COMPA_vect */\n    dem++;\n    /* USER CODE END TIMER1_COMPA_vect */\n}\n\n/* USER CODE BEGIN 0 */\nvoid ham_cua_ban(void) { ... }  ← các hàm bạn tự viết\n/* USER CODE END 0 */\n\nint main(void)\n{\n    gpio_init();                ← = pinMode(...)     : tự sinh\n    usart_init();               ← = Serial.begin(...) : tự sinh\n    sei();                      ← bật ngắt toàn cục\n\n    /* USER CODE BEGIN 2 */\n    printf("Bat dau\\r\\n");     ← phần còn lại của setup()\n    /* USER CODE END 2 */\n\n    while (1)\n    {\n        /* USER CODE BEGIN WHILE */\n        LED_TOGGLE();           ← nội dung loop()\n        _delay_ms(500);\n        /* USER CODE END WHILE */\n    }\n}':
        '/* USER CODE BEGIN Variables */\nvolatile int count = 0;         <- global variable (like the top of an Arduino sketch)\n/* USER CODE END Variables */\n\nISR(TIMER1_COMPA_vect)          <- interrupt handler (like the function in attachInterrupt)\n{\n    /* USER CODE BEGIN TIMER1_COMPA_vect */\n    count++;\n    /* USER CODE END TIMER1_COMPA_vect */\n}\n\n/* USER CODE BEGIN 0 */\nvoid my_function(void) { ... }  <- functions you write yourself\n/* USER CODE END 0 */\n\nint main(void)\n{\n    gpio_init();                <- = pinMode(...)      : generated\n    usart_init();               <- = Serial.begin(...) : generated\n    sei();                      <- global interrupt enable\n\n    /* USER CODE BEGIN 2 */\n    printf("Started\\r\\n");      <- the rest of setup()\n    /* USER CODE END 2 */\n\n    while (1)\n    {\n        /* USER CODE BEGIN WHILE */\n        LED_TOGGLE();           <- the body of loop()\n        _delay_ms(500);\n        /* USER CODE END WHILE */\n    }\n}',
    'Ô USER CODE':
        'USER CODE box',
    'Tương đương trong Arduino':
        'Equivalent in Arduino',
    'Các dòng #include ở đầu sketch':
        'The #include lines at the top of the sketch',
    'Biến toàn cục ở đầu sketch':
        'Global variables at the top of the sketch',
    'Các hàm bạn tự viết':
        'The functions you write yourself',
    'Đầu setup(), trước khi các ngoại vi được khởi tạo (hiếm khi dùng)':
        'The start of setup(), before the peripherals are initialised (rarely used)\n',
    'Phần còn lại của setup()':
        'The rest of setup()',
    '<tên vector>_vect':
        '<vector name>_vect',
    'Hàm xử lý ngắt (attachInterrupt, ISR)':
        'Interrupt handler (attachInterrupt, ISR)',
    'Cuối file: hàm phụ, code cũ được giữ lại':
        'End of the file: helper functions, old code that was kept',
    'Kiểu Arduino (.ino) thì giữ nguyên setup() và loop(): các hàm khởi tạo được gọi ở đầu setup(), ô 2 nằm ngay sau đó, ô WHILE nằm trong loop().':
        'With the Arduino (.ino) project type setup() and loop() stay as they are: the init functions are called at the start of setup(), box 2 comes right after them, and the WHILE box is inside loop().',
    'Chỉ viết trong các ô USER CODE. Phần nằm ngoài sẽ bị ghi đè khi bạn bấm Lưu lần sau (ví dụ sau khi đổi cấu hình). Muốn đổi pinMode, tốc độ Serial… thì đổi trên giao diện rồi Lưu.':
        'Write only inside the USER CODE boxes. Everything outside them is overwritten the next time you press Save (for example after changing the configuration). To change pinMode, the Serial speed… change it in the window and then Save.',
    'Nên chọn AVR-GCC hay Arduino (.ino)?':
        'Should you choose AVR-GCC or Arduino (.ino)?',
    'Mở bằng':
        'Open with',
    'Microchip Studio, VS Code + make, hoặc bấm Build ngay trong công cụ':
        'Microchip Studio, VS Code + make, or press Build in the tool',
    'Arduino IDE, hoặc bấm Build ngay trong công cụ':
        'Arduino IDE, or press Build in the tool',
    'Dùng thư viện Arduino (Servo, LiquidCrystal…)':
        'Arduino libraries (Servo, LiquidCrystal…)',
    'Không':
        'No',
    'Có':
        'Yes',
    'Không có, dùng _delay_ms, Timer, printf':
        'Not available, use _delay_ms, timers, printf',
    'Có sẵn':
        'Built in',
    'Dùng tự do':
        'Free to use',
    'Đã bị millis() dùng, không nên đổi':
        'Already used by millis(), better not to change it',
    'Kích thước code':
        'Code size',
    'Nhỏ nhất':
        'Smallest',
    'Lớn hơn (thêm core Arduino)':
        'Larger (the Arduino core is added)',
    'Nạp':
        'Programming',
    'USBasp, Arduino as ISP… (không cần bootloader)':
        'USBasp, Arduino as ISP… (no bootloader needed)',
    'Qua cổng COM (bootloader) hoặc mạch nạp':
        'Through the COM port (bootloader) or a programmer',
    'Gợi ý: mới chuyển từ Arduino và còn cần thư viện Arduino thì chọn .ino; muốn code gọn, chạy nhanh, hiểu rõ thanh ghi thì chọn AVR-GCC. Đổi qua lại bất cứ lúc nào: code trong các ô USER CODE được chuyển theo.':
        'Advice: if you are new from Arduino and still need Arduino libraries, choose .ino; if you want compact, fast code and a clear view of the registers, choose AVR-GCC. You can switch at any time: the code inside the USER CODE boxes moves along with you.',
    'Thanh ghi đằng sau: đọc hiểu code sinh ra':
        'The registers behind it: reading the generated code',
    'Các hàm như LED_HIGH(), read_adc(), i2c_start() chỉ là lớp vỏ cho dễ dùng. Bên trong, mọi thứ đều là đọc và ghi thanh ghi. Hiểu thanh ghi thì bạn hiểu chip thật sự làm gì, và đọc được mọi code AVR khác.':
        'Functions like LED_HIGH(), read_adc() and i2c_start() are only a convenient shell. Inside, everything is reading and writing registers. When you understand the registers you understand what the chip really does, and you can read any other AVR code.',
    'Thanh ghi là gì?':
        'What is a register?',
    'Thanh ghi là một ô nhớ 8 bit đặc biệt, nối thẳng vào phần cứng. Hãy hình dung nó như một dãy 8 công tắc, đánh số từ bit 7 (trái) đến bit 0 (phải). Gạt công tắc lên (1) hay xuống (0) sẽ bật/tắt một chức năng thật: chân thành output, timer chạy, ngắt được phép…':
        'A register is a special 8-bit memory cell wired directly to the hardware. Picture it as a row of 8 switches, numbered from bit 7 (left) to bit 0 (right). Flipping a switch up (1) or down (0) turns a real function on or off: a pin becomes an output, a timer runs, an interrupt is allowed…',
    'bit:     7   6   5   4   3   2   1   0\nDDRB = [ 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 ]  = 0b00100000 = 0x20 = 32\n                 ^\n                 bit 5 = 1  ->  chân PB5 là output':
        'bit:     7   6   5   4   3   2   1   0\nDDRB = [ 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 ]  = 0b00100000 = 0x20 = 32\n                 ^\n                 bit 5 = 1  ->  pin PB5 is an output',
    'Mỗi bit có tên riêng trong datasheet (DDB5, CS12, TXEN0…). Tên đó được khai báo sẵn trong <avr/io.h> bằng chính số thứ tự của bit, ví dụ DDB5 = 5, nên có thể viết (1<<DDB5).':
        'Every bit has its own name in the datasheet (DDB5, CS12, TXEN0…). The name is already defined in <avr/io.h> as the bit number, for example DDB5 = 5, so you can write (1<<DDB5).',
    'Bốn phép toán bit cần nhớ':
        'Four bit operations to remember',
    'Muốn':
        'You want',
    'Viết':
        'Write',
    'Ví dụ (bit 5 của PORTB)':
        'Example (bit 5 of PORTB)',
    'Tạo mặt nạ bit n':
        'Make a mask for bit n',
    'Bật bit n, giữ các bit khác':
        'Set bit n, keep the others',
    'Tắt bit n, giữ các bit khác':
        'Clear bit n, keep the others',
    'Đảo bit n':
        'Toggle bit n',
    'Đọc bit n (0 hoặc 1)':
        'Read bit n (0 or 1)',
    'Ví dụ: PORTB đang là 0b00000001. Sau PORTB |= (1<<5) thì PORTB = 0b00100001: bit 5 được bật, bit 0 vẫn giữ nguyên. Nếu viết PORTB = (1<<5) thì bit 0 bị xoá mất. Đây là lỗi sinh viên hay gặp.':
        'Example: PORTB is 0b00000001. After PORTB |= (1<<5) it becomes 0b00100001: bit 5 is set and bit 0 is kept. If you write PORTB = (1<<5) instead, bit 0 is erased. This is a common student mistake.',
    'Mỗi port (B, C, D) có ba thanh ghi, mỗi bit ứng với một chân:':
        'Each port (B, C, D) has three registers, and every bit belongs to one pin:',
    'PORTx: với output thì là mức ra (1 = 5 V, 0 = 0 V); với input thì 1 = bật điện trở kéo lên.':
        'PORTx: for an output it is the output level (1 = 5 V, 0 = 0 V); for an input, 1 = turn on the pull-up resistor.',
    'PINx: đọc mức điện áp thật trên chân. Ghi 1 vào PINx thì đảo bit PORTx tương ứng (cách LED_TOGGLE() hoạt động).':
        'PINx: reads the real voltage level on the pin. Writing 1 to PINx toggles the matching PORTx bit (this is how LED_TOGGLE() works).',
    'Chân trở thành':
        'The pin becomes',
    'Input, thả nổi (Hi-Z)':
        'Input, floating (Hi-Z)',
    'Input có pull-up':
        'Input with pull-up',
    'Output mức 0 (0 V)':
        'Output level 0 (0 V)',
    'Output mức 1 (5 V)':
        'Output level 1 (5 V)',
    'Bốn dòng này chính là bốn lựa chọn "GPIO Input / Input pull-up / Output = 0 / Output = 1" khi click vào một chân.':
        'These four lines are exactly the four choices "GPIO Input / Input pull-up / Output = 0 / Output = 1" when you click on a pin.',
    'Đọc một dòng thanh ghi do công cụ sinh ra':
        'Reading one register line generated by the tool',
    'Dòng chú thích phía trên cho biết từng chân đang làm gì, kể cả tên label bạn đặt (LED).':
        'The comment above tells you what each pin does, including the label you set (LED).',
    'Công cụ viết đủ 8 bit, kể cả bit bằng 0, để dòng code đọc như một bảng: nhìn vào là biết bit nào bật. Muốn đổi thì chỉ cần sửa 0 thành 1.':
        'The tool writes all 8 bits, even the zeros, so the line reads like a table: you see at once which bit is set. To change something, just turn a 0 into a 1.',
    'Viết dài như vậy không làm chương trình chậm hay to hơn. Trình biên dịch tính sẵn cả biểu thức thành một hằng số. Dịch ngược file .elf thật ra được đúng 2 lệnh: ldi r24, 0x20 rồi out 0x04, r24 (0x04 là địa chỉ của DDRB).':
        'Writing it this long does not make the program slower or bigger. The compiler computes the whole expression into one constant. Disassembling the .elf shows exactly 2 instructions: ldi r24, 0x20 then out 0x04, r24 (0x04 is the address of DDRB).',
    'Lựa chọn trên giao diện ứng với thanh ghi nào':
        'Which register belongs to which option in the window',
    'Bảng tra cho ATmega328P (ATtiny85 tương tự, tên có thể khác một chút). Mở datasheet, tìm đúng tên thanh ghi để đọc chi tiết.':
        'A lookup table for the ATmega328P (the ATtiny85 is similar, some names differ slightly). Open the datasheet and search for the exact register name to read the details.',
    'Trang / lựa chọn':
        'Page / option',
    'Ports: chế độ chân':
        'Ports: pin mode',
    'Ngắt ngoài: Kích hoạt khi':
        'External interrupt: Trigger on',
    'Ngắt ngoài: Bật INT0/INT1':
        'External interrupt: Enable INT0/INT1',
    'Timer: Clock (bộ chia)':
        'Timer: Clock (prescaler)',
    'Timer: Chế độ (Normal, CTC, PWM)':
        'Timer: Mode (Normal, CTC, PWM)',
    'Timer: Ngõ ra OCnA / OCnB':
        'Timer: Output OCnA / OCnB',
    'Timer: Giá trị':
        'Timer: Values',
    '(cả thanh ghi)':
        '(whole register)',
    'Timer: Ngắt':
        'Timer: Interrupts',
    'USART: Số bit, Parity, Stop':
        'USART: Data bits, Parity, Stop',
    'USART: Chế độ đồng bộ, XCK':
        'USART: Synchronous mode, XCK',
    'USART: Ngắt':
        'USART: Interrupts',
    'TWI: tần số / địa chỉ slave':
        'TWI: frequency / slave address',
    'ADC: tham chiếu, kênh':
        'ADC: reference, channel',
    'ADC: clock, ngắt, auto trigger':
        'ADC: clock, interrupt, auto trigger',
    'Nguồn clock (fuse)':
        'Clock source (fuse)',
    'Hàm "bọc" cũng chỉ là thanh ghi, nhưng không tốn thêm gì':
        'The "wrapper" functions are registers too, but cost nothing extra',
    'Các macro mà công cụ sinh ra (LED_HIGH, LED_READ…) là phép thay chữ, không phải hàm thật. Khi biên dịch, chúng biến mất và chỉ còn lệnh thanh ghi. So sánh đo thật trên máy (avr-gcc, ATmega328P, -Os):':
        'The macros generated by the tool (LED_HIGH, LED_READ…) are text substitution, not real functions. When compiling they disappear and only register instructions remain. A comparison measured on this machine (avr-gcc, ATmega328P, -Os):',
    'Bật LED chân 13':
        'Turn on the LED on pin 13',
    'Trình biên dịch dịch ra':
        'The compiler produces',
    'gọi hàm digitalWrite (66 lệnh): tra 3 bảng trong flash, kiểm tra timer PWM, tắt/bật ngắt':
        'a call to digitalWrite (66 instructions): looks up 3 tables in flash, checks the PWM timers, disables/enables interrupts',
    '1 lệnh: sbi 0x05, 5':
        '1 instruction: sbi 0x05, 5',
    'Thời gian mỗi lần':
        'Time per call',
    'khoảng 50 chu kỳ ≈ 3 µs':
        'about 50 cycles ≈ 3 µs',
    '2 chu kỳ = 0,125 µs':
        '2 cycles = 0.125 µs',
    'Cả chương trình Blink':
        'The whole Blink program',
    'Những hàm thật như read_adc() hay usart_putc() chỉ vài dòng, và bạn đọc được toàn bộ (xem mục "Đằng sau là thanh ghi nào?" trong từng ví dụ). Không có gì bị giấu như trong thư viện Arduino.':
        'The real functions such as read_adc() or usart_putc() are only a few lines and you can read all of them (see "What is behind it?" in each example). Nothing is hidden like in the Arduino libraries.',
    'Bạn luôn có thể bỏ qua các hàm bọc và viết thẳng thanh ghi trong ô USER CODE, ví dụ PORTB |= (1<<PORTB5); thay cho LED_HIGH();. Hai cách cho ra cùng một lệnh máy.':
        'You can always skip the wrapper macros and write the registers directly in a USER CODE box, for example PORTB |= (1<<PORTB5); instead of LED_HIGH();. Both give the same machine instruction.',
    'Ví dụ từng bước (so sánh với code Arduino)':
        'Step-by-step examples (compared with Arduino code)',
    'Mỗi ví dụ gồm: code Arduino quen thuộc → các bước bấm trên giao diện → đoạn code bạn gõ vào ô USER CODE → giải thích → thanh ghi đằng sau (phần cứng thực sự được cấu hình thế nào). Tất cả ví dụ dùng ATmega328P chạy thạch anh 16 MHz (như Arduino Uno), trừ ví dụ cuối dùng ATtiny85.':
        'Each example has: the familiar Arduino code → the clicks in the window → the code you type into the USER CODE boxes → an explanation → the registers behind it (how the hardware is really configured). All examples use the ATmega328P on a 16 MHz crystal (like the Arduino Uno), except the last one which uses the ATtiny85.',
    'Các bước chung cho mọi ví dụ:':
        'Common steps for every example:',
    'Bấm Mới, chọn Chip (ATmega328P hoặc ATtiny85).':
        'Press New and choose the chip (ATmega328P or ATtiny85).',
    'Ở trang Chip & Clock / Fuse: gõ Tên dự án, chọn Kiểu project (AVR-GCC hoặc Arduino .ino).':
        'On the Chip & Clock / Fuse page: type the Project name and choose the Project type (AVR-GCC or Arduino .ino).',
    'Làm các bước riêng của ví dụ (bên dưới).':
        'Do the steps of the example itself (below).',
    'Bấm Lưu, chọn thư mục. Mở file main.c (hoặc .ino) bằng trình soạn thảo, hoặc chép đoạn code vào đúng ô USER CODE rồi lưu file.':
        'Press Save and choose a folder. Open main.c (or the .ino) in an editor, or paste the code into the right USER CODE box and save the file.',
    'Bấm Build (F7) để biên dịch, Nạp flash (F8) để nạp. Lần đầu với chip mới: bấm Ghi fuse.':
        'Press Build (F7) to compile and Flash (F8) to program. The first time with a new chip: press Write fuses.',
    'Mẹo: sau khi Lưu, bạn có thể sửa file code trong bất kỳ trình soạn thảo nào (Notepad++, VS Code, Arduino IDE). Lần Lưu sau, công cụ đọc lại file và giữ nguyên những gì bạn viết trong các ô USER CODE.':
        'Tip: after Save you can edit the code files in any editor (Notepad++, VS Code, Arduino IDE). The next time you Save, the tool reads the files again and keeps everything you wrote in the USER CODE boxes.',
    'Ví dụ 1: Nhấp nháy LED (Blink)':
        'Example 1: Blinking an LED (Blink)',
    'Code Arduino quen thuộc':
        'The familiar Arduino code',
    'Bấm trên AVR CodeWizard':
        'Clicks in AVR CodeWizard',
    'Chân D13 của Uno là PB5 (chân 19). Click chân PB5 trên hình chip, chọn "GPIO Output = 0".':
        'Pin D13 of the Uno is PB5 (pin 19). Click pin PB5 on the chip picture and choose "GPIO Output = 0".',
    'Click lại PB5, chọn "Đặt label…", gõ LED.':
        'Click PB5 again, choose "Set label…" and type LED.',
    'Không cần viết gì cho setup(): lệnh pinMode đã nằm sẵn trong hàm gpio_init() được sinh ra.':
        'You do not need to write anything for setup(): the pinMode part is already inside the generated gpio_init() function.',
    'Code bạn gõ vào các ô USER CODE':
        'The code you type into the USER CODE boxes',
    'Giải thích':
        'Explanation',
    'LED_HIGH() / LED_LOW() thay cho digitalWrite(13, HIGH/LOW). Có thêm LED_TOGGLE() để đảo trạng thái.':
        'LED_HIGH() / LED_LOW() replace digitalWrite(13, HIGH/LOW). There is also LED_TOGGLE() to flip the state.',
    '_delay_ms(500) thay cho delay(500). Ở kiểu Arduino (.ino) bạn vẫn dùng delay() bình thường.':
        '_delay_ms(500) replaces delay(500). With the Arduino (.ino) project type you can keep using delay() normally.',
    'Đằng sau là thanh ghi nào?':
        'What is behind it – which registers?',
    'Đây là đoạn code công cụ sinh ra cho ví dụ này (trích từ file sinh ra; dòng dài được ngắt cho vừa trang):':
        'This is the code the tool generated for this example (taken from the generated file; long lines are wrapped to fit the page):',
    'DDRB (Data Direction Register B): mỗi bit chọn hướng của một chân port B, 1 = output, 0 = input. (1<<DDB5) làm PB5 thành output, chính là pinMode(13, OUTPUT).':
        'DDRB (Data Direction Register B): each bit chooses the direction of one pin of port B, 1 = output, 0 = input. (1<<DDB5) makes PB5 an output, exactly pinMode(13, OUTPUT).',
    'PORTB: khi chân là output, bit = mức điện áp ra (1 = 5 V, 0 = 0 V). Ban đầu bằng 0 nên LED tắt.':
        'PORTB: when a pin is an output, the bit is the output voltage level (1 = 5 V, 0 = 0 V). It starts at 0, so the LED is off.',
    'LED_HIGH() = PORTB |= (1<<5): OR với 0b00100000, chỉ bật bit 5, các bit khác giữ nguyên. Trình biên dịch dịch ra đúng 1 lệnh máy sbi 0x05,5 (2 chu kỳ = 0,125 µs ở 16 MHz).':
        'LED_HIGH() = PORTB |= (1<<5): OR with 0b00100000, sets only bit 5 and keeps the others. The compiler produces exactly 1 machine instruction, sbi 0x05,5 (2 cycles = 0.125 µs at 16 MHz).',
    'LED_LOW() = PORTB &= ~(1<<5): AND với 0b11011111, xoá riêng bit 5 (lệnh cbi).':
        'LED_LOW() = PORTB &= ~(1<<5): AND with 0b11011111, clears only bit 5 (the cbi instruction).',
    'LED_TOGGLE() = PINB = (1<<5): trên ATmega328P/ATtiny85, ghi 1 vào một bit của PINx thì phần cứng đảo bit PORTx tương ứng (datasheet, chương I/O-Ports, "Toggling the Pin").':
        'LED_TOGGLE() = PINB = (1<<5): on the ATmega328P/ATtiny85, writing 1 to a bit of PINx makes the hardware toggle the matching PORTx bit (datasheet, I/O-Ports chapter, "Toggling the Pin").',
    'Ví dụ 2: Đọc nút nhấn (digitalRead)':
        'Example 2: Reading a push button (digitalRead)',
    'PB5 (D13): "GPIO Output = 0", label LED (như ví dụ Blink).':
        'PB5 (D13): "GPIO Output = 0", label LED (as in the Blink example).',
    'PD2 (D2, chân 4): click, chọn "GPIO Input pull-up", đặt label NUT.':
        'PD2 (D2, pin 4): click, choose "GPIO Input pull-up", set the label BUTTON.',
    'NUT_READ() thay cho digitalRead(2): trả về 0 (LOW) hoặc 1 (HIGH).':
        'BUTTON_READ() replaces digitalRead(2): it returns 0 (LOW) or 1 (HIGH).',
    'Nút nối giữa chân và GND; khi nhấn thì đọc được 0 vì đã bật pull-up.':
        'The button is connected between the pin and GND; when it is pressed you read 0 because the pull-up is on.',
    '#define NUT_READ()    ((PIND >> 2) & 1)\n/* Port D: Bit7=In Bit6=In Bit5=In Bit4=In Bit3=In Bit2=In(NUT) Bit1=In Bit0=In */\nDDRD = (0<<DDD7) | (0<<DDD6) | (0<<DDD5) | (0<<DDD4) | (0<<DDD3) | (0<<DDD2) | (0<<DDD1) |\n       (0<<DDD0);\nPORTD = (0<<PORTD7) | (0<<PORTD6) | (0<<PORTD5) | (0<<PORTD4) | (0<<PORTD3) | (1<<PORTD2) |\n        (0<<PORTD1) | (0<<PORTD0);':
        '#define BUTTON_READ()    ((PIND >> 2) & 1)\n/* Port D: Bit7=In Bit6=In Bit5=In Bit4=In Bit3=In Bit2=In(BUTTON) Bit1=In Bit0=In */\nDDRD = (0<<DDD7) | (0<<DDD6) | (0<<DDD5) | (0<<DDD4) | (0<<DDD3) | (0<<DDD2) | (0<<DDD1) |\n       (0<<DDD0);\nPORTD = (0<<PORTD7) | (0<<PORTD6) | (0<<PORTD5) | (0<<PORTD4) | (0<<PORTD3) | (1<<PORTD2) |\n        (0<<PORTD1) | (0<<PORTD0);',
    'PD2 là input (bit 2 của DDRD = 0) và bit 2 của PORTD = 1: với chân input, PORTx = 1 nghĩa là bật điện trở kéo lên bên trong chip (20–50 kΩ). Hai dòng này chính là pinMode(2, INPUT_PULLUP).':
        'PD2 is an input (bit 2 of DDRD = 0) and bit 2 of PORTD = 1: for an input pin, PORTx = 1 means the pull-up resistor inside the chip is on (20–50 kΩ). These two lines are exactly pinMode(2, INPUT_PULLUP).',
    'PIND là thanh ghi chỉ đọc mức điện áp thật trên các chân port D.':
        'PIND is a read-only register with the real voltage level of the pins of port D.',
    'NUT_READ() = ((PIND >> 2) & 1): dịch phải 2 bit để bit 2 về vị trí 0, rồi & 1 để bỏ các bit khác. Kết quả 0 hoặc 1, giống digitalRead(2).':
        'BUTTON_READ() = ((PIND >> 2) & 1): shift right by 2 so bit 2 moves to position 0, then & 1 to drop the other bits. The result is 0 or 1, like digitalRead(2).',
    'Ví dụ 3: Serial: gửi và nhận ký tự':
        'Example 3: Serial: sending and receiving characters',
    'void setup() {\n  Serial.begin(9600);\n  Serial.println("Xin chao!");\n}\n\nvoid loop() {\n  if (Serial.available()) {\n    char c = Serial.read();\n    Serial.print("Nhan: ");\n    Serial.println(c);\n  }\n}':
        'void setup() {\n  Serial.begin(9600);\n  Serial.println("Hello!");\n}\n\nvoid loop() {\n  if (Serial.available()) {\n    char c = Serial.read();\n    Serial.print("Got: ");\n    Serial.println(c);\n  }\n}',
    'Mở trang USART0: tick Receiver và Transmitter (hoặc click chân PD0 → RXD, PD1 → TXD).':
        'Open the USART0 page: tick Receiver and Transmitter (or click pin PD0 → RXD, PD1 → TXD).',
    'Tick "Ngắt RX + bộ đệm vòng" (để có usart_available()) và "Chuyển printf() ra USART".':
        'Tick "RX interrupt + ring buffer" (to get usart_available()) and "Send printf() to the USART".',
    '/* USER CODE BEGIN 2 */\nprintf("Xin chao!\\r\\n");\n/* USER CODE END 2 */':
        '/* USER CODE BEGIN 2 */\nprintf("Hello!\\r\\n");\n/* USER CODE END 2 */',
    '/* USER CODE BEGIN WHILE */\nif (usart_available()) {\n    char c = usart_getc();\n    printf("Nhan: %c\\r\\n", c);\n}\n/* USER CODE END WHILE */':
        '/* USER CODE BEGIN WHILE */\nif (usart_available()) {\n    char c = usart_getc();\n    printf("Got: %c\\r\\n", c);\n}\n/* USER CODE END WHILE */',
    'Serial.begin(9600) → nằm sẵn trong usart_init(), tốc độ chọn trên giao diện.':
        'Serial.begin(9600) → is already inside usart_init(); the speed is chosen in the window.',
    'Serial.print / println → printf("...\\r\\n") hoặc usart_puts("...").':
        'Serial.print / println → printf("...\\r\\n") or usart_puts("...").',
    'printf mặc định không in số thực (%f); in số nguyên bằng %d, %u, %ld.':
        'By default printf does not print floating-point numbers (%f); print integers with %d, %u, %ld.',
    'Ở kiểu .ino không dùng Serial cùng lúc với USART sinh ở đây (hai bên tranh nhau một phần cứng).':
        'With the .ino project type do not use Serial together with the USART generated here (both fight for the same hardware).',
    'UBRR0 = 103 quyết định tốc độ baud. Công thức trong datasheet (chế độ thường): UBRR = F_CPU / (16 × baud) − 1 = 16 000 000 / (16 × 9600) − 1 ≈ 103. Baud thật = 16 000 000 / (16 × 104) = 9615, sai số +0,16 % (dưới khoảng 2 % là truyền ổn). Công cụ tự tính và in sai số ngay trong chú thích.':
        'UBRR0 = 103 sets the baud rate. The datasheet formula (normal mode): UBRR = F_CPU / (16 × baud) − 1 = 16 000 000 / (16 × 9600) − 1 ≈ 103. Real baud rate = 16 000 000 / (16 × 104) = 9615, error +0.16 % (below about 2 % the transmission is reliable). The tool calculates it and prints the error in the comment.\n',
    'UCSR0B: RXEN0 / TXEN0 bật bộ nhận / bộ phát (lúc này chân PD0 / PD1 do USART điều khiển). RXCIE0 bật ngắt "nhận xong 1 byte".':
        'UCSR0B: RXEN0 / TXEN0 turn the receiver / transmitter on (the pins PD0 / PD1 are now controlled by the USART). RXCIE0 enables the "one byte received" interrupt.',
    'UCSR0C: UCSZ01:UCSZ00 = 11 → 8 bit dữ liệu; UPM01:UPM00 = 00 → không parity; USBS0 = 0 → 1 stop bit. Tức là khung 8N1, giống Serial.begin(9600).':
        'UCSR0C: UCSZ01:UCSZ00 = 11 → 8 data bits; UPM01:UPM00 = 00 → no parity; USBS0 = 0 → 1 stop bit. That is the 8N1 frame, the same as Serial.begin(9600).',
    'ISR(USART_RX_vect): mỗi khi nhận đủ một byte, phần cứng gọi hàm này. Hàm đọc UDR0 và cất vào bộ đệm vòng rx_buffer. usart_available() chỉ trả về số byte đang chờ trong bộ đệm. Serial của Arduino cũng làm đúng như vậy.':
        'ISR(USART_RX_vect): every time a whole byte has been received the hardware calls this function. It reads UDR0 and stores the byte in the ring buffer rx_buffer. usart_available() only returns the number of bytes waiting in the buffer. The Arduino Serial does exactly the same.',
    'usart_putc(): chờ cờ UDRE0 (thanh ghi dữ liệu đã trống) rồi ghi byte vào UDR0. Phần cứng tự đẩy từng bit ra chân TX.':
        'usart_putc(): waits for the UDRE0 flag (data register empty), then writes the byte to UDR0. The hardware shifts the bits out of the TX pin by itself.',
    'Ví dụ 4: Đọc analog (analogRead)':
        'Example 4: Reading an analog input (analogRead)',
    'Click chân PC0 (A0, chân 23) → "ADC0 (ADC)". ADC được bật, tham chiếu AVCC giống Arduino.':
        'Click pin PC0 (A0, pin 23) → "ADC0 (ADC)". The ADC is turned on and the reference is AVCC, like Arduino.',
    'Bật Transmitter + printf ở trang USART0 như ví dụ Serial (không cần Receiver).':
        'Turn on the Transmitter + printf on the USART0 page as in the Serial example (the Receiver is not needed).',
    'read_adc(0) thay cho analogRead(A0); số trong ngoặc là số kênh: A0 = 0 … A5 = 5.':
        'read_adc(0) replaces analogRead(A0); the number in brackets is the channel: A0 = 0 … A5 = 5.',
    'Kết quả 0 … 1023 như Arduino. Đổi ra mV: v * 5000UL / 1023.':
        'The result is 0 … 1023 as in Arduino. To convert to mV: v * 5000UL / 1023.',
    'ADMUX: REFS1:REFS0 = 01 → điện áp tham chiếu là AVCC (5 V), giống Arduino. 4 bit thấp (MUX3:0) là số kênh, nên read_adc(0) chọn ADC0 = chân PC0 = A0.':
        'ADMUX: REFS1:REFS0 = 01 → the reference voltage is AVCC (5 V), like Arduino. The 4 low bits (MUX3:0) are the channel number, so read_adc(0) selects ADC0 = pin PC0 = A0.',
    'ADCSRA: ADEN = 1 bật bộ ADC. ADPS2:0 = 111 → chia clock cho 128: 16 MHz / 128 = 125 kHz. Datasheet yêu cầu 50–200 kHz để đạt đủ 10 bit; công cụ tự chọn bộ chia phù hợp với F_CPU.':
        'ADCSRA: ADEN = 1 turns the ADC on. ADPS2:0 = 111 → divide the clock by 128: 16 MHz / 128 = 125 kHz. The datasheet asks for 50–200 kHz to get the full 10 bits; the tool chooses the prescaler that fits F_CPU.',
    'read_adc(): ghi ADSC = 1 để bắt đầu đo, chờ cờ ADIF lên 1 (đo xong), xoá ADIF bằng cách ghi 1 vào nó (quy tắc của AVR: cờ ngắt được xoá bằng cách ghi 1), rồi đọc ADCW (ADCL và ADCH ghép lại thành 10 bit).':
        'read_adc(): write ADSC = 1 to start the conversion, wait until the ADIF flag becomes 1 (done), clear ADIF by writing 1 to it (an AVR rule: interrupt flags are cleared by writing 1), then read ADCW (ADCL and ADCH combined into 10 bits).',
    'DIDR0: tắt bộ đệm số trên chân ADC0, giảm nhiễu và dòng tiêu thụ khi chân chỉ dùng cho analog.':
        'DIDR0: turns off the digital input buffer on pin ADC0, which reduces noise and current when the pin is used only as analog.',
    'Ví dụ 5: Băm xung PWM (analogWrite)':
        'Example 5: PWM output (analogWrite)',
    'Click chân PB3 (D11, chân 17) → "OC2A (PWM Timer2)".':
        'Click pin PB3 (D11, pin 17) → "OC2A (Timer2 PWM)".',
    'Công cụ tự đặt Timer2: clk/64, Fast PWM, ngõ ra OC2A không đảo → tần số 976 Hz. Chân PB3 tự thành output.':
        'The tool sets up Timer2 by itself: clk/64, Fast PWM, non-inverting output OC2A → frequency 976 Hz. Pin PB3 becomes an output automatically.',
    '(Arduino Uno để chân 11 ở 490 Hz, chế độ PWM Phase Correct. Muốn giống hệt thì ở trang Timer2 chọn Chế độ = "PWM Phase Correct (TOP=0xFF)".)':
        '(The Arduino Uno runs pin 11 at 490 Hz, in Phase Correct PWM mode. To get exactly the same, choose Mode = "PWM Phase Correct (TOP=0xFF)" on the Timer2 page.)',
    'OCR2A = i thay cho analogWrite(11, i): 255 = luôn bật, 128 ≈ 50 %. Riêng OCR2A = 0 vẫn còn một xung rất hẹp (1 nhịp timer); analogWrite(…, 0) của Arduino thì tắt hẳn chân.':
        'OCR2A = i replaces analogWrite(11, i): 255 = always on, 128 ≈ 50 %. Note that OCR2A = 0 still leaves a very narrow pulse (1 timer tick), while analogWrite(…, 0) in Arduino switches the pin off completely.',
    'Các chân PWM khác: D6 = OCR0A, D5 = OCR0B, D9 = OCR1A, D10 = OCR1B, D3 = OCR2B (bật ngõ ra tương ứng ở trang Timer).':
        'The other PWM pins: D6 = OCR0A, D5 = OCR0B, D9 = OCR1A, D10 = OCR1B, D3 = OCR2B (turn on the matching output on the Timer page).',
    'Ở kiểu .ino không dùng Timer0 cho PWM (D5, D6) vì Timer0 là của millis().':
        'With the .ino project type do not use Timer0 for PWM (D5, D6) because Timer0 belongs to millis().',
    'TCCR2A: WGM21:WGM20 = 11 (và WGM22 = 0 ở TCCR2B) → chế độ Fast PWM: bộ đếm TCNT2 đếm 0 → 255 rồi quay lại 0.':
        'TCCR2A: WGM21:WGM20 = 11 (and WGM22 = 0 in TCCR2B) → Fast PWM mode: the counter TCNT2 counts 0 → 255 and then returns to 0.',
    'COM2A1:COM2A0 = 10 → PWM không đảo: chân OC2A lên 1 khi bộ đếm về 0, xuống 0 khi bộ đếm bằng OCR2A. Vì vậy OCR2A càng lớn, xung càng rộng, LED càng sáng.':
        'COM2A1:COM2A0 = 10 → non-inverting PWM: the OC2A pin goes to 1 when the counter returns to 0 and to 0 when the counter equals OCR2A. So the larger OCR2A is, the wider the pulse and the brighter the LED.',
    'TCCR2B: CS22:CS20 = 100 → clk/64: bộ đếm tăng mỗi 4 µs, 256 bước = 1,024 ms → tần số 976,6 Hz. Công cụ in sẵn tần số này trong chú thích.':
        'TCCR2B: CS22:CS20 = 100 → clk/64: the counter advances every 4 µs, 256 steps = 1.024 ms → frequency 976.6 Hz. The tool prints this frequency in the comment.',
    'TIMSK2 = 0: không cần ngắt, phần cứng tự tạo xung, CPU rảnh hoàn toàn.':
        'TIMSK2 = 0: no interrupt is needed, the hardware creates the pulses by itself and the CPU is completely free.',
    'Ví dụ 6: Ngắt ngoài (attachInterrupt)':
        'Example 6: External interrupt (attachInterrupt)',
    'volatile int dem = 0;\n\nvoid nhan() {\n  dem++;\n  digitalWrite(13, !digitalRead(13));\n}\n\nvoid setup() {\n  pinMode(13, OUTPUT);\n  pinMode(2, INPUT_PULLUP);\n  attachInterrupt(digitalPinToInterrupt(2), nhan, FALLING);\n}\n\nvoid loop() {\n}':
        'volatile int count = 0;\n\nvoid pressed() {\n  count++;\n  digitalWrite(13, !digitalRead(13));\n}\n\nvoid setup() {\n  pinMode(13, OUTPUT);\n  pinMode(2, INPUT_PULLUP);\n  attachInterrupt(digitalPinToInterrupt(2), pressed, FALLING);\n}\n\nvoid loop() {\n}',
    'PB5: Output = 0, label LED. PD2: Input pull-up, label NUT.':
        'PB5: Output = 0, label LED. PD2: Input pull-up, label BUTTON.',
    'Click PD2 → "INT0". Ở trang "Ngắt ngoài / Pin change", "Kích hoạt khi" = Cạnh xuống (FALLING).':
        'Click PD2 → "INT0". On the "External int. / Pin change" page, "Trigger on" = Falling edge (FALLING).',
    'Code sinh ra đã có hàm ISR(INT0_vect) với khối USER CODE INT0_vect: viết thân hàm nhan() vào đó.':
        'The generated code already contains the function ISR(INT0_vect) with the USER CODE block INT0_vect: write the body of pressed() there.',
    '/* USER CODE BEGIN Variables */\nvolatile int dem = 0;\n/* USER CODE END Variables */':
        '/* USER CODE BEGIN Variables */\nvolatile int count = 0;\n/* USER CODE END Variables */',
    '/* USER CODE BEGIN INT0_vect */\ndem++;\nLED_TOGGLE();\n/* USER CODE END INT0_vect */':
        '/* USER CODE BEGIN INT0_vect */\ncount++;\nLED_TOGGLE();\n/* USER CODE END INT0_vect */',
    'attachInterrupt(…, FALLING) → bật INT0 + chọn Cạnh xuống trên giao diện; hàm ngắt là ISR(INT0_vect).':
        'attachInterrupt(…, FALLING) → turn on INT0 + choose Falling edge in the window; the handler is ISR(INT0_vect).',
    'Biến dùng chung giữa ngắt và vòng lặp phải khai báo volatile (giống Arduino).':
        'A variable shared between an interrupt and the main loop must be declared volatile (as in Arduino).',
    'D3 là INT1. Chân khác dùng PCINT (ngắt đổi mức) ở trang Ports, cột PCINT.':
        'D3 is INT1. Other pins use PCINT (pin change interrupt) on the Ports page, column PCINT.',
    '/* INT0: On, Falling edge; INT1: Off */\nEICRA = (0<<ISC11) | (0<<ISC10) | (1<<ISC01) | (0<<ISC00);\nEIMSK = (0<<INT1) | (1<<INT0);\nEIFR = (1<<INTF1) | (1<<INTF0);\n\n/* External Interrupt 0 */\nISR(INT0_vect)\n{\n    /* USER CODE BEGIN INT0_vect */\n    dem++;\n    LED_TOGGLE();\n\n    /* USER CODE END INT0_vect */\n}':
        '/* INT0: On, Falling edge; INT1: Off */\nEICRA = (0<<ISC11) | (0<<ISC10) | (1<<ISC01) | (0<<ISC00);\nEIMSK = (0<<INT1) | (1<<INT0);\nEIFR = (1<<INTF1) | (1<<INTF0);\n\n/* External Interrupt 0 */\nISR(INT0_vect)\n{\n    /* USER CODE BEGIN INT0_vect */\n    count++;\n    LED_TOGGLE();\n\n    /* USER CODE END INT0_vect */\n}',
    'EICRA: ISC01:ISC00 = 10 → ngắt INT0 xảy ra ở cạnh xuống (FALLING). Các giá trị khác: 00 = mức thấp, 01 = mọi thay đổi (CHANGE), 11 = cạnh lên (RISING).':
        'EICRA: ISC01:ISC00 = 10 → the INT0 interrupt happens on the falling edge (FALLING). The other values: 00 = low level, 01 = any change (CHANGE), 11 = rising edge (RISING).',
    'EIMSK: bit INT0 = 1 cho phép ngắt INT0.':
        'EIMSK: bit INT0 = 1 allows the INT0 interrupt.',
    'EIFR: ghi 1 vào INTF0 để xoá cờ cũ (nếu có), tránh nhảy vào ngắt ngay khi vừa bật.':
        'EIFR: writing 1 to INTF0 clears an old flag (if any), so the program does not jump into the interrupt right after it is enabled.',
    'sei() bật bit I trong thanh ghi SREG, là "công tắc tổng" của mọi ngắt.':
        'sei() sets the I bit in the SREG register, the "master switch" of all interrupts.',
    'ISR(INT0_vect): avr-gcc đặt địa chỉ hàm này vào ô INT0 của bảng vector ngắt. Khi có cạnh xuống, CPU tự nhảy tới đây. attachInterrupt() của Arduino làm cùng việc nhưng thêm một lần gọi hàm qua con trỏ.':
        'ISR(INT0_vect): avr-gcc puts the address of this function into the INT0 slot of the interrupt vector table. When a falling edge comes, the CPU jumps here by itself. The Arduino attachInterrupt() does the same but adds one more call through a pointer.',
    'Ví dụ 7: Đếm thời gian 1 ms (millis)':
        'Example 7: Counting time in 1 ms steps (millis)',
    'unsigned long truoc = 0;\n\nvoid loop() {\n  if (millis() - truoc >= 1000) {\n    truoc += 1000;\n    digitalWrite(13, !digitalRead(13));\n  }\n}':
        'unsigned long previous = 0;\n\nvoid loop() {\n  if (millis() - previous >= 1000) {\n    previous += 1000;\n    digitalWrite(13, !digitalRead(13));\n  }\n}',
    'Trang Timer1: bấm "Tính theo chu kỳ ngắt…", nhập 1 (ms). Công cụ đặt clk/64, CTC, OCR1A = 249 và bật ngắt Compare Match A.':
        'Timer1 page: press "Calculate from interrupt period…" and enter 1 (ms). The tool sets clk/64, CTC, OCR1A = 249 and turns on the Compare Match A interrupt.',
    '/* USER CODE BEGIN 0 */\nunsigned long lay_ms(void)\n{\n    unsigned long t;\n    cli();\n    t = tick_ms;\n    sei();\n    return t;\n}\n/* USER CODE END 0 */':
        '/* USER CODE BEGIN 0 */\nunsigned long get_ms(void)\n{\n    unsigned long t;\n    cli();\n    t = tick_ms;\n    sei();\n    return t;\n}\n/* USER CODE END 0 */',
    '/* USER CODE BEGIN WHILE */\nstatic unsigned long truoc = 0;\nif (lay_ms() - truoc >= 1000) {\n    truoc += 1000;\n    LED_TOGGLE();\n}\n/* USER CODE END WHILE */':
        '/* USER CODE BEGIN WHILE */\nstatic unsigned long previous = 0;\nif (get_ms() - previous >= 1000) {\n    previous += 1000;\n    LED_TOGGLE();\n}\n/* USER CODE END WHILE */',
    'Ngắt Timer1 chạy mỗi 1 ms và tăng tick_ms; lay_ms() đóng vai trò millis().':
        'The Timer1 interrupt runs every 1 ms and increments tick_ms; get_ms() plays the role of millis().',
    'cli()/sei() khi đọc biến 4 byte để không bị ngắt chen vào giữa.':
        'cli()/sei() when reading a 4-byte variable so that an interrupt cannot cut in halfway.',
    'Ở kiểu .ino đã có millis() sẵn; dùng cách này khi cần một nhịp riêng (ví dụ 100 µs).':
        'With the .ino project type millis() already exists; use this method when you need a tick of your own (for example 100 µs).',
    'TCCR1B: WGM13:WGM10 = 0100 (bit WGM12 = 1) → chế độ CTC: bộ đếm đếm tới OCR1A rồi tự về 0. CS12:CS10 = 011 → clk/64: 16 MHz / 64 = 250 kHz, mỗi nhịp 4 µs.':
        'TCCR1B: WGM13:WGM10 = 0100 (bit WGM12 = 1) → CTC mode: the counter counts up to OCR1A and returns to 0 by itself. CS12:CS10 = 011 → clk/64: 16 MHz / 64 = 250 kHz, one tick every 4 µs.',
    'OCR1A = 249 (0x00F9): đếm 0, 1, …, 249 là 250 nhịp × 4 µs = 1 ms. Là 249 chứ không phải 250 vì bộ đếm bắt đầu từ 0. Nút "Tính theo chu kỳ ngắt…" tự tính giá trị này.':
        'OCR1A = 249 (0x00F9): counting 0, 1, …, 249 is 250 ticks × 4 µs = 1 ms. It is 249 and not 250 because the counter starts from 0. The "Calculate from interrupt period…" button calculates this value for you.',
    'TIMSK1: OCIE1A = 1 → mỗi lần khớp, phần cứng gọi ISR(TIMER1_COMPA_vect).':
        'TIMSK1: OCIE1A = 1 → every time there is a match, the hardware calls ISR(TIMER1_COMPA_vect).',
    'Thanh ghi 16 bit được ghi thành 2 nửa, byte cao (H) trước, byte thấp (L) sau. Datasheet yêu cầu thứ tự này vì AVR dùng một thanh ghi tạm chung cho các thanh ghi 16 bit.':
        'A 16-bit register is written in 2 halves, the high byte (H) first and the low byte (L) second. The datasheet requires this order because the AVR uses one shared temporary register for all 16-bit registers.',
    'Trong lay_ms(), cli() / sei() cần thiết vì đọc biến 32 bit tốn 4 lệnh. Nếu ngắt chen vào giữa thì đọc được nửa cũ nửa mới. millis() của Arduino cũng tắt ngắt khi đọc.':
        'In get_ms(), cli() / sei() are needed because reading a 32-bit variable takes 4 instructions. If an interrupt cuts in halfway you read half old and half new. The Arduino millis() also disables interrupts while reading.',
    'Ví dụ 8: I2C: quét địa chỉ (Wire)':
        'Example 8: I2C: scanning addresses (Wire)',
    '#include <Wire.h>\n\nvoid setup() {\n  Serial.begin(9600);\n  Wire.begin();\n  for (byte a = 1; a < 127; a++) {\n    Wire.beginTransmission(a);\n    if (Wire.endTransmission() == 0) {\n      Serial.print("Thay: 0x");\n      Serial.println(a, HEX);\n    }\n  }\n}':
        '#include <Wire.h>\n\nvoid setup() {\n  Serial.begin(9600);\n  Wire.begin();\n  for (byte a = 1; a < 127; a++) {\n    Wire.beginTransmission(a);\n    if (Wire.endTransmission() == 0) {\n      Serial.print("Found: 0x");\n      Serial.println(a, HEX);\n    }\n  }\n}',
    'Click chân PC4 (A4) → "SDA (TWI/I2C)". Trang TWI: Vai trò = Master, tần số 100 kHz.':
        'Click pin PC4 (A4) → "SDA (TWI/I2C)". TWI page: Role = Master, frequency 100 kHz.',
    'Bật Transmitter + printf ở trang USART0.':
        'Turn on the Transmitter + printf on the USART0 page.',
    '/* USER CODE BEGIN 2 */\nfor (unsigned char a = 1; a < 127; a++) {\n    if (i2c_start(a << 1))\n        printf("Thay: 0x%02X\\r\\n", a);\n    i2c_stop();\n}\n/* USER CODE END 2 */':
        '/* USER CODE BEGIN 2 */\nfor (unsigned char a = 1; a < 127; a++) {\n    if (i2c_start(a << 1))\n        printf("Found: 0x%02X\\r\\n", a);\n    i2c_stop();\n}\n/* USER CODE END 2 */',
    'i2c_start(dia_chi << 1) bắt đầu và gửi địa chỉ ghi; trả về 1 nếu thiết bị trả lời (ACK).':
        'i2c_start(address << 1) starts the transfer and sends the write address; it returns 1 if the device answers (ACK).',
    'Đọc: i2c_start((dia_chi << 1) | 1), rồi i2c_read(1) cho các byte giữa, i2c_read(0) cho byte cuối, cuối cùng i2c_stop().':
        'Read: i2c_start((address << 1) | 1), then i2c_read(1) for the middle bytes, i2c_read(0) for the last byte, and finally i2c_stop().',
    'TWBR = 72, bộ chia trước (TWPS) = 1: SCL = F_CPU / (16 + 2 × TWBR × 4^TWPS) = 16 000 000 / (16 + 144) = 100 kHz. Bạn chỉ nhập 100 kHz, công cụ tự tìm TWBR và TWPS.':
        'TWBR = 72, prescaler (TWPS) = 1: SCL = F_CPU / (16 + 2 × TWBR × 4^TWPS) = 16 000 000 / (16 + 144) = 100 kHz. You only type 100 kHz, the tool finds TWBR and TWPS.',
    'TWCR là "bảng điều khiển" của I2C. Mỗi bước gửi lệnh bằng cách ghi TWINT = 1 (xoá cờ) cùng với TWSTA (tạo START), TWSTO (tạo STOP) hoặc TWEA (trả ACK), rồi chờ TWINT lên 1 lại, nghĩa là phần cứng đã làm xong bước đó.':
        'TWCR is the "control panel" of I2C. Each step sends a command by writing TWINT = 1 (clear the flag) together with TWSTA (generate START), TWSTO (generate STOP) or TWEA (answer with ACK), then waits until TWINT becomes 1 again, which means the hardware has finished that step.',
    'TWSR & 0xF8 là mã trạng thái (bảng trong datasheet, chương 2-wire Serial Interface): 0x08 = đã gửi START, 0x18 = địa chỉ + ghi được ACK, 0x40 = địa chỉ + đọc được ACK, 0x28 = byte dữ liệu được ACK. i2c_start() trả về 1 khi nhận được 0x18 hoặc 0x40.':
        'TWSR & 0xF8 is the status code (a table in the datasheet, chapter 2-wire Serial Interface): 0x08 = START sent, 0x18 = address + write was ACKed, 0x40 = address + read was ACKed, 0x28 = data byte was ACKed. i2c_start() returns 1 when it receives 0x18 or 0x40.',
    'Ví dụ 9: ATtiny85: LED sáng theo biến trở':
        'Example 9: ATtiny85: an LED that follows a potentiometer',
    'Chọn Chip = ATtiny85. Nguồn clock mặc định RC nội 8 MHz.':
        'Choose Chip = ATtiny85. The default clock source is the internal 8 MHz RC.',
    'PB0 (chân 5): Output = 0, label LED.':
        'PB0 (pin 5): Output = 0, label LED.',
    'Click PB2 (chân 7) → "ADC1 (ADC)". Tham chiếu VCC.':
        'Click PB2 (pin 7) → "ADC1 (ADC)". The reference is VCC.',
    'Trên ATtiny85: A1 = PB2, A2 = PB4, A3 = PB3; số kênh của read_adc() là số sau chữ A.':
        'On the ATtiny85: A1 = PB2, A2 = PB4, A3 = PB3; the channel number of read_adc() is the number after the letter A.',
    'Nhớ ghi fuse một lần (nút Ghi fuse) để chip chạy đúng 8 MHz; chip mới chạy 1 MHz.':
        'Remember to write the fuses once (the Write fuses button) so the chip runs at the right 8 MHz; a new chip runs at 1 MHz.',
    'ATtiny85 chỉ có port B (PB0…PB5) nên chỉ có DDRB / PORTB / PINB. Bit 0 của DDRB = 1 → PB0 là output.':
        'The ATtiny85 has only port B (PB0…PB5), so there are only DDRB / PORTB / PINB. Bit 0 of DDRB = 1 → PB0 is an output.',
    'ADMUX: REFS2:REFS0 = 000 → tham chiếu là VCC. MUX3:0 = 0001 → kênh ADC1 = chân PB2.':
        'ADMUX: REFS2:REFS0 = 000 → the reference is VCC. MUX3:0 = 0001 → channel ADC1 = pin PB2.',
    'ADCSRA: ADPS2:0 = 110 → chia 64: 8 MHz / 64 = 125 kHz (nằm trong 50–200 kHz).':
        'ADCSRA: ADPS2:0 = 110 → divide by 64: 8 MHz / 64 = 125 kHz (within 50–200 kHz).',
    'Tên thanh ghi giống ATmega328P (ADMUX, ADCSRA) nhưng vị trí và ý nghĩa vài bit khác nhau. Ví dụ ATtiny85 có thêm REFS2, và bảng kênh MUX cũng khác. Viết tay rất dễ nhầm; công cụ sinh đúng theo từng chip.':
        'The register names are the same as on the ATmega328P (ADMUX, ADCSRA) but the position and meaning of a few bits differ. For example the ATtiny85 has an extra REFS2, and its MUX channel table is different too. By hand it is very easy to mix them up; the tool generates the right code for each chip.',
    'Tất cả các ví dụ trên đã được biên dịch thử ở cả hai kiểu AVR-GCC và Arduino (.ino) bằng lệnh python tools\\guide_examples.py.':
        'All the examples above were compiled for both the AVR-GCC and the Arduino (.ino) project types with the command python tools\\guide_examples.py.',
    'Màn hình chính':
        'Main window',
    'Hình 1 – Màn hình chính (ATmega328P, kiểu AVR-GCC)':
        'Figure 1 – Main window (ATmega328P, AVR-GCC project type)',
    'Vùng':
        'Area',
    'Chức năng':
        'Function',
    'Thanh công cụ trên':
        'Top toolbar',
    'Mới, Mở, Lưu, Lưu thành; chọn Chip (ATmega328P / ATtiny85) và Gói chân.':
        'New, Open, Save, Save as; choose the Chip (ATmega328P / ATtiny85), the Package and the Language.',
    'Thanh công cụ dưới':
        'Bottom toolbar',
    'Build (F7), Nạp flash (F8), Ghi fuse, chọn Mạch nạp và Cổng, Copy code.':
        'Build (F7), Flash (F8), Write fuses, choose the Programmer and the Port, Copy code.',
    'Cột trái':
        'Left column',
    'Danh sách trang cấu hình: Chip & Clock, Ports, Ngắt ngoài, Timer, USART, SPI, TWI, ADC, Analog Comparator, Watchdog, Sleep/Power.':
        'List of configuration pages: Chip & Clock, Ports, External interrupts, Timer, USART, SPI, TWI, ADC, Analog Comparator, Watchdog, Sleep/Power.',
    'Giữa':
        'Middle',
    'Form cấu hình của trang đang chọn.':
        'The configuration form of the selected page.',
    'Phải trên':
        'Top right',
    'Hình chip. Màu chân: xanh lá = output, xanh dương = input, xanh ngọc = pull-up, cam = ngoại vi, tím = analog, xám = hệ thống, đỏ = xung đột.':
        'The chip picture. Pin colours: green = output, blue = input, turquoise = pull-up, orange = peripheral, purple = analog, grey = system, red = conflict.',
    'Phải dưới':
        'Bottom right',
    'Tab Code (ô File chọn file để xem), Fuse, Makefile / arduino-cli, Cảnh báo, Output.':
        'Tabs Code (the File box selects which file to view), Fuse, Makefile / arduino-cli, Warnings, Output.',
    'Thanh trạng thái':
        'Status bar',
    'F_CPU, giá trị fuse và số cảnh báo.':
        'F_CPU, the fuse values and the number of warnings.',
    'Code được sinh lại ngay mỗi khi bạn đổi một ô cấu hình.':
        'The code is regenerated immediately every time you change a setting.',
    'Các bước tạo một project':
        'Steps to create a project',
    'Chọn Chip và Gói chân trên thanh công cụ.':
        'Choose the Chip and the Package on the toolbar.',
    'Trang Chip & Clock / Fuse: đặt tên dự án, chọn Kiểu project và có tách file hay không, chọn nguồn clock và các fuse.':
        'On the Chip & Clock / Fuse page: set the project name, choose the Project type and whether to split the files, choose the clock source and the fuses.',
    'Cấu hình chân: click vào chân trên hình chip, hoặc dùng trang Ports (GPIO).':
        'Configure the pins: click a pin on the chip picture, or use the Ports (GPIO) page.',
    'Bật các ngoại vi cần dùng ở các trang bên trái.':
        'Turn on the peripherals you need on the pages on the left.',
    'Xem tab Cảnh báo và sửa nếu có.':
        'Look at the Warnings tab and fix what it reports.',
    'Bấm Lưu (Ctrl+S). Lần đầu sẽ hỏi Tên và Thư mục; project được tạo tại <Thư mục>\\<Tên>\\<Tên>.avrw.':
        'Press Save (Ctrl+S). The first time it asks for a Name and a Folder; the project is created in <Folder>\\<Name>\\<Name>.avrw.',
    'Viết code của bạn vào giữa các cặp USER CODE BEGIN / END trong file đã sinh.':
        'Write your code between the USER CODE BEGIN / END pairs in the generated files.',
    'Build (F7), nạp flash (F8). Ghi fuse một lần khi đổi clock hoặc fuse.':
        'Build (F7), Flash (F8). Write the fuses once when you change the clock or the fuses.',
    'Dự án':
        'Project',
    'Tên dự án: dùng cho tên thư mục và tên sketch .ino.':
        'Project name: used for the folder name and the name of the .ino sketch.',
    'Bỏ qua init của ngoại vi không dùng: bật thì code gọn hơn; tắt thì mọi ngoại vi đều có hàm init ghi giá trị mặc định, giống CodeVision.':
        'Skip init of unused peripherals: when on, the code is more compact; when off, every peripheral gets an init function that writes the default values, like in CodeVision.',
    'Đầu ra code':
        'Code output',
    'Ô':
        'Box',
    'Ý nghĩa':
        'Meaning',
    'Kiểu project':
        'Project type',
    'AVR-GCC (main.c + Makefile) hoặc Arduino (.ino sketch).':
        'AVR-GCC (main.c + Makefile) or Arduino (.ino sketch).',
    'Tách mỗi ngoại vi ra file .c/.h riêng':
        'One .c/.h file per peripheral',
    'Bật để có timer.c/h, usart.c/h… Label chân nằm trong main.h (AVR-GCC) hoặc board.h (Arduino).':
        'Turn on to get timer.c/h, usart.c/h… The pin labels are in main.h (AVR-GCC) or board.h (Arduino).',
    'Chỉ hiện khi chọn Arduino: Uno, Nano, Nano (bootloader cũ), Pro Mini 5 V / 3.3 V; ATtiny85 RC 1/8 MHz, PLL 16 MHz, thạch anh 8/16/20 MHz.':
        'Only shown when Arduino is chosen: Uno, Nano, Nano (old bootloader), Pro Mini 5 V / 3.3 V; ATtiny85 RC 1/8 MHz, PLL 16 MHz, crystal 8/16/20 MHz.',
    'Đặt clock theo board':
        'Set clock from board',
    'Chỉnh phần Nguồn clock cho khớp với board đã chọn.':
        'Changes the Clock source so it matches the selected board.',
    'Hình 2 – Kiểu Arduino, bật tách file, đang xem usart.h':
        'Figure 2 – Arduino project type, split files turned on, viewing usart.h',
    'Nguồn clock và fuse':
        'Clock source and fuses',
    'Nguồn clock: RC nội 8 MHz, RC 128 kHz, thạch anh ngoài, clock ngoài, PLL (ATtiny85)… Công cụ tự tính CKSEL/SUT.':
        'Clock source: internal RC 8 MHz, RC 128 kHz, external crystal, external clock, PLL (ATtiny85)… The tool calculates CKSEL/SUT for you.',
    'CKDIV8: chia clock cho 8 (fuse). Bộ chia lúc chạy: ghi CLKPR trong code.':
        'CKDIV8: divide the clock by 8 (fuse). Run-time prescaler: writes CLKPR in the code.',
    'Ô F_CPU hiển thị tần số thực và giá trị fuse Low/High/Ext.':
        'The F_CPU box shows the real frequency and the Low/High/Ext fuse values.',
    'Fuse khác: BOD, EESAVE, WDTON, SPIEN, DWEN, RSTDISBL, boot size, BOOTRST, SELFPRGEN.':
        'Other fuses: BOD, EESAVE, WDTON, SPIEN, DWEN, RSTDISBL, boot size, BOOTRST, SELFPRGEN.',
    'CẢNH BÁO: bật RSTDISBL hoặc DWEN, hay tắt SPIEN, sẽ làm mất khả năng nạp ISP. Muốn nạp lại phải dùng mạch nạp cao áp (HVPP/HVSP). Công cụ hỏi xác nhận trước khi ghi các fuse này.':
        'WARNING: setting RSTDISBL or DWEN, or clearing SPIEN, takes away the ability to program through ISP. To program again you need a high-voltage programmer (HVPP/HVSP). The tool asks for confirmation before it writes these fuses.',
    'Cấu hình chân':
        'Configuring pins',
    'Click trên hình chip':
        'Clicking on the chip picture',
    'Click vào một chân để mở menu: Input, Input pull-up, Output 0/1, hoặc chức năng thay thế của chân đó (TXD, RXD, XCK, OC1A, ADC3, SDA, SCL, INT0, PCINTx…). Chọn chức năng thay thế sẽ bật ngoại vi tương ứng. Chân bị hai chức năng dùng chung sẽ tô đỏ.':
        'Click a pin to open a menu: Input, Input pull-up, Output 0/1, or the alternate function of that pin (TXD, RXD, XCK, OC1A, ADC3, SDA, SCL, INT0, PCINTx…). Choosing an alternate function turns on the matching peripheral. A pin used by two functions turns red.',
    'Hình 3 – Trang Ports (GPIO)':
        'Figure 3 – Ports (GPIO) page',
    'Mỗi chân có Chế độ, Label và PCINT. Khi đặt Label (ví dụ LED), code sinh các macro:':
        'Every pin has Mode, Label and PCINT. When you set a Label (for example LED), the code gets the macros:',
    'Ngoại vi':
        'Peripheral',
    'Nội dung chính':
        'Main contents',
    'Hàm / biến sinh ra':
        'Generated functions / variables',
    'Ngắt ngoài / Pin change':
        'External int. / Pin change',
    'INT0, INT1 (cạnh lên/xuống/mức thấp), PCINT theo từng chân.':
        'INT0, INT1 (rising/falling edge/low level), PCINT for each pin.',
    'Prescaler, chế độ (Normal, CTC, Fast PWM, Phase-correct), OCRxA/B, ngõ ra OCx, ngắt OVF/COMPA/COMPB, Input capture (Timer1). Timer2 có chế độ async 32.768 kHz. Timer1 ATtiny85 dùng được PLL 64 MHz.':
        'Prescaler, mode (Normal, CTC, Fast PWM, Phase-correct), OCRxA/B, outputs OCx, OVF/COMPA/COMPB interrupts, Input capture (Timer1). Timer2 has an async mode with 32.768 kHz. Timer1 of the ATtiny85 can use the 64 MHz PLL.',
    'Chế độ: không đồng bộ, đồng bộ master, đồng bộ slave (chân XCK = PD4), cực tính XCK, baud (báo sai số), U2X, khung dữ liệu, ngắt RX/TX/UDRE, bộ đệm vòng RX, printf.':
        'Mode: asynchronous, synchronous master, synchronous slave (pin XCK = PD4), XCK polarity, baud rate (with its error), U2X, frame format, RX/TX/UDRE interrupts, RX ring buffer, printf.',
    'Master/slave, mode 0–3, tốc độ SCK, thứ tự bit, ngắt.':
        'Master/slave, mode 0–3, SCK speed, bit order, interrupt.',
    'spi_transfer (khi không bật ngắt SPI)':
        'spi_transfer (when the SPI interrupt is off)',
    'Master: tần số SCL, pull-up. Slave: địa chỉ 7 bit, general call, kích thước bộ đệm.':
        'Master: SCL frequency, pull-up. Slave: 7-bit address, general call, buffer size.',
    'SPI (DO=PB1, DI=PB0, USCK=PB2) hoặc I2C master.':
        'SPI (DO=PB1, DI=PB0, USCK=PB2) or I2C master.',
    'Tham chiếu, prescaler, chọn kênh, căn trái 8 bit, nguồn kích, ngắt.':
        'Reference, prescaler, channel selection, left-adjust 8 bit, trigger source, interrupt.',
    'Ngõ vào, ngắt theo cạnh, kích Input capture.':
        'Inputs, edge interrupt, trigger of Input capture.',
    'Tắt / ngắt / reset / ngắt + reset, thời gian timeout.':
        'Off / interrupt / reset / interrupt + reset, time-out.',
    'ISR(WDT_vect); chế độ reset tự thêm lệnh wdr trong vòng lặp':
        'ISR(WDT_vect); in reset mode a wdr instruction is added to the loop',
    'Chế độ ngủ, tắt clock ngoại vi không dùng (PRR).':
        'Sleep mode, stop the clocks of unused peripherals (PRR).',
    'Tính timer theo chu kỳ ngắt':
        'Calculating a timer from the interrupt period',
    'Hình 4 – Trang Timer1':
        'Figure 4 – Timer1 page',
    'Bấm "Tính theo chu kỳ ngắt…", nhập chu kỳ mong muốn (ví dụ 1 ms hoặc 1 s). Công cụ chọn prescaler, chế độ CTC và giá trị OCR sao cho sai số nhỏ nhất.':
        'Press "Calculate from interrupt period…" and enter the wanted period (for example 1 ms or 1 s). The tool chooses the prescaler, the CTC mode and the OCR value with the smallest error.',
    'USART đồng bộ':
        'Synchronous USART',
    'Master: XCK (PD4) là output, tần số XCK = F_CPU / (2·(UBRR+1)).':
        'Master: XCK (PD4) is an output, XCK frequency = F_CPU / (2·(UBRR+1)).',
    'Slave: XCK là input, clock lấy từ master; XCK không được vượt F_CPU/4.':
        'Slave: XCK is an input and the clock comes from the master; XCK must not exceed F_CPU/4.',
    'Ở chế độ đồng bộ U2X tự tắt.':
        'In synchronous mode U2X is turned off automatically.',
    'Ví dụ xử lý dữ liệu master gửi xuống, đặt trong vòng lặp chính:':
        'Example that handles data sent by the master, placed in the main loop:',
    'if (twi_rx_done) {\n    twi_rx_done = 0;\n    /* twi_rx_buf[0 .. twi_rx_count-1] la du lieu vua nhan */\n    twi_tx_buf[0] = twi_rx_buf[0] + 1;   /* du lieu tra ve khi master doc */\n}':
        'if (twi_rx_done) {\n    twi_rx_done = 0;\n    /* twi_rx_buf[0 .. twi_rx_count-1] is the data just received */\n    twi_tx_buf[0] = twi_rx_buf[0] + 1;   /* data returned when the master reads */\n}',
    'Viết code của bạn (USER CODE)':
        'Writing your own code (USER CODE)',
    'Chỉ viết code vào giữa các cặp chú thích:':
        'Write code only between the comment pairs:',
    'Mỗi lần Lưu, công cụ sinh lại file nhưng giữ nguyên code trong các khối USER CODE.':
        'Every time you Save, the tool regenerates the files but keeps the code inside the USER CODE blocks.',
    'Code trong một hàm ngắt đi theo hàm ngắt đó, kể cả khi đổi kiểu đầu ra (ví dụ từ main.c sang timer.c rồi sang .ino).':
        'Code inside an interrupt handler follows that handler, even if you change the output type (for example from main.c to timer.c and then to .ino).',
    'Nếu bạn tắt một ngắt đang có code, code đó được giữ lại trong khối USER CODE 4 dưới dạng #if 0 … #endif để không mất.':
        'If you turn off an interrupt that has code, the code is kept in the USER CODE 4 block as #if 0 … #endif so it is not lost.',
    'File sinh cũ không còn dùng (ví dụ main.c sau khi chuyển sang .ino) được chuyển vào thư mục _old/.':
        'Old generated files that are no longer used (for example main.c after switching to .ino) are moved to the _old/ folder.',
    'Code viết ngoài các khối USER CODE sẽ bị ghi đè.':
        'Code written outside the USER CODE blocks will be overwritten.',
    'Khối':
        'Block',
    'Vị trí':
        'Location',
    'Đầu file':
        'Top of the file',
    'Trước main() / setup(): hàm của bạn':
        'Before main() / setup(): your functions',
    'Đầu main() / setup(), trước khi khởi tạo':
        'Start of main() / setup(), before the initialisation',
    'Sau khi khởi tạo và sei()':
        'After the initialisation and sei()',
    'Trong while(1) hoặc loop()':
        'Inside while(1) or loop()',
    'Tên vector (ví dụ TIMER1_COMPA_vect)':
        'Vector name (for example TIMER1_COMPA_vect)',
    'Trong hàm ngắt tương ứng':
        'Inside the matching interrupt handler',
    'Cuối file':
        'End of the file',
    'Build, nạp chip, ghi fuse':
        'Build, program the chip, write the fuses',
    'Kiểu AVR-GCC':
        'AVR-GCC project type',
    'Build (F7): lưu project rồi chạy avr-gcc, tạo build\\main.hex. Kết quả ở tab Output.':
        'Build (F7): saves the project and runs avr-gcc, creating build\\main.hex. The result is shown in the Output tab.',
    'Nạp flash (F8): build rồi gọi avrdude với Mạch nạp và Cổng đã chọn.':
        'Flash (F8): builds and then calls avrdude with the Programmer and Port you chose.',
    'Có thể build ngoài công cụ bằng lệnh make trong thư mục project, hoặc thêm các file .c vào Microchip Studio.':
        'You can also build outside the tool with the make command in the project folder, or add the .c files to Microchip Studio.',
    'Kiểu Arduino':
        'Arduino project type',
    'Build (F7): arduino-cli compile với board đã chọn.':
        'Build (F7): arduino-cli compile with the selected board.',
    'Nạp (F8): Mạch nạp = "Arduino bootloader" thì nạp qua cổng COM (bắt buộc nhập Cổng, ví dụ COM3). Chọn USBasp, Arduino as ISP… thì nạp qua mạch nạp (ATtiny85 luôn dùng cách này).':
        'Upload (F8): if Programmer = "Arduino bootloader" the upload goes through the COM port (you must enter the Port, for example COM3). If you choose USBasp, Arduino as ISP… the upload goes through the programmer (the ATtiny85 always uses this way).',
    'Thư mục project chính là thư mục sketch, mở được bằng Arduino IDE.':
        'The project folder is the sketch folder and can be opened with the Arduino IDE.',
    'Mạch nạp hỗ trợ':
        'Supported programmers',
    'Bấm Ghi fuse. Công cụ hiện giá trị Low/High/Ext và F_CPU sau khi ghi, hỏi xác nhận rồi mới chạy avrdude. Lệnh avrdude cũng có sẵn ở tab Fuse để chạy tay.':
        'Press Write fuses. The tool shows the Low/High/Ext values and the F_CPU after writing, asks for confirmation and only then runs avrdude. The avrdude command is also in the Fuse tab if you want to run it by hand.',
    'Chip ATtiny85/ATmega328P mới xuất xưởng chạy RC 8 MHz chia 8 = 1 MHz. Nếu bạn chọn thạch anh ngoài, chỉ ghi fuse khi thạch anh đã được gắn, nếu không chip sẽ không chạy cho tới khi có clock.':
        'A new ATtiny85/ATmega328P runs on the 8 MHz RC divided by 8 = 1 MHz. If you choose an external crystal, write the fuses only after the crystal is fitted; otherwise the chip will not run until it gets a clock.',
    'Dùng với Arduino – lưu ý':
        'Notes for using it with Arduino',
    'Hình 5 – Tab Cảnh báo khi dùng kiểu Arduino':
        'Figure 5 – Warnings tab with the Arduino project type',
    'Timer0 phục vụ millis() và delay(). Không bật ngắt tràn Timer0: sketch sẽ lỗi biên dịch vì trùng ISR với core.':
        'Timer0 drives millis() and delay(). Do not enable the Timer0 overflow interrupt: the sketch will fail to compile because the ISR clashes with the core.',
    'Không dùng Serial cùng lúc với USART do công cụ sinh; không dùng Wire cùng lúc với TWI.':
        'Do not use Serial together with the USART generated by the tool; do not use Wire together with the TWI.',
    'Không dùng bộ chia CLKPR lúc chạy: millis(), delay() và Serial sẽ sai.':
        'Do not use the run-time CLKPR prescaler: millis(), delay() and Serial would be wrong.',
    'Cấu hình lại Timer1/Timer2 làm analogWrite() trên các chân đó không đúng.':
        'Reconfiguring Timer1/Timer2 makes analogWrite() on those pins wrong.',
    'Clock trong công cụ phải khớp với board; nếu lệch, khi biên dịch có dòng #warning. Dùng nút "Đặt clock theo board".':
        'The clock in the tool must match the board; if not, the compile shows a #warning line. Use the "Set clock from board" button.',
    'Mô tả':
        'Description',
    '<Tên>.avrw':
        '<Name>.avrw',
    'Cấu hình (JSON). Mở lại bằng nút Mở.':
        'Configuration (JSON). Open it again with the Open button.',
    'Kiểu AVR-GCC.':
        'AVR-GCC project type.',
    '<Tên>.ino':
        '<Name>.ino',
    'Kiểu Arduino.':
        'Arduino project type.',
    'Khi tách file: label chân và include chung.':
        'When files are split: pin labels and shared includes.',
    'Khi tách file: mỗi ngoại vi một cặp.':
        'When files are split: one pair per peripheral.',
    'File sinh cũ không còn dùng.':
        'Old generated files that are no longer used.',
    'Xử lý sự cố':
        'Troubleshooting',
    'Hiện tượng':
        'Symptom',
    'Cách xử lý':
        'What to do',
    '"Không tìm thấy avr-gcc / avrdude"':
        '"avr-gcc / avrdude not found"',
    'Cài Arduino IDE hoặc Microchip Studio, hoặc thêm thư mục bin vào PATH.':
        'Install the Arduino IDE or Microchip Studio, or add the bin folder to PATH.',
    '"Không tìm thấy arduino-cli"':
        '"arduino-cli not found"',
    'Cài Arduino CLI hoặc Arduino IDE 2.':
        'Install Arduino CLI or Arduino IDE 2.',
    'avrdude báo "cannot set sck period" / "target doesn\'t answer"':
        'avrdude says "cannot set sck period" / "target doesn\'t answer"',
    'Kiểm tra dây ISP, nguồn cho chip, và chip có clock (fuse thạch anh nhưng không gắn thạch anh).':
        'Check the ISP wiring, the power to the chip, and that the chip has a clock (crystal fuse set but no crystal fitted).',
    'Chân hiện màu đỏ':
        'A pin is red',
    'Hai chức năng dùng chung một chân; xem tab Cảnh báo để biết chân nào.':
        'Two functions share one pin; look at the Warnings tab to see which pin.',
    'Build Arduino lỗi "multiple definition of __vector_16"':
        'Arduino build fails with "multiple definition of __vector_16"',
    'Tắt ngắt tràn Timer0 (core Arduino đã dùng).':
        'Turn off the Timer0 overflow interrupt (the Arduino core already uses it).',
    'Code mất sau khi lưu':
        'Code lost after saving',
    'Chỉ code trong khối USER CODE được giữ. Xem khối USER CODE 4 (#if 0) và thư mục _old\\.':
        'Only code inside the USER CODE blocks is kept. Look at the USER CODE 4 block (#if 0) and at the _old\\ folder.',
    'Kiểm thử':
        'Testing',
    'Chạy python tests\\regress.py 150 12: sinh 150 cấu hình ngẫu nhiên mỗi chip, biên dịch kiểu 1 file và tách file bằng avr-gcc -Wall -Wextra -Werror; thêm 12 cấu hình mỗi chip xuất .ino biên dịch bằng arduino-cli.':
        'Run python tests\\regress.py 150 12: generates 150 random configurations per chip and compiles them as one file and as split files with avr-gcc -Wall -Wextra -Werror; plus 12 configurations per chip exported as .ino and compiled with arduino-cli.',
    'Chạy python tools\\guide_examples.py: biên dịch toàn bộ ví dụ trong hướng dẫn này (kiểu AVR-GCC và Arduino). Sinh lại tài liệu: python tools\\make_guide.py.':
        'Run python tools\\guide_examples.py: compiles all the examples of this guide (AVR-GCC and Arduino project types). Regenerate the documents with: python tools\\make_guide.py.',
    'Hướng dẫn sử dụng AVR CodeWizard':
        'AVR CodeWizard User Guide',
    'Công cụ sinh code cho ATmega328P và ATtiny85 – AVR-GCC và Arduino':
        'Code generator for the ATmega328P and ATtiny85 – AVR-GCC and Arduino',
    'Mục lục':
        'Contents',
    'Mở bằng Word: nếu chưa thấy mục lục, nhấp chuột phải vào đây → Update Field.':
        'Open it in Word: if the table of contents is not shown, right-click here → Update Field.',
    'xem bản Word':
        'see the Word version',
    'Mẹo':
        'Tip\n',
    'NUT':
        'BUTTON',
    '/* USER CODE BEGIN WHILE */\nif (NUT_READ() == 0)\n    LED_HIGH();\nelse\n    LED_LOW();\n/* USER CODE END WHILE */':
        '/* USER CODE BEGIN WHILE */\nif (BUTTON_READ() == 0)\n    LED_HIGH();\nelse\n    LED_LOW();\n/* USER CODE END WHILE */',
}

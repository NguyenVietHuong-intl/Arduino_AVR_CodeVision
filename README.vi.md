# AVR CodeWizard (Tiếng Việt)

**Công cụ sinh code cho ATmega328P và ATtiny85, làm việc giống CodeVisionAVR CodeWizard và STM32CubeMX.**
Bạn chọn chân, clock và ngoại vi trên giao diện; công cụ sinh code C ghi thẳng thanh ghi, tính fuse, rồi build và nạp chip.

[English](README.md) · [Hướng dẫn sử dụng (.docx)](HUONG_DAN_SU_DUNG.docx) · [(.txt)](HUONG_DAN_SU_DUNG.txt) · [Nhật ký thay đổi](CHANGELOG.md)

![Màn hình chính](docs/img/vi/01_chip.png)

## Điểm mạnh so với Arduino và viết tay
- **Thấy được thanh ghi:** mỗi lựa chọn trên giao diện thành một dòng thanh ghi có chú thích bit; hợp để học thanh ghi.
- **Tính sẵn:** UBRR (kèm sai số baud), giá trị timer theo chu kỳ ngắt, tần số PWM, TWBR, bộ chia ADC, 3 byte fuse.
- **Báo lỗi sớm:** chân bị dùng trùng tô đỏ; tab Cảnh báo nêu fuse nguy hiểm, sai số baud, xung đột với core Arduino.
- **Nhỏ và nhanh:** đo thật, Blink chiếm 214 byte flash so với 924 byte của Blink Arduino (board Uno); `LED_HIGH()` chỉ là một lệnh `sbi`.
- **Không mất code khi đổi cấu hình:** code viết giữa `USER CODE BEGIN/END` được giữ lại.

## Ba kiểu đầu ra
- **AVR-GCC:** `main.c` + `Makefile` (Microchip Studio hoặc avr-gcc).
- **Arduino:** sketch `.ino` (khởi tạo trong `setup()`, code của bạn trong `loop()`), chọn được board Uno / Nano / Pro Mini / ATtiny85.
- **Tách file:** mỗi ngoại vi một cặp `.c/.h` (`timer.c`, `usart.c`, `i2c.c`, `adc.c`…), dùng được với cả hai kiểu trên.

## Cài đặt nhanh
```bat
pip install -r requirements.txt
python main.py          :: hoặc run_app.bat
build_exe.bat           :: tuỳ chọn: tạo dist\AVRCodeWizard\AVRCodeWizard.exe
```
Để build và nạp chỉ cần cài **Arduino IDE** (bản 2.x thì cài thêm "Arduino AVR Boards" trong Boards Manager); công cụ tự tìm
avr-gcc, avrdude và arduino-cli. Microchip Studio có avr-gcc nhưng **không** có avrdude. Sketch `.ino` cho ATtiny85 cần thêm board "attiny".
Giao diện có hai ngôn ngữ (Tiếng Việt / English), đổi ở thanh công cụ.

## Kiểm thử
```bat
python tests\regress.py 150 12        :: biên dịch cấu hình ngẫu nhiên (avr-gcc -Werror và arduino-cli)
python tests\i18n_check.py 40         :: giao diện English không còn chữ tiếng Việt
python tools\guide_examples.py        :: biên dịch các ví dụ trong hướng dẫn (thêm --lang en cho bản tiếng Anh)
python tools\make_guide.py            :: sinh lại hướng dẫn (docx + txt, hai ngôn ngữ)
```

## Hạn chế
Đã kiểm tra bằng cách biên dịch (avr-gcc, arduino-cli), **chưa chạy thử trên mạch thật**. Chưa có: dead-time Timer1 của ATtiny85,
USI làm I2C slave. Datasheet nguồn (Atmel-7810, Atmel-2586) không kèm trong repo, hãy tải từ Microchip.

## Giấy phép

MIT, xem [LICENSE](LICENSE). Code do công cụ sinh ra thuộc về bạn.

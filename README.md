# AVR CodeWizard

**A code generator for the ATmega328P and the ATtiny85, in the spirit of CodeVisionAVR CodeWizard and STM32CubeMX.**
Choose pins, clock and peripherals in a window; the tool writes C code that sets the registers directly, calculates
the fuses, and can build and program the chip.

[Tiếng Việt](README.vi.md) · [User guide (English, .docx)](USER_GUIDE_EN.docx) · [User guide (English, .txt)](USER_GUIDE_EN.txt) ·
[Hướng dẫn sử dụng (.docx)](HUONG_DAN_SU_DUNG.docx) · [Changelog](CHANGELOG.md)

![Main window](docs/img/en/01_chip.png)

## Why

| | Arduino | By hand from the datasheet | AVR CodeWizard |
|---|---|---|---|
| See the registers | no, hidden in the core | yes, but every bit is looked up by hand | yes: every option becomes a commented register line |
| UBRR, OCR, TWBR, ADC prescaler, fuses | automatic but invisible | calculated by hand | automatic, result and error are printed |
| Pin used by two functions | not reported | not reported | pin turns red + warning |
| Code size / speed | larger, slower | smallest, fastest | as small and fast as hand-written |
| Changing the configuration later | edit the code | edit many places | change it in the window; your own code is kept |

Measured with avr-gcc on an ATmega328P (`-Os`): the Blink program takes **214 bytes** of flash, the Arduino IDE Blink
(Uno board) takes **924 bytes**. `LED_HIGH()` compiles to one instruction (`sbi 0x05, 5`); `digitalWrite()` is a
66-instruction function.

## Features

- **Chips and packages:** ATmega328P (PDIP-28, TQFP-32) and ATtiny85 (PDIP-8 / SOIC-8). Click a pin on the chip picture
  to choose GPIO or an alternate function (TXD, XCK, OC1A, ADC3, SDA, INT0…). Pin clashes turn red.
- **Clock and fuses:** clock source (internal RC, PLL 16 MHz, crystals, 32.768 kHz, external clock), CKDIV8, CLKPR, CKOUT,
  BOD, EESAVE, WDTON, SPIEN, RSTDISBL, DWEN, boot size, BOOTRST, SELFPRGEN → Low/High/Extended fuse bytes and the
  `avrdude` command. Dangerous fuses (RSTDISBL, DWEN, SPIEN off) are flagged and need confirmation.
- **Peripherals:** GPIO with labels (`LED_HIGH()`, `LED_LOW()`, `LED_TOGGLE()`, `LED_READ()`), INT0/INT1/pin-change,
  Timer0/1/2 (all WGM modes, PWM, input capture, async Timer2, ATtiny85 Timer1 with PLL, "calculate from interrupt
  period" button), USART (asynchronous and **synchronous master/slave** via XCK, baud with error, RX ring buffer,
  `printf()` over USART), SPI, TWI/I2C **master and slave**, USI (SPI and I2C master on the ATtiny85), ADC, analog
  comparator, watchdog, sleep modes and PRR.
- **Three kinds of output** (Chip & Clock page → *Code output*):
  - **AVR-GCC:** `main.c` + `Makefile` (Microchip Studio or plain avr-gcc).
  - **Arduino:** an `.ino` sketch (init in `setup()`, your code in `loop()`), with a board list (Uno, Nano, Pro Mini,
    ATtiny85 with the *attiny* core) and a "set clock from board" button.
  - **Split files:** one `.c/.h` pair per peripheral (`timer.c`, `usart.c`, `i2c.c`, `adc.c`…); works with both of the above.
- **Your code is kept:** code written between `USER CODE BEGIN/END` markers survives regeneration, also when you change the
  output type (code inside an interrupt handler follows that handler to its new file). Files that are no longer part
  of the output are moved to `_old/` instead of being deleted.
- **Build, flash, fuses** from the tool: avr-gcc + avrdude for AVR-GCC projects, arduino-cli for sketches.
  Programmers: USBasp, Arduino bootloader, Arduino as ISP, AVRISP, STK500v2, USBtinyISP, Atmel-ICE, PICkit 4.
- **Two languages:** Vietnamese and English user interface (switch in the toolbar, the open project is kept).
- **Warnings** for things that would otherwise fail silently: baud error > 2 %, ADC clock out of range, TWI addresses in
  the reserved range, Arduino core conflicts (Timer0, Serial, Wire, CLKPR, board clock mismatch)…

## What the generated code looks like

Helper functions are short and readable; every register is written with all 8 bits and the datasheet names, with a comment that states the calculated result (baud, timer period, PWM frequency…). For example, the USART helpers:

```c
/* Send one byte (blocking) */
void usart_putc(char c)
{
    while (!(UCSR0A & (1<<UDRE0)));
    UDR0 = c;
}

/* Number of received bytes waiting in the buffer */
unsigned char usart_available(void)
{
    return rx_counter;
}
```

The compiler folds these expressions into constants, so the long form costs nothing. The user guide explains, for every
example, which registers are behind each helper function.

## Quick start

Requirements: Windows, Python 3.10+ for running from source (not needed for the exe).

```bat
pip install -r requirements.txt
python main.py            :: or run_app.bat
build_exe.bat             :: optional: build dist\AVRCodeWizard\AVRCodeWizard.exe
```

To build and program you need **avr-gcc** and **avrdude**. The easiest way is to install the **Arduino IDE** (1.8.x, or 2.x
plus *Arduino AVR Boards* from the Boards Manager); the tool finds them by itself, no PATH changes needed. Sketch
(.ino) projects use `arduino-cli`, which is bundled with Arduino IDE 2 or can be installed separately. Microchip Studio
provides avr-gcc but **not** avrdude. For `.ino` projects on the ATtiny85 also install the *attiny* board package.

1. Pick the chip and package, set the project name and the code output.
2. Click pins, switch on the peripherals you need, look at the **Warnings** tab.
3. **Save** (`<Folder>/<Name>/<Name>.avrw` + code files), write your code in the `USER CODE` blocks.
4. **Build** (F7), **Flash** (F8). Write the fuses once when you change the clock.

## For Arduino users

The user guide has a pin map (D0–D13, A0–A5 → port pins), a table "Arduino command → what to click → what to type",
and nine worked examples (Blink, push button, Serial, `analogRead`, `analogWrite`, `attachInterrupt`, `millis()`, I2C scan,
ATtiny85) each followed by the registers behind it. All the example code is compiled with both avr-gcc and arduino-cli.

| Arduino | AVR CodeWizard |
|---|---|
| `pinMode(13, OUTPUT)` | click pin PB5 → *GPIO Output*, label `LED` |
| `digitalWrite(13, HIGH)` | `LED_HIGH();` |
| `analogRead(A0)` | click PC0 → *ADC0*; `read_adc(0)` |
| `analogWrite(11, x)` | click PB3 → *OC2A*; `OCR2A = x;` |
| `Serial.begin(9600)` | USART0 page: Rx, Tx, baud 9600 |
| `attachInterrupt(0, f, FALLING)` | click PD2 → *INT0*; body of `ISR(INT0_vect)` |

## Tests

```bat
python tests\regress.py 150 12
python tests\i18n_check.py 40
python tools\guide_examples.py
python tools\guide_examples.py --lang en
```

- `regress.py` generates random configurations (150 per chip, plus the defaults), exports each as one file and as split
  files, and compiles them with `avr-gcc -Wall -Wextra -Werror`; 12 configurations per chip are also exported as `.ino`
  sketches and compiled with `arduino-cli` for the Uno, Nano, Pro Mini and ATtiny85 boards. It also checks that USER CODE
  survives regeneration across *one file → split files → .ino*.
- `i18n_check.py` builds the window in English for random configurations and fails if any visible text, warning, fuse
  report or generated comment is still Vietnamese.
- `guide_examples.py` compiles every example printed in the user guide (both project types, both languages).

## Project layout

```
main.py                 application entry point
app/devices.py          chip data from the datasheets (pins, alternate functions, vectors, clock/fuse tables, boards)
app/model.py            configuration, fuse/clock/timer/baud maths, pin claims, warnings
app/codegen.py          code generator (AVR-GCC / Arduino, one file / split), USER CODE merge, Makefile, fuse report
app/pages.py            configuration pages (declarative form specs)
app/chip_view.py        clickable chip drawing (PDIP / TQFP)
app/main_window.py      main window, save/load, build/flash/fuse, language switch
app/toolchain.py        finds avr-gcc / avrdude / arduino-cli and builds the command lines
app/i18n.py             Vietnamese → English text table
tests/                  random-configuration compile test, English UI check
tools/                  user-guide generator (Word + text, both languages), example compiler
docs/img/{vi,en}/       screenshots used by the guide and this README
```

## Limitations

- Tested by compiling (avr-gcc and arduino-cli) and by simulation of the file merge logic; **not tested on real hardware yet**.
- Not implemented: ATtiny85 Timer1 dead-time generator, USI as a slave on I2C, other AVR chips.
- Windows is the tested platform (paths of Arduino15, Program Files). The code is portable Python/PySide6, but tool discovery on
  Linux/macOS has not been tried.
- The Atmel/Microchip datasheets the data comes from (Atmel-7810 for the ATmega328P, Atmel-2586 for the ATtiny25/45/85)
  are **not** included in this repository; download them from Microchip.

## Acknowledgements

Chip data from the Atmel/Microchip datasheets listed above. Generated code uses avr-libc. Board definitions follow the
Arduino AVR core and the ATtiny core by David A. Mellis.

## License

MIT, see [LICENSE](LICENSE). The tool uses PySide6 (LGPL) and, for the exe, PyInstaller; the generated code is yours.

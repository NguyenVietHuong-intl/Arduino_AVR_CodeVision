"""Locate avr-gcc / avrdude (PATH, Arduino IDE, Microchip Studio) and build command lines."""

from __future__ import annotations

import glob
import os
import shutil

from .devices import DEVICES
from .model import f_cpu, fuses

PROGRAMMERS = [
    ("usbasp", "USBasp"),
    ("arduino", "Arduino bootloader (Uno/Nano)"),
    ("stk500v1", "Arduino as ISP (stk500v1, 19200)"),
    ("avrisp", "AVRISP"),
    ("stk500v2", "STK500v2 / AVRISP mkII clone"),
    ("usbtiny", "USBtinyISP"),
    ("atmelice_isp", "Atmel-ICE (ISP)"),
    ("pickit4_isp", "PICkit 4 (ISP)"),
]


def _candidates(exe: str) -> list[str]:
    la = os.environ.get("LOCALAPPDATA", "")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    sub = "avr-gcc" if exe.startswith("avr-") else "avrdude"
    pats = [
        os.path.join(la, "Arduino15", "packages", "arduino", "tools", sub, "*", "bin", exe + ".exe"),
        os.path.join(os.path.expanduser("~"), "AppData", "Local", "Arduino15", "packages", "arduino", "tools",
                     sub, "*", "bin", exe + ".exe"),
        os.path.join(pf86, "Arduino", "hardware", "tools", "avr", "bin", exe + ".exe"),
        os.path.join(pf, "Arduino", "hardware", "tools", "avr", "bin", exe + ".exe"),
        os.path.join(pf86, "Atmel", "Studio", "7.0", "toolchain", "avr8", "avr8-gnu-toolchain", "bin", exe + ".exe"),
        os.path.join(pf86, "Microchip", "*", "toolchain", "avr8", "avr8-gnu-toolchain", "bin", exe + ".exe"),
    ]
    out: list[str] = []
    for p in pats:
        out += sorted(glob.glob(p), reverse=True)
    return out


def find_tool(exe: str) -> str | None:
    p = shutil.which(exe)
    if p:
        return p
    if exe == "arduino-cli":
        for c in (os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Arduino CLI", "arduino-cli.exe"),
                  os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Arduino IDE", "resources", "app",
                               "lib", "backend", "resources", "arduino-cli.exe"),
                  os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Arduino IDE", "resources", "app",
                               "lib", "backend", "resources", "arduino-cli.exe")):
            if os.path.isfile(c):
                return c
        return None
    c = _candidates(exe)
    return c[0] if c else None


def avrdude_conf(avrdude: str) -> str | None:
    """Arduino's avrdude needs -C <conf> next to it."""
    base = os.path.dirname(os.path.dirname(avrdude))
    for p in (os.path.join(base, "etc", "avrdude.conf"), os.path.join(os.path.dirname(avrdude), "avrdude.conf")):
        if os.path.isfile(p):
            return p
    return None


def build_commands(cfg: dict, srcs: list[str], outdir: str) -> list[list[str]] | str:
    gcc = find_tool("avr-gcc")
    if not gcc:
        return "Không tìm thấy avr-gcc (cài Arduino IDE hoặc Microchip Studio, hoặc thêm vào PATH)."
    bindir = os.path.dirname(gcc)
    objcopy = os.path.join(bindir, "avr-objcopy.exe" if os.name == "nt" else "avr-objcopy")
    size = os.path.join(bindir, "avr-size.exe" if os.name == "nt" else "avr-size")
    mmcu = DEVICES[cfg["device"]]["mmcu"]
    elf = os.path.join(outdir, "main.elf")
    hexf = os.path.join(outdir, "main.hex")
    return [
        [gcc, f"-mmcu={mmcu}", f"-DF_CPU={f_cpu(cfg)}UL", "-Os", "-std=gnu99", "-Wall",
         "-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections",
         "-I", os.path.dirname(srcs[0]), "-o", elf, *srcs],
        [objcopy, "-O", "ihex", "-R", ".eeprom", elf, hexf],
        [size, elf],
    ]


def avrdude_base(cfg: dict, programmer: str, port: str, baud: str = "") -> list[str] | str:
    dude = find_tool("avrdude")
    if not dude:
        return "Không tìm thấy avrdude (cài Arduino IDE hoặc thêm avrdude vào PATH)."
    cmd = [dude]
    conf = avrdude_conf(dude)
    if conf:
        cmd += ["-C", conf]
    cmd += ["-c", programmer, "-p", DEVICES[cfg["device"]]["avrdude"]]
    if port:
        cmd += ["-P", port]
    if baud:
        cmd += ["-b", baud]
    return cmd


def flash_command(cfg: dict, programmer: str, port: str, hexfile: str, baud: str = "") -> list[str] | str:
    base = avrdude_base(cfg, programmer, port, baud)
    if isinstance(base, str):
        return base
    return base + ["-U", f"flash:w:{hexfile}:i"]


def fuse_command(cfg: dict, programmer: str, port: str, baud: str = "") -> list[str] | str:
    base = avrdude_base(cfg, programmer, port, baud)
    if isinstance(base, str):
        return base
    fz = fuses(cfg)
    return base + ["-U", f"lfuse:w:0x{fz['low']:02X}:m", "-U", f"hfuse:w:0x{fz['high']:02X}:m",
                   "-U", f"efuse:w:0x{fz['ext']:02X}:m"]


# ---------------------------------------------------------------- Arduino (arduino-cli)
ARDUINO_PROGRAMMERS = {
    "usbasp": "usbasp", "stk500v1": "arduinoasisp", "usbtiny": "usbtinyisp", "avrisp": "avrisp",
    "stk500v2": "avrispmkii", "atmelice_isp": "atmel_ice",
}


def arduino_compile(cfg: dict, sketchdir: str, outdir: str) -> list[str] | str:
    cli = find_tool("arduino-cli")
    if not cli:
        return "Không tìm thấy arduino-cli (cài Arduino CLI hoặc Arduino IDE 2)."
    return [cli, "compile", "--fqbn", cfg["output"]["fqbn"], "--output-dir", outdir, sketchdir]


def arduino_upload(cfg: dict, sketchdir: str, outdir: str, programmer: str, port: str) -> list[str] | str:
    cli = find_tool("arduino-cli")
    if not cli:
        return "Không tìm thấy arduino-cli (cài Arduino CLI hoặc Arduino IDE 2)."
    cmd = [cli, "upload", "--fqbn", cfg["output"]["fqbn"], "--input-dir", outdir]
    if programmer == "arduino":
        if not port:
            return "Nạp qua bootloader Arduino cần cổng COM (vd COM3)."
    else:
        cmd += ["--programmer", ARDUINO_PROGRAMMERS.get(programmer, programmer)]
    if port:
        cmd += ["-p", port]
    return cmd + [sketchdir]

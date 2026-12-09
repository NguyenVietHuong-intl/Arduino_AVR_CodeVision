"""Regression: generate many random configurations and compile them with avr-gcc.

    python tests/regress.py [count]
"""

from __future__ import annotations

import os
import random
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.codegen import generate_files, generate_main, merge_project, merge_user_code, fuse_report, makefile  # noqa: E402
from app.devices import ARDUINO_BOARDS  # noqa: E402
from app.devices import DEVICES, WGM_8BIT, WGM_T1  # noqa: E402
from app.model import default_config, warnings, SPI_DIVS  # noqa: E402
from app.toolchain import find_tool  # noqa: E402


def rand_cfg(rng: random.Random, device: str) -> dict:
    c = default_config(device)
    dev = DEVICES[device]
    mega = dev["family"] == "mega"
    c["compact"] = rng.random() < 0.5
    c["clock"]["source"] = rng.choice([k for k, _t, _h in dev["clocks"]])
    c["clock"]["hz"] = rng.choice([1_000_000, 4_000_000, 8_000_000, 12_000_000, 16_000_000, 20_000_000])
    c["clock"]["ckdiv8"] = rng.random() < 0.3
    c["clock"]["clkpr"] = rng.choice([0, 0, 1, 2, 4, 8, 256])
    for p, pc in c["pins"].items():
        pc["mode"] = rng.choice(["in", "in_pu", "out0", "out1"])
        pc["pcint"] = rng.random() < 0.2
        pc["label"] = rng.choice(["", "", f"LBL_{p}"])
    c["exti"] = {"int0": rng.random() < .5, "int0_sense": rng.randint(0, 3),
                 "int1": rng.random() < .5, "int1_sense": rng.randint(0, 3)}
    c["t0"].update(cs=rng.randint(0, 7), wgm=rng.choice(WGM_8BIT)[0], coma=rng.randint(0, 3), comb=rng.randint(0, 3),
                   ocra=rng.randint(0, 255), ocrb=rng.randint(0, 255), tcnt=rng.randint(0, 255),
                   ovf=rng.random() < .5, compa=rng.random() < .5, compb=rng.random() < .5)
    if mega:
        c["t1"].update(cs=rng.randint(0, 7), wgm=rng.choice(WGM_T1)[0], coma=rng.randint(0, 3),
                       comb=rng.randint(0, 3), ocra=rng.randint(0, 65535), ocrb=rng.randint(0, 65535),
                       icr=rng.randint(0, 65535), tcnt=rng.randint(0, 65535), icnc=rng.random() < .5,
                       ices=rng.random() < .5, ovf=rng.random() < .5, compa=rng.random() < .5,
                       compb=rng.random() < .5, capt=rng.random() < .5)
        c["t2"].update(cs=rng.randint(0, 7), wgm=rng.choice(WGM_8BIT)[0], coma=rng.randint(0, 3),
                       comb=rng.randint(0, 3), ocra=rng.randint(0, 255), ocrb=rng.randint(0, 255),
                       tcnt=rng.randint(0, 255), async_=False)
        c["t2"]["async"] = rng.random() < .2
        c["t2"].pop("async_", None)
        c["t2"].update(ovf=rng.random() < .5, compa=rng.random() < .5, compb=rng.random() < .5)
        c["usart"].update(mode=rng.choice(["async", "async", "sync_master", "sync_slave"]),
                          ucpol=rng.random() < .5,
                          rx=rng.random() < .6, tx=rng.random() < .6, baud=rng.choice([2400, 9600, 57600, 115200]),
                          u2x=rng.random() < .5, bits=rng.choice([5, 6, 7, 8, 9]), parity=rng.choice([0, 2, 3]),
                          stop=rng.choice([1, 2]), rxie=rng.random() < .5, txie=rng.random() < .3,
                          udrie=rng.random() < .2, rxbuf=rng.choice([8, 16, 32, 64, 128]),
                          printf=rng.random() < .5)
        c["spi"].update(en=rng.random() < .5, master=rng.random() < .5, div=rng.choice(list(SPI_DIVS)),
                        mode=rng.randint(0, 3), lsb=rng.random() < .5, ie=rng.random() < .4)
        c["twi"].update(role=rng.choice(["master", "slave"]), addr=rng.randint(0, 0x7F),
                        gc=rng.random() < .5, bufsize=rng.choice([4, 8, 16, 32, 64]),
                        en=rng.random() < .5, hz=rng.choice([10_000, 100_000, 400_000]), pullup=rng.random() < .5)
    else:
        c["t1"].update(clk=rng.choice(["sync", "pck64", "pck32"]), cs=rng.randint(0, 15),
                       mode=rng.choice(["normal", "ctc", "pwm"]), coma=rng.randint(0, 3), comb=rng.randint(0, 3),
                       ocra=rng.randint(0, 255), ocrb=rng.randint(0, 255), ocrc=rng.randint(0, 255),
                       tcnt=rng.randint(0, 255), ovf=rng.random() < .5, compa=rng.random() < .5,
                       compb=rng.random() < .5)
        c["usi"].update(mode=rng.choice(["off", "spi_master", "spi_slave", "i2c_master"]),
                        spi_mode=rng.randint(0, 1), i2c_hz=rng.choice([100_000, 400_000]), ovfie=rng.random() < .5)
    chans = list(dev["adc_pins"]) + [v for v, _t in dev["adc_extra"]]
    c["adc"].update(en=rng.random() < .6, ref=rng.choice(dev["adc_ref"])[0], presc=rng.choice([0, 2, 16, 128]),
                    adlar=rng.random() < .5, channels=rng.sample(list(dev["adc_pins"]), rng.randint(0, 3)),
                    auto=rng.random() < .4, trig=rng.choice(dev["adc_trig"])[0], ie=rng.random() < .5,
                    didr=rng.random() < .7)
    c["ac"].update(en=rng.random() < .5, pos=rng.choice(["ain0", "bg"]), neg=rng.choice([-1, 0, 1, 2]),
                   mode=rng.choice([0, 2, 3]), ie=rng.random() < .5, icp=rng.random() < .3, didr=rng.random() < .5)
    _ = chans
    c["wdt"].update(mode=rng.choice(["off", "int", "reset", "intreset"]), to=rng.randint(0, 9))
    c["power"].update(sleep=rng.choice([k for k, _t in dev["sleep"]]), prr=rng.random() < .5)
    for k in ("eesave", "wdton", "rstdisbl", "dwen"):
        c["fuse"][k] = rng.random() < .2
    c["fuse"]["bod"] = rng.choice(dev["bod"])[0]
    return c


def write_files(files: dict[str, str], folder: str) -> None:
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        p = os.path.join(folder, f)
        if os.path.isfile(p):
            os.remove(p)
    for name, text in files.items():
        with open(os.path.join(folder, name), "w", encoding="ascii", newline="\n") as f:
            f.write(text)


def compile_gcc(gcc: str, mmcu: str, files: dict[str, str], workdir: str) -> tuple[bool, str]:
    write_files(files, workdir)
    srcs = [os.path.join(workdir, n) for n in files if n.endswith(".c")]
    r = subprocess.run([gcc, f"-mmcu={mmcu}", "-Os", "-std=gnu99", "-Wall", "-Wextra", "-Werror",
                        "-Wno-unused-function", "-I", workdir, "-o", os.path.join(workdir, "main.elf"), *srcs],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def compile_ino(cli: str, fqbn: str, files: dict[str, str], sketchdir: str, cache: str) -> tuple[bool, str]:
    write_files(files, sketchdir)
    r = subprocess.run([cli, "compile", "--fqbn", fqbn, "--build-path", cache, "--warnings", "default",
                        sketchdir], capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def arduino_safe(c: dict, rng: random.Random) -> dict:
    """The only hard conflict with the Arduino core: Timer0 overflow ISR (millis)."""
    c["output"]["target"] = "arduino"
    c["output"]["fqbn"] = rng.choice(ARDUINO_BOARDS[c["device"]])[0]
    c["t0"]["ovf"] = False
    return c


def report(tag: str, ok: bool, log: str, files: dict[str, str]) -> bool:
    if ok:
        return True
    print(f"FAIL {tag}\n{log[-3000:]}")
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fail_" + re.sub(r"\W", "_", tag))
    write_files(files, d)
    return False


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    n_ino = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    gcc = find_tool("avr-gcc")
    if not gcc:
        print("avr-gcc not found")
        return 2
    rng = random.Random(1234)
    fails = 0
    with tempfile.TemporaryDirectory() as td:
        # ---- AVR-GCC: one file and split files
        for device in DEVICES:
            mmcu = DEVICES[device]["mmcu"]
            cfgs = [default_config(device)] + [rand_cfg(rng, device) for _ in range(n)]
            for i, c in enumerate(cfgs):
                for split in (False, True):
                    c["output"]["split"] = split
                    files = generate_files(c)
                    warnings(c)
                    fuse_report(c)
                    makefile(c)
                    ok, log = compile_gcc(gcc, mmcu, files, os.path.join(td, "gcc"))
                    if not report(f"{device}_{i}_{'split' if split else 'single'}", ok, log, files):
                        fails += 1
                        if fails > 3:
                            return 1
            print(f"{device}: {len(cfgs)} configs x (1 file + split) OK with avr-gcc"
                  if not fails else f"{device}: failures")

        # ---- Arduino sketch (.ino), compiled by arduino-cli
        cli = find_tool("arduino-cli")
        if not cli:
            print("arduino-cli not found: .ino not compiled")
        else:
            for device in DEVICES:
                cfgs = [arduino_safe(default_config(device), rng)] + \
                       [arduino_safe(rand_cfg(rng, device), rng) for _ in range(n_ino)]
                cnt = 0
                for i, c in enumerate(cfgs):
                    for split in (False, True):
                        c["output"]["split"] = split
                        c["project"]["name"] = "sk"
                        files = generate_files(c)
                        ok, log = compile_ino(cli, c["output"]["fqbn"], files, os.path.join(td, "sk"),
                                              os.path.join(td, f"cache_{device}"))
                        if not report(f"ino_{device}_{i}_{split}", ok, log, files):
                            fails += 1
                            if fails > 3:
                                return 1
                        cnt += 1
                print(f"{device}: {cnt} Arduino sketches OK with arduino-cli" if not fails else f"{device}: failures")

    # ---- user code merge (single file)
    c = default_config("ATmega328P")
    c["t0"]["cs"] = 3
    c["t0"]["ovf"] = True
    a = generate_main(c).replace("/* USER CODE BEGIN WHILE */\n", "/* USER CODE BEGIN WHILE */\n        foo();\n")
    a = a.replace("/* USER CODE BEGIN TIMER0_OVF_vect */\n", "/* USER CODE BEGIN TIMER0_OVF_vect */\n    tick++;\n")
    c["t0"]["ovf"] = False
    b = merge_user_code(generate_main(c), a)
    assert "        foo();" in b and "tick++;" in b and "#if 0" in b, "merge"
    b2 = merge_user_code(generate_main(c), b)
    assert b2 == b, "merge idempotent"

    # ---- user code follows the code across 1 file -> split -> .ino
    c = default_config("ATmega328P")
    c["project"]["name"] = "demo"
    c["t0"].update(cs=3, compa=True)
    old = generate_files(c)
    t = old["main.c"].replace("/* USER CODE BEGIN TIMER0_COMPA_vect */\n",
                              "/* USER CODE BEGIN TIMER0_COMPA_vect */\n    ms++;\n")
    t = t.replace("/* USER CODE BEGIN 2 */\n", "/* USER CODE BEGIN 2 */\n    start();\n")
    old = {"main.c": t}
    c["output"]["split"] = True
    new = merge_project(generate_files(c), old)
    assert "ms++;" in new["timer.c"] and "start();" in new["main.c"], "single -> split"
    c["output"].update(target="arduino", split=False)
    new2 = merge_project(generate_files(c), new)
    assert "ms++;" in new2["demo.ino"] and "start();" in new2["demo.ino"] and "#if 0" not in new2["demo.ino"], \
        "split -> ino"
    print("user-code merge OK")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

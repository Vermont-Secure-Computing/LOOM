"""Run the Chapter 8 file-source and generated arithmetic-program exercises."""

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def calculate(binary, width, tape, source=None):
    args = [binary, str(width), "32"]
    if source is not None:
        args.append(str(source))
    return subprocess.run(args, input=tape, text=True, capture_output=True, timeout=10)


def passed(result):
    if result.returncode or result.stderr:
        raise ValueError(f"calculator failed: {result}")
    return result.stdout


def read_fixture(raw, byteorder):
    return sum(
        int.from_bytes(raw[offset:offset + 8], byteorder) << (offset * 8)
        for offset in range(0, len(raw), 8)
    )


def file_experiments(binary, directory):
    raw = bytes(range(64))
    source = directory / "fixture.bin"
    source.write_bytes(raw)
    out = passed(calculate(binary, 256, "?#?#", source))
    values = [int(line, 16) for line in out.splitlines()]
    native = [read_fixture(raw[i:i + 32], sys.byteorder) for i in (0, 32)]
    other_order = "little" if sys.byteorder == "big" else "big"
    opposite = [read_fixture(raw[i:i + 32], other_order) for i in (0, 32)]
    if values != native or values == opposite:
        raise ValueError(f"file byte order mismatch: {out}")
    print(f"Two 256-bit reads match {sys.byteorder}-endian 64-bit words.")
    print("First read:", f"{values[0]:064X}")
    print("First read in opposite byte-order model:", f"{opposite[0]:064X}")
    print("Synthetic fixture SHA-256:", hashlib.sha256(raw).hexdigest())

    source.write_bytes(raw[:31])
    truncated = calculate(binary, 256, "?#", source)
    if not truncated.returncode or "Could not read from RNG" not in truncated.stdout + truncated.stderr:
        raise ValueError(f"expected short-file read error: {truncated}")
    if re.search(r"^[0-9A-F]{64}$", truncated.stdout, flags=re.M):
        raise ValueError("calculator printed a partial number")
    print(f"31-byte source exited {truncated.returncode} with a read error and no value.")

    missing = calculate(binary, 256, "?#", directory / "absent.bin")
    if not missing.returncode or "Could not open RNG" not in missing.stdout + missing.stderr:
        raise ValueError(f"expected missing-file error: {missing}")
    print(f"Missing source exited {missing.returncode} with an open error.")

    sample = passed(calculate(binary, 4096, "?#")).strip()
    if not re.fullmatch(r"[0-9A-F]{1024}", sample):
        raise ValueError("unexpected output from the default device")
    print("Default device supplied 4096 bits in the demonstration.")


def generated_program(binary, directory, width, inject_error=False):
    # Input comes from two deterministic, non-secret synthetic FZ values.
    size = width // 8
    source = directory / "program-fixture.bin"
    raw = hashlib.shake_256(f"AQ-0003:{width}".encode()).digest(size * 2)
    source.write_bytes(raw)

    # Copy operands for display, multiply, then print high and low halves.
    tape = '??[x = 0x]' + chr(96) + '#[y = 0x]"#*[hi = 0x]#'
    if inject_error:
        tape += ".1^"
    expression = f"print((hi << {width}) + lo == x * y)"
    tape += f"[lo = 0x]#[{expression}]"
    program = passed(calculate(binary, width, tape, source))

    # Check emitted syntax and the source values independently before execution.
    lines = program.splitlines()
    if len(lines) != 5 or lines[-1] != expression:
        raise ValueError("unexpected generated program structure")
    values = []
    for name, line in zip(("x", "y", "hi", "lo"), lines):
        if not re.fullmatch(rf"{name} = 0x[0-9A-F]{{{width // 4}}}", line):
            raise ValueError(f"unexpected generated assignment for {name}")
        values.append(int(line.split("0x", 1)[1], 16))
    if values[:2] != [read_fixture(raw[:size], sys.byteorder),
                      read_fixture(raw[size:], sys.byteorder)]:
        raise ValueError("generated operands differ from the fixtures")
    result = subprocess.run(
        [sys.executable, "-I", "-"], input=program, text=True,
        capture_output=True, check=True, timeout=5,
    )
    verdict = result.stdout.strip()
    if verdict != str(not inject_error):
        raise ValueError(f"unexpected verdict {verdict!r}")
    print(f"Generated {width}-bit multiplication program "
          f"({'altered' if inject_error else 'unaltered'} output): {verdict}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="ffa-rng-") as work:
        directory = Path(work)
        file_experiments(args.binary, directory)
        for width in (256, 512, 1024):
            generated_program(args.binary, directory, width)
            generated_program(args.binary, directory, width, inject_error=True)

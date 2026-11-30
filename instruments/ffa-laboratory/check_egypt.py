"""Exercise Chapter 5 FFACalc and compare against Python integers."""

import argparse
import random
import subprocess
from pathlib import Path


def run(binary, width, tape):
    return subprocess.run(
        [binary, str(width), "32"], input=tape, capture_output=True,
        text=True, timeout=5,
    )


def verify(binary, width, tape, expected):
    result = run(binary, width, tape)
    if result.returncode or result.stdout.strip() != expected or result.stderr:
        raise ValueError(f"{width=} {tape=} {result=} {expected=}")
    return result.stdout.strip()


def homework_tape():
    over = chr(96)
    zero = ".0="
    guard = "{}{[Sad]ZQ}_"
    lines = []
    for op in ("\\", "/", "%"):
        for swap in ("", "'"):
            # Keep the original pair below the working pair. Keep a second
            # copy of the working pair while computing the product.
            line = over * 2 + swap + over * 2 + "*" + zero + guard + over + op
            if op in ("\\", "%"):
                line += zero + guard
            if op == "%":
                line += "__"
            else:
                line += "'_=" + guard
            lines.append(line)
    return "\n".join([*lines, "__[OK]Q", ""])


def check_arithmetic(binary):
    rng = random.Random(5)
    x = 0xFA55F3F5459A9E799FD0913737C3FCBE74C01A9C3CE54F80083E16F27091F65F
    y = 0xF88A509A858786B366D16B9D65BF3991D0
    print("Published division remainder and quotient:")
    print(verify(binary, 256, f".{x:X}.{y:X}\\##", f"{x % y:064X}\n{x // y:064X}"))
    print("Published maximum-word product, high half then low half:")
    maximum = (1 << 256) - 1
    print(verify(binary, 256, f".{maximum:X}.{maximum:X}*##",
                 f"{maximum - 1:064X}\n{1:064X}"))
    for width in (256, 512, 1024):
        modulus = 1 << width
        mask = modulus - 1
        pairs = [(0, 1), (1, mask), (mask, 1), (mask, mask), (mask - 1, mask)]
        pairs.extend(
            (rng.getrandbits(width), rng.getrandbits(width) or 1) for _ in range(32)
        )
        digits = width // 4
        for x, y in pairs:
            values = f".{x:X}.{y:X}"
            quotient, remainder = divmod(x, y)
            high, low = divmod(x * y, modulus)
            q, r = f"{quotient:0{digits}X}", f"{remainder:0{digits}X}"
            verify(binary, width, values + "\\##", r + "\n" + q)
            verify(binary, width, values + "/#", q)
            verify(binary, width, values + "%#", r)
            verify(binary, width, values + "*##", f"{high:0{digits}X}\n{low:0{digits}X}")
        print(f"{width} bits: {len(pairs)} pairs across four operators PASS")
    for op in ("\\", "/", "%", "*"):
        rejected = run(binary, 256, ".B.0" + op)
        if not rejected.returncode or "Division by Zero" not in rejected.stdout + rejected.stderr:
            raise ValueError(f"unexpected zero operand result for {op}: {rejected}")
    print("Chapter 5 calculator rejects second operand zero on all four operators.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("tape", type=Path)
    parser.add_argument("--faulty")
    args = parser.parse_args()
    check_arithmetic(args.binary)
    tape = args.tape.read_text(encoding="ascii")
    if tape != homework_tape():
        raise ValueError("preserved tape differs from generated instructions")
    for width in (256, 512, 1024):
        for x, y in ((1, 1), (3, 7), (11, 9), (1 << (width - 1), 1)):
            verify(args.binary, width, f".{x:X}.{y:X}" + tape, "OK")
    print("Homework tape: 12 valid runs returned OK.")
    mask = (1 << 256) - 1
    verify(args.binary, 256, f".{mask:X}.2" + tape, "Sad")
    print("Homework tape: a product wider than one slot returned Sad.")
    if args.faulty:
        verify(args.faulty, 256, ".3.7" + tape, "Sad")
        print("Fault-injected multiplier: homework tape returned Sad.")


if __name__ == "__main__":
    main()

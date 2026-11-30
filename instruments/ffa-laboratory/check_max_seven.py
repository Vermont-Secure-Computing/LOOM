"""Test the Chapter 4 tape against Python max and inspect remaining stack."""

import argparse
import random
import subprocess
from pathlib import Path


def check_case(binary, tape, width, height, numbers, sentinel=None):
    inputs = "".join(f".{value:X}" for value in numbers)
    digits = width // 4
    expected = [f"{max(numbers):0{digits}X}"]
    if sentinel is not None:
        inputs = f".{sentinel:X}" + inputs
        tape += "Q"
        expected.extend([expected[0], f"{sentinel:0{digits}X}"])
    result = subprocess.run(
        [binary, str(width), str(height)], input=inputs + tape,
        capture_output=True, text=True, timeout=5,
    )
    if result.returncode or result.stdout.splitlines() != expected or result.stderr:
        raise ValueError(f"{width=} {height=} {numbers=} {result=} {expected=}")
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("tape", type=Path)
    args = parser.parse_args()
    tape = args.tape.read_text(encoding="ascii")
    print("Published input returned", check_case(
        args.binary, tape, 256, 16, [9, 1, 7, 5, 1, 1, 0],
    ))

    for width in (64, 128, 384):
        rejected = subprocess.run(
            [args.binary, str(width), "9"], input="",
            capture_output=True, text=True, timeout=5,
        )
        if not rejected.returncode or "Invalid Width" not in rejected.stdout + rejected.stderr:
            raise ValueError(f"expected FFACalc to reject {width=}")
    print("FFACalc rejects illegal widths 64, 128 and 384.")

    rng = random.Random(3)
    for width in (256, 512, 1024, 2048, 4096, 8192):
        maximum = (1 << width) - 1
        cases = [
            [0] * 7,
            [maximum] * 7,
            list(range(7)),
            list(reversed(range(7))),
            *([0] * index + [maximum] + [0] * (6 - index) for index in range(7)),
            *([rng.getrandbits(width) for _ in range(7)] for _ in range(64)),
        ]
        for numbers in cases:
            check_case(args.binary, tape, width, 9, numbers)
            check_case(args.binary, tape, width, 10, numbers, sentinel=0xC0DE)
        print(f"{width} bits: {len(cases)} cases at each of heights 9 and 10 PASS")


if __name__ == "__main__":
    main()

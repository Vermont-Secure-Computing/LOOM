"""Check chapter 2 and 3 demo values using Python integer operations."""

import argparse
import re
import subprocess


def check_values(text, title, expected):
    hex_lines = re.findall(r"^(?:[0-9A-F]{16}|[0-9A-F]{64})$", text, re.M)
    observed = [int(line, 16) for line in hex_lines]
    if observed != expected:
        raise ValueError(f"{title}: observed {observed!r}, expected {expected!r}")
    print(f"{title}: {len(expected)} values PASS")


def logicals(text):
    word, basic, bitops = text.split("~~~ Ch. 2 : ")[1:]
    mask = (1 << 256) - 1
    x = 0xFA55F3F5459A9E799FD0913737C3FCBE74C01A9C3CE54F80083E16F27091F65F
    y = 0x6C571DBC646BF513D39D23682728F4F88A509A858786B366D16B9D65BF3991D0
    check_values(word, "Word predicates", [
        int(n == 0) for n in (0, 1)
    ] + [int(1 != 0), 3 % 2, int(1 == 1), int(1 == 0)])
    check_values(basic, "FZ basics", [
        0, mask, int(0 == 0), int(mask == 0), mask, 0, mask, 0,
    ])
    check_values(bitops, "FZ bit operations and comparisons", [
        x, y, (~x) & mask, x & y, x | y, x ^ y,
        int(x == x), int(x == y), int(x < y), int(y < x),
        int(x > y), int(y > x),
    ])

    for n in range(1 << 16):
        a, b = n, 1
        difference = (a - b) % (1 << 16)
        borrow = (((~a & b) | ((~a | b) & difference)) >> 15) & 1
        if borrow != int(n == 0):
            raise ValueError(f"word zero predicate failed at {n}")
    print("Word zero exercise: exhaustive 16-bit borrow identity PASS")


def shifts(text):
    _, section = text.split("~~~ Ch. 3 : Shifts ~~~")
    x = 0xFA55F3F5459A9E799FD0913737C3FCBE74C01A9C3CE54F80083E16F27091F65F
    expected = [x]
    for count in (1, 13, 40):
        overflow, shifted = divmod(x << count, 1 << 256)
        expected += [shifted, overflow]
    for count in (1, 13, 40):
        shifted, remainder = divmod(x, 1 << count)
        expected += [shifted, remainder << (64 - count)]
    check_values(section, "FZ shifts and overflow words", expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", type=int, choices=(2, 3))
    parser.add_argument("binary")
    args = parser.parse_args()
    text = subprocess.check_output([args.binary], text=True)
    if args.chapter == 3:
        shifts(text)
    else:
        logicals(text)

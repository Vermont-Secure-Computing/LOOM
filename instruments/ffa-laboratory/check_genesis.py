"""Compare Chapter 1 binaries with unbounded Python integer arithmetic."""

import random
import subprocess
import sys
from pathlib import Path

WORD_BITS = 64
WORD_MASK = (1 << WORD_BITS) - 1


def words(value, count):
    return [(value >> (WORD_BITS * i)) & WORD_MASK for i in range(count)]


def answers(x, y, count):
    modulus = 1 << (WORD_BITS * count)
    carry, total = divmod(x + y, modulus)
    difference = (x - y) % modulus
    a, b = x & WORD_MASK, y & WORD_MASK
    return (
        f"{total:0{count * 16}X} {carry}",
        f"{difference:0{count * 16}X} {int(x < y)}",
        f"{a:016X} {b:016X} {b:016X} {a:016X}",
    )


def check_demo(binary):
    lines = subprocess.check_output([binary], text=True).splitlines()
    added, subtracted, _ = answers(0, 0x5555, 4)
    total, carry = added.split()
    difference, borrow = subtracted.split()
    expected = [
        "X         =", "0" * 64, "Y         =", f"{0x5555:064X}",
        "X + Y     =", total, f"C         =  {carry}",
        "X - Y     =", difference, f"C         =  {borrow}",
    ]
    if lines != expected:
        raise ValueError(f"unexpected Genesis demo output {lines!r}")
    print("Published Genesis demo matches Python residues and flags.")


def check_probe(binary):
    rng = random.Random(3)
    for count in (1, 2, 4, 8):
        bits = WORD_BITS * count
        maximum = (1 << bits) - 1
        half = 1 << (bits - 1)
        edges = {0, 1, half - 1, half, maximum - 1, maximum, WORD_MASK}
        if count > 1:
            edges.add(WORD_MASK + 1)
        pairs = [(x, y) for x in sorted(edges) for y in sorted(edges)]
        pairs.extend((rng.getrandbits(bits), rng.getrandbits(bits)) for _ in range(1024))
        tape = "".join(
            " ".join(map(str, [count, *words(x, count), *words(y, count)])) + "\n"
            for x, y in pairs
        )
        lines = subprocess.check_output([binary], input=tape, text=True).splitlines()
        if len(lines) != 3 * len(pairs):
            raise ValueError(f"unexpected output count at width {bits}")
        for index, (x, y) in enumerate(pairs):
            actual = tuple(lines[3 * index:3 * index + 3])
            expected = answers(x, y, count)
            if actual != expected:
                raise ValueError(f"{bits=} {x=:x} {y=:x} {actual=} {expected=}")
        print(f"{bits} bits, {len(pairs)} pairs: add, sub, mux and swap PASS")


if __name__ == "__main__":
    demo, probe = (Path(path).resolve() for path in sys.argv[1:])
    check_demo(demo)
    check_probe(probe)

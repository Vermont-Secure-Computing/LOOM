"""Compare the Chapter 6 and 7 reduction and exponentiation paths."""

import argparse
import statistics
import sys
import time

sys.dont_write_bytecode = True
from check_rsa import calculate


def check_reduction(old, new):
    # Four-limb inputs. The high nonzero divisor limb is beyond the early cut.
    base = 1 << 64
    modulus = base**3 + 1
    fixtures = [
        ("%", (base**2, modulus), base**2 % modulus),
        ("M", (base**3, base**3, modulus), base**6 % modulus),
    ]
    for op, operands, expected in fixtures:
        baseline = calculate(old, 256, op, *operands)
        actual = calculate(new, 256, op, *operands)
        if baseline != expected or actual != 0 or actual == expected:
            raise ValueError(f"expected a historical difference for {op}")
        print(f"{op}: Chapter 6 and Python {expected:X}, Chapter 7 {actual:X}.")


def benchmark(old, new):
    width = 1024
    operands = (2**1023 + 11, 65537, 2**1024 - 109)
    expected = pow(*operands)
    times = [[], []]
    for order in ((0, 1), (1, 0), (0, 1)):
        for index in order:
            start = time.perf_counter()
            actual = calculate((old, new)[index], width, "X", *operands)
            times[index].append(time.perf_counter() - start)
            if actual != expected:
                raise ValueError(f"benchmark residue mismatch for chapter {index + 6}")
    medians = []
    for index, samples in enumerate(times):
        median = statistics.median(samples)
        medians.append(median)
        readings = ", ".join(f"{elapsed:.3f}" for elapsed in samples)
        print(f"Chapter {index + 6}, {width} bits: {readings} s, median {median:.3f} s.")
    print(f"Median speed ratio: {medians[0] / medians[1]:.2f}x.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter6")
    parser.add_argument("chapter7")
    args = parser.parse_args()
    check_reduction(args.chapter6, args.chapter7)
    benchmark(args.chapter6, args.chapter7)

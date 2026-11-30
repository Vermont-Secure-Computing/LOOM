"""Test Chapter 5 bit-walk and fused limb-pass exercises on small words."""

import random

WORD_BITS = 4
BASE = 1 << WORD_BITS
MASK = BASE - 1


def limbs(value, count):
    return [(value >> (WORD_BITS * i)) & MASK for i in range(count)]


def join(words):
    return sum(word << (WORD_BITS * i) for i, word in enumerate(words))


def bits(words, reverse=False):
    order = range(WORD_BITS)
    for word in reversed(words) if reverse else words:
        for position in reversed(order) if reverse else order:
            yield (word >> position) & 1


def multiply(x, y, count):
    multiplicand = limbs(x, 2 * count)
    product = limbs(0, 2 * count)
    for bit in bits(limbs(y, count), reverse=True):
        shift_carry = add_carry = 0
        for i, old in enumerate(product):
            shifted = ((old << 1) | shift_carry) & MASK
            shift_carry = old >> (WORD_BITS - 1)
            add_carry, product[i] = divmod(
                shifted + (multiplicand[i] if bit else 0) + add_carry, BASE
            )
        if shift_carry or add_carry:
            raise ValueError("wide product overflow")
    return join(product)


def divide(x, y, count):
    divisor = limbs(y, count)
    remainder = limbs(0, count)
    quotient = 0
    for bit in bits(limbs(x, count), reverse=True):
        shift_carry = bit
        borrow = 0
        for i, old in enumerate(remainder):
            shifted = ((old << 1) | shift_carry) & MASK
            shift_carry = old >> (WORD_BITS - 1)
            carry, remainder[i] = divmod(shifted - divisor[i] - borrow, BASE)
            borrow = -carry
        if shift_carry:
            raise ValueError("dividend prefix overflow")
        quotient = (quotient << 1) | (1 - borrow)
        restore_carry = 0
        for i, trial in enumerate(remainder):
            restore_carry, remainder[i] = divmod(
                trial + (divisor[i] if borrow else 0) + restore_carry, BASE
            )
    return quotient, join(remainder)


if __name__ == "__main__":
    for x in range(256):
        for y in range(256):
            if multiply(x, y, 2) != x * y:
                raise ValueError(f"8-bit product failure for {x=}, {y=}")
            if y and divide(x, y, 2) != divmod(x, y):
                raise ValueError(f"8-bit division failure for {x=}, {y=}")
    print("Fused bit-walk models pass all 65,536 8-bit products and 65,280 divisions.")
    rng = random.Random(5)
    for _ in range(1024):
        x, y = rng.getrandbits(32), rng.getrandbits(32) or 1
        if multiply(x, y, 8) != x * y or divide(x, y, 8) != divmod(x, y):
            raise ValueError(f"32-bit model failure for {x=}, {y=}")
    print("Fused bit-walk models pass 1,024 seeded 32-bit products and divisions.")

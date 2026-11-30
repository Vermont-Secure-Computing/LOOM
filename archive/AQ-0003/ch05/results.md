# Chapter 5 — Egyptian multiplication and division

Meret Vann · 2026-11-30 UTC · unsigned

The [December 2017 lesson](https://www.loper-os.org/?p=2071) is the captured
`ch5.html` in the [acquisition manifest](sources.sha256). The witnesses
include the [2017 patch](https://www.loper-os.org/pub/ffa/ffa_ch5_egypt.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch5_egypt.vpatch.asciilifeform.sig)
and the [2018 regrind](https://www.loper-os.org/pub/ffa/ffa_ch5_egypt.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch5_egypt.kv.vpatch.asciilifeform.sig).
The Chapter 1 custody decision applies to the recovered bytes.

Each seal validated against the publisher key and rejected the altered patch.
The bootstrap verified both ancestries from Genesis, and recursive comparison
found byte-identical trees. GNAT 12 required the established build-copy edit.
The release calculator linked statically. The [execution record](verification.log)
matches the published examples and 111 operand pairs across 256, 512 and
1024 bits against Python multiplication and `divmod`. Results from the
combined division instruction are emitted remainder first. The calculator
refuses a zero second operand even for multiplication. The Chapter 6
lesson identifies that multiplication guard as an erratum.

## Exercise 1 · Self-checking tape

The [tape](arithmetic-check.tape) retains the original two inputs and forms a
fresh product for each check. It tests combined division, quotient-only and
remainder-only in both operand orders. Each quotient must equal the other
multiplicand and each remainder must be zero. The tape stops with `Sad` on
the first failed check and prints `OK` only after all checks pass.

This tape accepts positive operands whose product fits in one FZ stack slot.
Chapter 5's division instruction accepts a single-slot dividend, so a
nonzero high product limb group deliberately triggers `Sad`. The separate
Python comparison checked full double-width products. An independently built
fault specimen flips the low bit of the multiplication result. The same tape
returned `OK` on the valid build for inputs three and seven and `Sad` on the
fault specimen. It also returned `OK` on eleven other valid runs.

## Exercises 2 and 3 · Remove full-register shifts and fuse passes

For multiplication, read successive multiplier bits by limb and bit index.
This replaces shifting the multiplier array with a constant number of word
operations per bit. For division, read the next dividend bit directly, shift
only the remainder, and set the quotient bit at the current position. The
quotient register no longer moves through memory. Both bit positions depend
on the public iteration index.

For a further reduction, multiply in most-significant-bit order with
`p ← 2p + bx`. In a low-to-high limb pass, retain the outgoing shift bit
of the old limb and the addition carry as two independent state variables.
For division, shift the running remainder and subtract the divisor in one
low-to-high pass, keeping the shift bit and borrow separate. The final
borrow controls a second pass to restore the divisor when needed. This
removes a separate traversal and preserves the restoring-division recurrence.
The [executable limb models](../../../instruments/ffa-laboratory/check_bit_walks.py)
matched all 65,536 8-bit products and 65,280 divisions, then 1,024 seeded
32-bit cases. These experiments verify the proposed schedules. The lesson's
fractional speedup targets depend on relative traversal costs and generated
code. Native wall-clock speedups remain unmeasured.

## Exercise 4 · Correctness

For the recovered multiplier, after consuming the lowest `i` bits of
`y`, the accumulator is `x·(y mod 2^i)` and the shifted multiplicand is
`x·2^i`. Adding the latter iff bit `i` is one establishes the invariant
for the next iteration. At the last bit, the accumulator is the full
product. The combined operand widths suffice for every intermediate product.
The high-to-low variant instead keeps the product of `x` and the processed
prefix of `y`. Doubling and adding the next digit times `x` extends the
prefix by one bit.

For restoring division by `d>0`, a processed dividend prefix satisfies
`prefix = qd + r` with `0 ≤ r < d`. Reading digit `b` gives
`new_prefix = (2q)d + (2r+b)`. The trial remainder is less than `2d`,
so one subtraction suffices. On borrow, restoration leaves `2r+b` and
the next quotient bit is zero. Otherwise the subtraction leaves
`2r+b-d` and the bit is one. The invariant holds at the empty prefix
and after each bit. The trial remainder is bounded by the current dividend
prefix, so it fits at the original equal-width input size.

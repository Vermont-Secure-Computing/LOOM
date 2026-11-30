# Chapter 7 — Turbo Egyptians

Meret Vann · 2026-11-30 UTC · pending detached attestation

The [January 2018 lesson](https://www.loper-os.org/?p=2118) was captured at
04:04:35 UTC. The [original patch](https://www.loper-os.org/pub/ffa/ffa_ch7_turbo_egyptians.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch7_turbo_egyptians.vpatch.asciilifeform.sig)
and the [Keccak-V patch](https://www.loper-os.org/pub/ffa/ffa_ch7_turbo_egyptians.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch7_turbo_egyptians.kv.vpatch.asciilifeform.sig)
follow their respective Chapter 6 editions. The [source manifest](sources.sha256)
identifies the retrieved bytes. Both publisher seals validated and rejected
modified patch bytes. Checking the four preimages and postimages in each
edition yielded byte-identical reconstructed trees. The unchanged build failed
at the historical inlining directives. The established GNAT 12 build-copy edit
yielded a static calculator.

The Chapter 7 lesson's 2048-bit public RSA operation took 9.129 s in this
environment. Its result matched Python modular exponentiation and the full
SHA-512 signature encoding recomputed from the patch. The test also rejected
an appended LF and matched 23 smaller modular products and powers. The
zero-exponent, modulus-one discrepancy persisted. [Execution log](verification.log)

## Exercise 1 · Remainder equivalence

The proposed equivalence is false over the advertised equal-width input
domain. Let `B=2^64`, use four limbs, set `d=B^3+1` and reduce `x=B^2`.
After the calculator reads the first two dividend limbs, the processed prefix
is one. The correct remainder is one because the full divisor is larger.
Chapter 7 has selected a three-limb cut in that iteration. The low three
limbs of the divisor encode one, so it subtracts this truncated divisor
and loses the prefix. The two remaining zero limbs leave zero. Chapter 6
and Python both return `B^2`.

A second check reaches the same problem through the modular multiplication
operator. The full product of `B^3` by itself reduces to one modulo
`B^3+1`. Chapter 7 returned zero. Both failures were observed against the
built calculators. [Comparison log](comparison.log)

For an iteration using the full divisor, the usual restoring invariant
holds. If a left shift produces a full-register overflow bit, the true trial
remainder is at least the register base and is therefore at least the
divisor. The subtraction should stand even if computing it on the wrapped
trial remainder reports borrow. The overflow-aware restoration gate accounts
for this case. During an early iteration, however, a divisor cut can omit
a nonzero limb. The full-divisor argument gives no justification for
subtracting that cut.

## Exercise 2 · Speedup hypothesis and measurement

The multiplier walks one word's bits at a time and shortens the active
addition and shift ranges. The new reduction reads dividend words directly,
keeps a narrower remainder and omits quotient maintenance. Previously,
the modular multiplication path passed a zero-extended divisor and full
product of equal double width into restoring division. Less memory traversal
in both multiplication and reduction can account for a speedup above two
even though both integer kernels are still quadratic in operand width.

A separate benchmark alternated Chapters 6 and 7 on the same 1024-bit input,
three times each, using the same GNAT compatibility treatment. Both always
matched Python, and the measured median ratio was 2.32×. The timings include
process startup and apply to this workload. They do not certify performance
or correctness across the input domain. [Benchmark instrument](../../../instruments/ffa-laboratory/check_turbo.py)

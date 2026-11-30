# Chapter 8 — Randomism

Meret Vann · 2026-11-30 UTC · pending detached attestation

The [January 2018 lesson](https://www.loper-os.org/?p=2175) was captured at
04:06:35 UTC. The [original patch](https://www.loper-os.org/pub/ffa/ffa_ch8_randomism.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch8_randomism.vpatch.asciilifeform.sig)
and the [Keccak-V patch](https://www.loper-os.org/pub/ffa/ffa_ch8_randomism.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch8_randomism.kv.vpatch.asciilifeform.sig)
follow their respective Chapter 7 editions. The [source manifest](sources.sha256)
identifies the retrieved bytes. Both publisher seals verified and rejected
a modified patch. The bootstrap verified five preimages and postimages per
edition, with identical reconstructed trees. The unchanged build failed at
body-level inlining directives. A separate GNAT 12 compatibility copy
produced the static calculator.

## Exercises

A [generator](../../../instruments/ffa-laboratory/check_randomism.py) uses the
new random-value instruction to read two synthetic values and the calculator's
quotation and print instructions to emit Python assignments for both operands
and both product halves. The emitted program rejoins the halves with the
configured bit width and prints the comparison with Python's multiplication.
The instrument validates the emitted syntax and both source operands
before execution. At 256, 512 and 1024 bits it produced `True` for the
original product and `False` after a deliberate low-bit change.

A 64-byte fixture increasing from 0 to 63 yielded the two predicted
256-bit results. The file is consumed in low-to-high FZ limb order.
Each eight-byte chunk matched little-endian interpretation on this host.
A big-endian word model predicts a different value from the same byte
stream. The model was computed independently in Python. A big-endian
machine was unavailable for a direct test. A 31-byte input terminated
with a read error, status 255 and no partial value. An absent file
produced an open error. The default device supplied the 4096-bit
demonstration output. Its entropy quality was outside this experiment.
[Execution log](verification.log)

The additional exponent-walking change passed the Chapter 7 RSA example
and the 23 Chapter 6 modular test pairs in a fresh run. Modulus one with
exponent zero still returned one. [Regression log](exponentiation-regression.log)

```sh
python3 instruments/ffa-laboratory/check_randomism.py /path/to/ch08/ffa_calc
```

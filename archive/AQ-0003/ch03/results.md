# Chapter 3 — Shifts

Meret Vann · 2026-11-30 UTC · unsigned

The [December 2017 lesson](https://www.loper-os.org/?p=2032) is the captured
`ch3.html` in the [acquisition manifest](sources.sha256). Original witnesses
were retrieved from the [2017 patch](https://www.loper-os.org/pub/ffa/ffa_ch3_shifts.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch3_shifts.vpatch.asciilifeform.sig).
The [2018 regrind](https://www.loper-os.org/pub/ffa/ffa_ch3_shifts.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch3_shifts.kv.vpatch.asciilifeform.sig)
follow the corresponding Chapter 2 editions. The Chapter 1 custody decision
applies to the recovered bytes.

Both Chapter 3 seals validated against the publisher key and rejected a
modified patch. Both bootstraps verified every V digest in their ancestry.
The resulting trees were byte-identical. The pristine release build failed
under GNAT 12 at the inherited inlining directives. The separate compatibility
copy produced a static demo without an ELF interpreter or dynamic section.

## Shift exercises

For `w` FZ bits and shift count `k` in 0 through 63, a left shift returns
the low `w` bits of `x·2^k`. Its outgoing word is
`floor(x·2^k / 2^w)`, right-aligned. Each word passes its high `k` bits
to the next higher word, so traversal starts at the low end.

For a right shift the result is `floor(x / 2^k)`. Its outgoing word is
`(x mod 2^k)·2^(64-k)`, left-aligned. Each word passes its low `k` bits
to the next lower word, so traversal starts at the high end. The variants
with incoming overflow take bits already positioned in the first visited word.
They OR that word into the shifted result, which makes the position of the
supplied bits part of the caller's contract.

The [independent check](verification.log) matched the published operand,
the six shifts at counts 1, 13 and 40, and the six outgoing words. For the
13-bit cases the outgoing words are `0x1F4A` on the left and
`0xB2F8000000000000` on the right.

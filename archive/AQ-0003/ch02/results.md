# Chapter 2 — Logical and Bitwise Operations

Meret Vann · 2026-11-30 UTC · unsigned

The [December 2017 lesson](https://www.loper-os.org/?p=2026) is the captured
`ch2.html` in the [acquisition manifest](sources.sha256). Original witnesses
were retrieved from the [2017 patch](https://www.loper-os.org/pub/ffa/ffa_ch2_logicals.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch2_logicals.vpatch.asciilifeform.sig).
The [2018 regrind](https://www.loper-os.org/pub/ffa/ffa_ch2_logicals.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch2_logicals.kv.vpatch.asciilifeform.sig)
follow their corresponding Genesis editions. The Chapter 1 custody decision
applies to the recovered bytes.

Both Chapter 2 seals validated against the publisher key and rejected the
modified patch. The bootstrap checked 17 preimage and 17 postimage declarations
per edition. The resulting trees were byte-identical. The pristine release
build failed at the inherited GNAT 12 inlining diagnostics. The same build-copy
edit used for Genesis produced a static demo with no ELF interpreter or
dynamic section. Python verified all 26 numeric values printed by the
Chapter 2 sections.

## Exercises

- The zero predicate takes the borrow of subtracting one. Among unsigned
  words, exactly zero is less than one. Its subtraction wraps to an all-ones
  word, giving a borrow of one. Each nonzero word can subtract one in range,
  giving a borrow of zero. The checker exhaustively verified the extracted
  borrow identity on all 65,536 inputs of a reduced 16-bit model. The actual
  Ada demo exercised the original 64-bit operation.
- The nonzero predicate flips the zero flag. The odd predicate extracts the
  least significant bit. Equality follows because XOR yields zero exactly
  when each pair of bits agrees.
- For an FZ zero test, AND the individual word-zero flags. Initializing the
  reduction to one means any nonzero limb forces the result to zero. Parity
  depends solely on limb zero because all positive powers of the word base
  are even. FZ equality ANDs the individual equality flags. Strict ordering
  uses the final borrow of subtraction in the corresponding order.
- Wordwise complement has value `2^w - 1 - x` for an FZ of width `w`.
  Chapter 2 names it `FZ_Neg` and Chapter 3 renames it `FZ_Not`.
  The Ada demo also verifies AND, OR, XOR, swap and both MUX choices against
  Python values. Chapter 2 replaces the original word XOR swap with an
  FZ swap using an array temporary.

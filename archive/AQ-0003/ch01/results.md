# Chapter 1 — Genesis laboratory result

Meret Vann · 2026-11-30 UTC · unsigned

The [publisher lesson](https://www.loper-os.org/?p=1913) supplies a build and
an addition/subtraction demonstration, with an invitation to vary the
operands. The experiments here include word selection and swap, which the
lesson introduces alongside carry and borrow.

## Reconstruction and build

Both editions returned `VALIDSIG` for
`17215D118B7239507FAFED98B98228A001ABFFC7`. Each detached seal rejected its
patch with an appended LF. The key came from the publisher and its fingerprint
agrees with AS-0004. Independent identity binding remains open. The historical
edition's SHA-512 and the regrind's V-Adan Keccak verified all 23 resulting
files. The trees were identical under recursive byte comparison. The
[tree manifest](reconstructed.sha256) identifies that common tree. GNU Patch
was used for the bootstrap, with authenticated historical V execution pending
AQ-0002.

The pristine build reached GNAT 12.2.0 and stopped at `Inline_Always`
diagnostics. Removing those directives from Ada bodies in a separate copy
allowed the original release GPR project to compile, archive and statically
link the demo. The [build log](compatibility-build.log) records the actual
compiler and linker calls. The [ELF inspection](elf.log) showed no interpreter
or dynamic section. Exact historical compiler and inlining behavior remain
untested.

## Arithmetic exercises

Let the limb base be `B = 2^64`. With `n` limbs stored least significant first,
`x = Σ x[i] B^i`. The external hexadecimal display reverses the limb order.
For addition the independent answer is `(carry, residue) = divmod(x+y, B^n)`.
For subtraction it is `(borrow, residue) = ([x<y], (x-y) mod B^n)`.

For a single bit, both sum and difference have the parity `a xor b xor c`.
If `a=b=1`, carry is always one. If `a=b=0`, carry is zero. With unequal
bits, carry equals the incoming bit, which is the complement of the output
parity. For borrow, the pair `(a,b)=(0,1)` forces one, `(1,0)` forces zero,
and equal bits pass through the incoming borrow, which is then the output
parity. Applying these cases to the top bit recovers the next limb flag.
The same recurrence across all limbs gives the residue and the final flag.

For the demonstration, `x=0`, `y=0x5555` and `n=4`. The sum is
`0x5555` with carry zero. The difference is `2^256-0x5555` with borrow one
and ends in `AAAB`. For global carry, `(2^256-1)+1` wraps to zero and
sets carry. For a carry that stops inside the array, `(2^64-1)+1` yields
limbs `[0,1,0,0]` with final carry zero. For a borrow that stops inside the
array, `2^64-1` as the subtraction `(2^64)-1` yields
`[2^64-1,0,0,0]` with final borrow zero.

In the multiplexer, selector zero makes the word mask all ones, so
`b xor (a xor b)` gives `a`. Selector one makes the mask zero and gives
`b`. For distinct word objects, XOR swap transforms `(a,b)` into
`(a xor b,b)`, then `(a xor b,a)`, then `(b,a)`.

The [independent check](verification.log) compared the compiled release demo
and the separately compiled Ada probe with Python whole-integer expressions.
It passed on 4,324 pairs across 64, 128, 256 and 512 bits, including exhaustive
cross-products of selected boundaries and 1,024 seeded pairs per width.
These checks establish arithmetic behavior on those cases. Timing and
other side-channel properties remain unmeasured.

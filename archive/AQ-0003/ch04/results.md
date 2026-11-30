# Chapter 4 — FFACalc

Meret Vann · 2026-11-30 UTC · unsigned

The [December 2017 lesson](https://www.loper-os.org/?p=2051) is the captured
`ch4.html` in the [acquisition manifest](sources.sha256). The witnesses
include the [2017 patch](https://www.loper-os.org/pub/ffa/ffa_ch4_ffacalc.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch4_ffacalc.vpatch.asciilifeform.sig)
and the [2018 regrind](https://www.loper-os.org/pub/ffa/ffa_ch4_ffacalc.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch4_ffacalc.kv.vpatch.asciilifeform.sig).
The Chapter 1 custody decision applies to the recovered bytes.

Both Chapter 4 seals validated against the publisher key and rejected the
modified patch. Chapter 4 appends to its corresponding Chapter 3 edition.
The bootstrap verified 18 preimages and postimages per edition and recursive
comparison found byte-identical trees. GNAT 12 rejected the pristine build
at the inherited inlining directives. The separate compatibility copy compiled
into a static calculator with no ELF interpreter or dynamic section.

## Exercise · maximum of seven values

The [solution tape](max-seven.tape) compares and reduces the top pair six
times. Write the stack from bottom to top. Starting with `… x y`, two Over
instructions produce `… x y x y`. Less-than consumes the copies and gives
`… x y [x<y]`. MUX selects `y` when the flag is one and `x` otherwise,
leaving `… max(x,y)`. After six reductions there is one maximum and any
deeper stack entries are intact. This induction applies at every legal width
because each reduction uses the native unsigned comparison and selection at
that width. Two temporary entries are sufficient, so the initial seven inputs
require height nine. The final duplicate and print display the answer while
leaving a copy on the stack.

The [verification log](verification.log) records the published example
returning nine. The checker compared 900 further calculator runs with Python
`max`, including all-zero inputs, ties, extreme values in every input
position and seeded random values. Six widths from 256 through 8192 bits
were tested at heights nine and ten. At height ten the calculator's stack
trace confirmed that a sentinel placed below the seven inputs survived and
only the result remained above it. FFACalc rejected widths 64, 128 and 384.

After the independent solution passed, the publisher's
[answer tape](https://www.loper-os.org/pub/ffa/ch4_official_solution.txt)
was retrieved from the Chapter 5 lesson. Its [digest](official-solution.sha256)
and [execution output](official-solution-run.log) record the same result on
the published input.

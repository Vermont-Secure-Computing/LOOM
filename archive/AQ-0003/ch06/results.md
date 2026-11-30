# Chapter 6 — Geological RSA

Meret Vann · 2026-11-30 UTC · pending detached attestation

The [January 2018 lesson](https://www.loper-os.org/?p=2105) was captured at
04:02:53 UTC. The [original patch](https://www.loper-os.org/pub/ffa/ffa_ch6_simplest_rsa.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch6_simplest_rsa.vpatch.asciilifeform.sig)
and the [Keccak-V patch](https://www.loper-os.org/pub/ffa/ffa_ch6_simplest_rsa.kv.vpatch)
and [seal](https://www.loper-os.org/pub/ffa/ffa_ch6_simplest_rsa.kv.vpatch.asciilifeform.sig)
follow their respective Chapter 5 editions. The [source manifest](sources.sha256)
identifies the retrieved bytes. Historical witnesses stayed in the laboratory.
Both publisher seals validated and rejected altered patch bytes. The two
linear bootstraps verified the three preimage and postimage declarations in
each edition and produced identical trees. The unchanged build failed at
body-level inlining directives. The established isolated GNAT 12 compatibility
edit produced a release calculator with no ELF interpreter or dynamic section.

## Demonstration and independent check

The [checker](../../../instruments/ffa-laboratory/check_rsa.py) extracts the
publisher's RSA public integers and the original Chapter 6 signature MPI
directly from the acquired packets. It then runs the FFACalc exponentiation
operator on those values. Python independently computes the public RSA
operation, recomputes SHA-512 over the patch bytes plus the v4 signature
header, hashed subpackets and trailer, and constructs the full PKCS #1 v1.5
encoded representative. All 256 output bytes agree. An appended LF changes
the expected representative and the comparison rejects it. GnuPG separately
validates the detached seal. The fixture reader handles the packet layout of
these witnesses. General OpenPGP parsing and trust evaluation remain open.

The release calculator completed the 2048-bit public operation in 22.470 s
on this host. Twenty-three pairs of modular multiplication and exponentiation
also matched Python at 256 bits, including even moduli and zero exponents.
Both modular operators rejected modulus zero. Multiplication by zero
succeeded, confirming the Chapter 5 erratum. [Execution log](verification.log)

## Arithmetic explanation and edge case

Modular multiplication zero-extends the modulus and reduces the full
double-width product. For exponentiation, after consuming the lowest
`i` exponent bits, the accumulator represents
`base^(exponent mod 2^i) mod modulus` and the working base represents
`base^(2^i) mod modulus`. Conditional selection applies the current
bit and squaring gives the next working base. Processing the full
declared width establishes the residue for modulus greater than one.
The source-level schedule is fixed by width. Timing independence is
unmeasured.

The distinct case `7^0 mod 1` returned one while Python returned zero.
The initial accumulator is one, and zero exponent bits preserve it.
Initializing to `1 mod modulus` would satisfy the invariant at modulus
one. The archived evidence preserves the recovered behavior.

## Reproduction

Run from the repository root with `lab` set to the witness directory and
`calc` set to the compiled Chapter 6 calculator.

```sh
patch="$lab/ffa_ch6_simplest_rsa.vpatch"
python3 instruments/ffa-laboratory/check_rsa.py "$calc" "$patch" \
  "$patch.asciilifeform.sig" "$lab/pgp.asc"
```

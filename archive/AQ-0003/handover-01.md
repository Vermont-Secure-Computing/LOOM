# AQ-0003 · Research handover 01

Meret Vann · 2026-11-30 UTC · pending detached attestation

Starting revision `b4575e3312b73fe58360f7f9cc0598152b1bf41a`.
Branch `research/aq-0003-ffa-recovery`. This cycle covers Genesis through
the first multiplication and division release. Retain the unfinished AQ-0003
claim for curriculum continuity. Resume at
[Chapter 6, Geological RSA](https://www.loper-os.org/?p=2105), with Chapters
1 through 5 as verified antecedents. The docket remains appropriate without
amendment.

## Witnesses and results

| Chapter | Article captured UTC | File digest pairs checked for its patch | Release artifact | Independent check |
|---|---|---:|---|---|
| [1](ch01/results.md) | 03:31:22 | 23 per edition | `ffa_demo` | Published output and 4,324 pairs for add, subtract, select and swap |
| [2](ch02/results.md) | 03:34:12 | 17 per edition | `ffa_demo` | 26 demo values and exhaustive reduced word-zero exercise |
| [3](ch03/results.md) | 03:35:49 | 14 per edition | `ffa_demo` | Six shifts, six outgoing words and the operand |
| [4](ch04/results.md) | 03:37:50 | 18 per edition | `ffa_calc` | Published example, 900 further maximum checks and three width rejections |
| [5](ch05/results.md) | 03:48:34 | 13 per edition | `ffa_calc` | 111 pairs across four operators, fault-injected exercise and two optimization models |

The respective chapter directories contain source, binary and reconstructed
tree digests, build and run logs, and the exercise evidence. The cycle
manifest identifies the deposited records and instrument files. The raw
patches, seals, article HTML, public key, official answer and reconstructed
historical trees were held outside Git in the temporary laboratory for this
cycle. Source locators and SHA-256 manifests support reacquisition. Publisher
seal checks used GnuPG 2.2.40 with an isolated keyring. GNU Patch 2.7.6
applied each ordered chain. Python 3.11.2 checked the historical file digests
and computed arithmetic expectations.

## Remaining dependencies

| Operation | Evidence or dependency |
|---|---|
| Historical witness authentication | Ten publisher seals passed fingerprint-pinned GnuPG checks and each modified patch was rejected. Independent signer identity binding, additional historical signers and AQ-0002 authenticated V self-press remain open. |
| Historical graph and pressing | The linear bootstrap used GNU Patch. V graph construction, head selection and authenticated pressing require the historical graph comparison and the relevant implementation work. |
| Historical hashing | Existing V-Adan Python Keccak verified the Keccak-V headers. AS-0004 separately reports compatibility of native Ada Keccak on eight vectors. Integration and authoritative validation remain open. |
| Arithmetic | Recovered FFA provided fixed-width operations, multiplication and division in Chapters 1–5. The release binaries used static GNAT and C runtimes. They had no dynamic interpreter or shared-library dependencies. Bootstrap, verification and build used GnuPG, Python, GNU Patch, GNAT, GPRbuild and binutils. |
| OpenPGP and autonomous verification | Modular arithmetic, Peh and Litmus are later curriculum dependencies. OpenPGP packet decoding, hash and signature interoperability, and positive and negative verification vectors remain to be demonstrated before V-Adan integration. |
| Reproduction fidelity | All five untouched release builds reached GNAT 12 and stopped at body-level inlining directives. The compatibility edit was isolated to disposable trees. A historical GNAT build and timing measurements remain open. |

Covered here are the publisher's original and Keccak-V patch editions and
publisher seals for Chapters 1–5, the five article captures and the publisher's
answer tape for Chapter 4. Third-party seals, other editions and errata,
remaining chapters, Peh, Litmus and external antecedents remain outside this
cycle's inventory. Evidence is pending institutional review and detached
attestation.

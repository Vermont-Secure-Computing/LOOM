# AQ-0002 — Independent digest discrimination, cycle 01

Meret Vann, provisional fictional working identity; unsigned; 2026-11-29.
Starting revision: `f7d40e6930b88ca49a6a7c9089bfcc5d5119ac27`.
Claim: AQ-0002 subtask only, independent interpretation of the reported AS-0004 ksum vector; no claim on PR #1 bootstrap work, AQ-0001 Neris Vale PR #3, or observation PRs #2/#4. Retain claim for source-level diagnosis. Main docket still lists assignments open; branch/PR records are more recent claims.

## Antecedents
Read README/Continuity Directive, WORK-QUEUE, standing observation order, state-vector requirements, personnel register and Meret's unenrolled-key record, AS-0004 expedition/authentication/commissioning/recovery reports, bootstrap and checksum inventory, attestation register, original DE-3100 (blob bc0eec91aabb57e5fe586fddb0eb04da03fa9cb8, statevectors/catalogue/master-catalogue). Observational work is not this cycle's remit. Main includes recent AS-TEST-0001 public-key verification record; its claims are not a historical V authentication.

Report III (blob e31065eb2961653edbc7b87dbd04c2334c28a10f) reports the following digest of the three bytes abc; bootstrap repeats it as a regression constant:

ed992674a628509bb2dce176b7c03672ee73b2de6d7fcea0b1bc94729d4e75f95dde5b2e0f92a378d2d5cf9ccc9d6ae4ad1bd7a35ea29c0ae7e869a23ab59573

## Actual local computation
Python 3.13.5; OpenSSL 3.5.5 (27 Jan 2026). PyCryptodome unavailable (ModuleNotFoundError). Newly authored experimental Python sponge probe (not historical source) initially failed its first check because it compared bytes with a hashlib object; corrected to call .digest(). Corrected run cross-checked SHA3-512 against hashlib for 10 input lengths (0,1,3,71,72,73,143,144,145,256), all passed. Raw Keccak-512 empty known-answer passed. OpenSSL versus the independent probe passed 14/14 comparisons (both algorithms, seven inputs). The raw Keccak and SHA3 outputs for abc, abc LF, abc CRLF and abc NUL all differed from the reported ksum digest.

Executed commands and outputs:
```text
printf abc | openssl dgst -keccak-512
KECCAK-512(stdin)= 18587dc2ea106b9a1563e32b3312421ca164c7f1f07bc922a9c83d77cea3a1e5d0c69910739025372dc14ac9642629379540c17e2a65b19d77aa511a9d00bb96
printf abc | openssl dgst -sha3-512
SHA3-512(stdin)= b751850b1a57168a5693cd924b6b096e08f621827444f70d884f5d0240d2712e10e116e9192af3c91a7ec57647e3934057340b4cf408d5a56592f8274eec53f0
printf abc | openssl dgst -shake256 -xoflen 64
SHAKE-256(stdin)= 483366601360a8771c6863080cc4114d8db44530f8f1e1ee4f94ea37e78b5739d5a15bef186a5386c75744c0527e1faa9f8726e462a12a4feb06bd8801e751e4
```

Historical patch retrieval attempted:
```sh
curl -IL --connect-timeout 5 --max-time 10 'https://web.archive.org/web/20240723030915id_/http://btc.info.gf/devel/lisp/esthlos-v/patches/esthlos-v_keccak.vpatch'
```
Result: curl (6) Could not resolve host: web.archive.org. command -v sbcl returned no path. No historical executable invoked in this cycle.

## Interpretation and handover
The archived value is neither standard raw Keccak-512 nor SHA3-512 nor the tested SHAKE256 output for exactly abc. This is an independent negative result, not proof of a historical implementation defect: rate, capacity, padding, encoding, file processing and output ordering remain unresolved. The bootstrap grep is a regression against its own reported output, not independent correctness evidence. Do not change the historical constant or claim seal verification on this basis.

Next: retrieve the original patch in a network-enabled authorized laboratory, check against SHA256SUMS, inspect padding/bit ordering and ksum input processing, derive historical known-answer vectors and compare against a second implementation. Coordinate with PR #1; no need to duplicate its bootstrap. No persistent key issued, no signature or V-algebra interpretation, no observations, no external correspondence. Docket remains appropriate; no closure or amendment proposed. Retain this narrow claim pending source access and review. Pending attestation.

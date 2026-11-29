# Experimental detached signatures

AQ-0001 prototype, schema `loom.experimental-attestation.v1`. The schema identifies a newly authored laboratory format. Meret Vann's Report III is the acceptance-test artifact. The tests generate disposable keys and remove the temporary keyrings after use. Institutional issuance requires authenticated V-algebra semantics, enrolled keys under AQ-0007, and independent review.

## Canonical payload

The signed bytes are one JSON object in UTF-8 without BOM, followed by one LF. Sort the ASCII field names lexically and omit whitespace outside strings. Emit Unicode directly without normalization. Escape quotation marks and backslashes in JSON strings. Reject ASCII control characters and unpaired surrogates. Strings must contain a non-whitespace character. Both arrays must contain at least one string, and their order is significant. Input must match its canonical encoding byte for byte, including the final LF. The complete payload limit is 64 KiB.

| Field | Value |
| --- | --- |
| `schema` | `loom.experimental-attestation.v1` |
| `suite` | `openpgp-sha256-binary-document` |
| `artifact_sha256` | 64 lowercase hexadecimal digits identifying the raw artifact bytes |
| `signer` | Claimed signer label |
| `signer_fingerprint` | 40 uppercase hexadecimal digits identifying the primary OpenPGP v4 key |
| `attestation_byte` | `null` for an unknown historical byte, or integer 0–255 for opaque test input |
| `operation`, `outcome` | Strings describing the stated operation and outcome |
| `evidence`, `instruments` | Ordered lists of evidence locators and instrument names or versions |

GnuPG signs the canonical manifest with OpenPGP SHA-256 binary-document class `00`, emitting a detached signature. The artifact has its own SHA-256 identity. Neither the signature nor the Git revision contributes to that identity. Verification checks the artifact digest, canonical manifest, signature class and hash, and the externally supplied primary fingerprint against GnuPG's machine-readable status. A signing subkey can verify through its bound primary key. The public keyring must be provisioned with the pinned key and current revocation information through trusted custody. The signer label and stated outcome remain claims made in the payload. See [GnuPG status format](https://github.com/gpg/gnupg/blob/gnupg-2.4.7/doc/DETAILS).

## Reproduce the experiment

Run from the repository root on a system with Python 3.11+ and GnuPG. The test host must allow the local GnuPG agent socket. The workflow records its instrument versions.

```sh
python3 -B -m unittest discover -s attestations/tests -v
```

For a separate trial, use pre-provisioned off-repository GnuPG homes for signing and verification and a temporary output directory. Set `FPR` to the independently pinned primary fingerprint of the trial key.

```sh
artifact=archive/AS-0004/recovery-03.md
python3 attestations/detached.py prepare "$artifact" \
  --signer 'Disposable laboratory key' --signer-fingerprint "$FPR" \
  --operation inspection --outcome 'Trial payload' \
  --evidence "$artifact" --instrument GnuPG > "$TRIAL_DIR/manifest.json"
python3 attestations/detached.py sign "$artifact" "$TRIAL_DIR/manifest.json" \
  --homedir "$SIGNING_HOME" > "$TRIAL_DIR/manifest.sig"
python3 attestations/detached.py verify "$artifact" "$TRIAL_DIR/manifest.json" \
  "$TRIAL_DIR/manifest.sig" --homedir "$PUBLIC_HOME" --expect-fingerprint "$FPR"
```

The three inputs to verification are the original artifact, exact manifest bytes and detached signature. They can be moved independently of Git.

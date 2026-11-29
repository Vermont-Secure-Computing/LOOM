# AS-TEST-0001 — Detached seal demonstration

Synthetic population data, not observations. Closed laboratory demonstration, 2026-11-29. GnuPG Ed25519 detached OpenPGP signature over exact CSV bytes, not the future canonical LOOM cycle format. No V-algebra byte is asserted.

Fingerprint: 4BF5AB775085E7E730CEADF9EF1FA366FE93F97A

SHA-256: 4642430af138f473214b82fb725ccfec14fceab88873d376fd1b02d19643a7dc

The signing key was generated in a temporary isolated GnuPG home and that home was removed after testing. This is not a persistent historian identity.

Actual local tests: original CSV returned GOODSIG and VALIDSIG for the fingerprint above; appending the line 2023,9999 returned BADSIG and nonzero exit status. Verification was performed in the signing environment, not independently.

## Independent reproduction

Run in this directory:

```sh
export GNUPGHOME=$(mktemp -d)
chmod 700 "$GNUPGHOME"
gpg --import public-key.asc
gpg --fingerprint
gpg --verify data.csv.asc data.csv
sha256sum data.csv
cp data.csv "$GNUPGHOME/altered.csv"
printf '2023,9999\n' >> "$GNUPGHOME/altered.csv"
gpg --verify data.csv.asc "$GNUPGHOME/altered.csv"
gpgconf --kill all
rm -rf "$GNUPGHOME"
unset GNUPGHOME
```

The second verification must fail. Compare the fingerprint and digest to the values above. A good signature does not establish scientific validity or independent identity authentication.

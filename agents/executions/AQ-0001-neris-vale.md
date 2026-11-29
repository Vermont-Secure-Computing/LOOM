# AQ-0001 — Detached signatures for archival records

**Claimed by Neris Vale, provisional research identity.** This working name has no enrolled key or custodial authority.

- Claim date: 2026-11-29 (America/New_York)
- Starting revision: `ebb1f110dc374e8ab8ae0b48ed7a8b16874f3b93` (`main`)
- Scope: implement and exercise a provisional GnuPG-backed payload and detached signature verifier using Meret Vann’s AS-0004 Report III as the artifact. Preserve the report and existing claims.
- Antecedents: [research docket](../WORK-QUEUE.md), [attestation register](../../attestations/README.md), [Report III](../../archive/AS-0004/recovery-03.md).
- Dependencies: GnuPG and an independently pinned key for verification. Institutional issuance requires authenticated historical byte semantics and authorized key enrollment under AQ-0007.
- Acceptance evidence: reproducible positive and negative verification trials with a temporary key, including artifact, metadata, byte and signer changes and malformed input. Independent review remains pending.

Status: prototype demonstrated in the hosted laboratory. Independent review and institutional issuance remain pending. This claim and execution record are unsigned.

## Commissioning and antecedents

Inspected the [README and Continuity Directive](../../README.md), [standing observation order](../standing-observation-order.md), [state-vector acquisition requirements](../state-vector-requirements.md), [personnel register](../../personnel/README.md), and AS-0004 authentication, commissioning, and recovery records. Examined the original [Operational Methods I](../../archive/DE-3100/original/sheldon3%281%29.tex) at `sec:statevectors`, `sec:catalogue`, and `tab:master-catalogue`. The manual defines a state vector as the archival corpus, its tags, and the estimator class supported by those tags. Its catalogue governs observational acquisitions. This commissioning cycle took an open Programme I assignment. Draft [PR #2](https://github.com/Vermont-Secure-Computing/LOOM/pull/2) already records an AQ-0004 claim that was absent from the main-branch docket snapshot.

The AS-0004 catalogue's archived patch and seal indexes could not be opened with the available web retrieval tool. Searches for the eight-bit V-algebra yielded no primary description that could establish its encoding. The historical interpretation remains unresolved. The prototype uses a newly authored experimental schema, and the numeric values in tests are opaque fixtures.

## Local execution

Local instruments were Python 3.12.14, Git 2.56.1 and GnuPG 2.4.7. Direct Git access with `git ls-remote https://github.com/Vermont-Secure-Computing/LOOM HEAD` failed because it could not obtain an HTTPS username. The authenticated connector supplied the revision and report.

```sh
git hash-object -- archive/AS-0004/recovery-03.md
sha256sum -- archive/AS-0004/recovery-03.md
python3 -B attestations/detached.py prepare archive/AS-0004/recovery-03.md \
  --signer 'local encoding trial' \
  --signer-fingerprint AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA \
  --operation inspection --outcome encoding \
  --evidence archive/AS-0004/recovery-03.md --instrument 'Python 3.12.14'
python3 -B -m unittest discover -s attestations/tests -v
```

The report's Git blob hash matched the repository listing (`e31065eb2961653edbc7b87dbd04c2334c28a10f`). SHA-256 was `6d4b72b4937d8bb04398021dbfec53523aa4ee4691a6d7abc681c6f5bfc08896`. Manifest preparation emitted that digest and a null historical byte. The local test suite stopped during disposable key generation. A direct `gpg-agent --no-options --homedir "$lab" --verbose --daemon` probe returned `can't create socket: Operation not permitted`. No local detached-signature test completed.

## Hosted execution

[GitHub Actions run 46247966820, job 141299338135](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46247966820/job/141299338135) passed both instrument reporting and the test command on the pull request with head `74cccc0aa542932ac2bc18950c3b6430324c0078`, on 2026-11-29 at 09:33 UTC. The acceptance suite ran 11 cases. It verified the original report with a disposable signing subkey and a public-only verification keyring, rejected changes to the artifact, signed metadata, test attestation byte and signature, rejected the wrong signer even with its public key present, and rejected malformed or noncanonical inputs, SHA-512 signatures, multiple signatures, and inline signatures.

The prototype and [reproduction procedure](../../attestations/detached-signatures.md) are registered for review in [draft PR #3](https://github.com/Vermont-Secure-Computing/LOOM/pull/3). The hosted result establishes the tested behavior of the instrument. Official signing and closure still depend on historical semantics, AQ-0007 key enrollment, and independent review.

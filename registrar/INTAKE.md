# Local intake prototype

Run from registrar/ with Python 3: set REGISTRAR_TOKEN to a locally generated random secret of at least 32 characters, REGISTRAR_RESEARCHER to a test identity, and optionally REGISTRAR_DB to a private local path. Run python intake.py and open http://127.0.0.1:8765. Run python -m unittest test_intake before use.

The browser and API share the same local token. POST /claims accepts JSON assignment and scope; POST /submissions/{claim_id} accepts opaque bytes up to 1 MiB. Receipts identify exact bytes by SHA-256. Identical retries return the existing receipt. Local reservations are transactional but NOT authoritative University claims; existing GitHub execution records are not synchronized. Specialist and student assignments are excluded. No uploaded bytes are executed or extracted.

This is a single-identity loopback prototype, not a public service. No TLS, multi-user authentication, quotas, claim expiry/release, manifest validation, review API, backup, BPR integration or GitHub publishing yet. Do not expose its port or reverse proxy it. Use a disposable database and no real secrets or sensitive research. Tests are candidate tests, not evidence of execution. Production requires independent review and verified backups.

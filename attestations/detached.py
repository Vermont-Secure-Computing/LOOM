"""Experimental detached signatures for LOOM archival manifests."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

SCHEMA = "loom.experimental-attestation.v1"
SUITE = "openpgp-sha256-binary-document"
MAX_MANIFEST_BYTES = 65536
FINGERPRINT = re.compile(r"[0-9A-F]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
TEXT_FIELDS = ("signer", "operation", "outcome")
LIST_FIELDS = ("evidence", "instruments")
FIELDS = {
    "schema", "suite", "artifact_sha256", "signer_fingerprint",
    "attestation_byte", *TEXT_FIELDS, *LIST_FIELDS,
}


def validate_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("metadata strings must be nonempty")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise ValueError("metadata strings must omit ASCII control characters")
    value.encode("utf-8")  # Reject unpaired surrogate escapes.


def canonical_bytes(manifest):
    if not isinstance(manifest, dict) or manifest.keys() != FIELDS:
        raise ValueError("unexpected manifest fields")
    if manifest["schema"] != SCHEMA or manifest["suite"] != SUITE:
        raise ValueError("unknown experimental schema or signature suite")
    artifact_digest = manifest["artifact_sha256"]
    if not isinstance(artifact_digest, str) or not SHA256.fullmatch(artifact_digest):
        raise ValueError("artifact_sha256 must contain 64 lowercase hexadecimal digits")
    fingerprint = manifest["signer_fingerprint"]
    if not isinstance(fingerprint, str) or not FINGERPRINT.fullmatch(fingerprint):
        raise ValueError("signer_fingerprint must be a full uppercase v4 fingerprint")
    byte = manifest["attestation_byte"]
    if byte is not None and (type(byte) is not int or not 0 <= byte <= 255):
        raise ValueError("attestation_byte must be null or an integer from 0 to 255")
    for field in TEXT_FIELDS:
        validate_text(manifest[field])
    for field in LIST_FIELDS:
        entries = manifest[field]
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"{field} must be a nonempty list")
        for entry in entries:
            validate_text(entry)

    encoded = (json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":")) + "\n").encode("utf-8")
    if len(encoded) > MAX_MANIFEST_BYTES:
        raise ValueError("manifest exceeds 64 KiB")
    return encoded


def read_manifest(path):
    with path.open("rb") as stream:
        payload = stream.read(MAX_MANIFEST_BYTES + 1)
    if len(payload) > MAX_MANIFEST_BYTES:
        raise ValueError("manifest exceeds 64 KiB")
    manifest = json.loads(payload.decode("utf-8"))
    if canonical_bytes(manifest) != payload:
        raise ValueError("manifest is not in canonical form")
    return manifest, payload


def artifact_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def gpg(homedir, arguments, payload):
    return subprocess.run(
        ["gpg", "--no-options", "--homedir", str(homedir.resolve()), "--batch",
         "--no-tty", "--no-auto-key-retrieve", "--no-auto-key-import", *arguments],
        input=payload, capture_output=True, check=False,
    )


def sign(homedir, manifest, payload):
    result = gpg(homedir, [
        "--local-user", manifest["signer_fingerprint"], "--digest-algo", "SHA256",
        "--no-textmode", "--output", "-", "--detach-sign", "--", "-",
    ], payload)
    if result.returncode or not result.stdout:
        raise ValueError(f"GnuPG detached signing failed (exit {result.returncode})")
    return result.stdout


def verify(homedir, signature, expected_fingerprint, payload):
    result = gpg(homedir, [
        "--status-fd", "1", "--verify", "--",
        str(signature.resolve()), "-",
    ], payload)
    statuses = [
        line.removeprefix(b"[GNUPG:] ").split()
        for line in result.stdout.splitlines() if line.startswith(b"[GNUPG:] ")
    ]
    names = [fields[0] for fields in statuses if fields]
    if (result.returncode or names.count(b"NEWSIG") != 1
            or names.count(b"GOODSIG") != 1 or names.count(b"VALIDSIG") != 1
            or b"PLAINTEXT" in names):
        raise ValueError("GnuPG did not report exactly one good detached signature")
    valid = next(fields for fields in statuses if fields and fields[0] == b"VALIDSIG")
    # GnuPG DETAILS: VALIDSIG ends with hash ID, signature class, primary fingerprint.
    if len(valid) != 11 or valid[8:10] != [b"8", b"00"]:
        raise ValueError("signature is outside the SHA-256 binary-document suite")
    if valid[10] != expected_fingerprint.encode("ascii"):
        raise ValueError("signature did not come from the pinned primary key")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    prepare = commands.add_parser("prepare", help="write a canonical trial manifest to stdout")
    prepare.add_argument("artifact", type=Path)
    prepare.add_argument("--signer-fingerprint", required=True)
    prepare.add_argument("--signer", required=True)
    prepare.add_argument("--operation", required=True)
    prepare.add_argument("--outcome", required=True)
    prepare.add_argument("--evidence", action="append", required=True)
    prepare.add_argument("--instrument", action="append", required=True)
    prepare.add_argument("--attestation-byte", type=int, help="opaque test value only")

    signing = commands.add_parser("sign", help="write a detached signature to stdout")
    verification = commands.add_parser("verify", help="check artifact, manifest and signature")
    for command in (signing, verification):
        command.add_argument("artifact", type=Path)
        command.add_argument("manifest", type=Path)
        command.add_argument("--homedir", type=Path, required=True)
    verification.add_argument("signature", type=Path)
    verification.add_argument("--expect-fingerprint", required=True)

    args = parser.parse_args()
    try:
        digest = artifact_digest(args.artifact)
        if args.command == "prepare":
            sys.stdout.buffer.write(canonical_bytes({
                "schema": SCHEMA,
                "suite": SUITE,
                "artifact_sha256": digest,
                "signer": args.signer,
                "signer_fingerprint": args.signer_fingerprint,
                "attestation_byte": args.attestation_byte,
                "operation": args.operation,
                "outcome": args.outcome,
                "evidence": args.evidence,
                "instruments": args.instrument,
            }))
            return 0

        manifest, payload = read_manifest(args.manifest)
        if digest != manifest["artifact_sha256"]:
            raise ValueError("artifact digest mismatch")
        if args.command == "sign":
            sys.stdout.buffer.write(sign(args.homedir, manifest, payload))
            return 0

        if not FINGERPRINT.fullmatch(args.expect_fingerprint):
            raise ValueError("expected fingerprint must be a full uppercase v4 fingerprint")
        if args.expect_fingerprint != manifest["signer_fingerprint"]:
            raise ValueError("manifest signer does not match the pinned primary key")
        verify(args.homedir, args.signature, args.expect_fingerprint, payload)
        print(f"Verified experimental signature for SHA-256 {digest} "
              f"with primary key {args.expect_fingerprint}.")
        return 0
    except (OSError, ValueError, RecursionError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

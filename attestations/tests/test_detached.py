"""Exercise the CLI with Report III and disposable, unenrolled keys."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "attestations/detached.py"
REPORT = ROOT / "archive/AS-0004/recovery-03.md"
REPORT_SHA256 = "6d4b72b4937d8bb04398021dbfec53523aa4ee4691a6d7abc681c6f5bfc08896"


class DetachedSignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lab = TemporaryDirectory(prefix="loom-aq1-")
        cls.addClassCleanup(lab.cleanup)
        cls.lab = Path(lab.name)
        cls.signing = cls.lab / "signing"
        cls.public = cls.lab / "public"
        for home in (cls.signing, cls.public):
            home.mkdir(mode=0o700)
            cls.addClassCleanup(cls.stop_agent, home)
        cls.first = cls.generate_key("LOOM disposable signer A", "cert")
        cls.run_gpg(cls.signing, "--pinentry-mode", "loopback", "--passphrase", "",
                    "--quick-add-key", cls.first, "rsa2048", "sign", "1d")
        cls.second = cls.generate_key("LOOM disposable signer B", "sign")
        keys = cls.run_gpg(cls.signing, "--export", cls.first, cls.second)
        cls.run_gpg(cls.public, "--import", payload=keys)
        cls.payload = cls.cli(
            "prepare", REPORT, "--signer", "LOOM disposable signer A",
            "--signer-fingerprint", cls.first, "--operation", "inspection",
            "--outcome", "test fixture only", "--evidence", REPORT.relative_to(ROOT),
            "--instrument", "GnuPG", "--attestation-byte", "42",
        ).stdout
        cls.manifest = cls.lab / "manifest.json"
        cls.manifest.write_bytes(cls.payload)
        cls.signature = cls.lab / "manifest.sig"
        cls.signature.write_bytes(cls.cli(
            "sign", REPORT, cls.manifest, "--homedir", cls.signing
        ).stdout)

    @staticmethod
    def stop_agent(home):
        subprocess.run(["gpgconf", "--homedir", str(home), "--kill", "gpg-agent"],
                       capture_output=True, check=False)

    @staticmethod
    def run_gpg(home, *arguments, payload=None):
        result = subprocess.run(
            ["gpg", "--no-options", "--homedir", str(home), "--batch", *arguments],
            input=payload, capture_output=True, check=False,
        )
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace"))
        return result.stdout

    @classmethod
    def generate_key(cls, label, usage):
        cls.run_gpg(cls.signing, "--pinentry-mode", "loopback", "--passphrase", "",
                    "--quick-generate-key", label, "rsa2048", usage, "1d")
        listing = cls.run_gpg(cls.signing, "--with-colons", "--fingerprint", label)
        return next(line.split(":")[9] for line in listing.decode().splitlines()
                    if line.startswith("fpr:"))

    @staticmethod
    def cli(*args, check=True):
        return subprocess.run([sys.executable, str(TOOL), *map(os.fspath, args)],
                              capture_output=True, check=check)

    def verify(self, *, artifact=REPORT, manifest=None, signature=None, fingerprint=None):
        return self.cli("verify", artifact, manifest or self.manifest,
                        signature or self.signature, "--homedir", self.public,
                        "--expect-fingerprint", fingerprint or self.first, check=False)

    def write(self, suffix, contents):
        path = self.lab / (self._testMethodName + suffix)
        path.write_bytes(contents)
        return path

    def changed_manifest(self, **changes):
        fields = json.loads(self.payload)
        fields.update(changes)
        return self.write(".json", (json.dumps(fields, sort_keys=True,
                                                separators=(",", ":")) + "\n").encode())

    def assert_rejected(self, result, reason):
        self.assertEqual(result.returncode, 1, result)
        self.assertIn(reason.encode(), result.stderr)

    def test_report_signature_verifies_with_public_key_only(self):
        self.assertEqual(json.loads(self.payload)["artifact_sha256"], REPORT_SHA256)
        self.assertEqual(self.run_gpg(self.public, "--list-secret-keys"), b"")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertIn(REPORT_SHA256.encode(), result.stdout)

    def test_changed_artifact_is_rejected(self):
        artifact = self.write(".md", REPORT.read_bytes() + b"\n")
        self.assert_rejected(self.verify(artifact=artifact), "artifact digest mismatch")

    def test_changed_metadata_is_rejected(self):
        manifest = self.changed_manifest(outcome="substituted outcome")
        self.assert_rejected(self.verify(manifest=manifest), "one good detached signature")

    def test_changed_attestation_byte_is_rejected(self):
        manifest = self.changed_manifest(attestation_byte=43)
        self.assert_rejected(self.verify(manifest=manifest), "one good detached signature")

    def test_changed_signature_is_rejected(self):
        contents = bytearray(self.signature.read_bytes())
        contents[-1] ^= 1
        signature = self.write(".sig", contents)
        self.assert_rejected(self.verify(signature=signature), "one good detached signature")

    def test_malformed_signature_is_rejected(self):
        signature = self.write(".sig", b"invalid OpenPGP input")
        self.assert_rejected(self.verify(signature=signature), "one good detached signature")

    def test_wrong_signer_is_rejected_even_if_in_keyring(self):
        sig = self.run_gpg(self.signing, "--local-user", self.second, "--digest-algo",
                           "SHA256", "--output", "-", "--detach-sign", payload=self.payload)
        signature = self.write(".sig", sig)
        self.assert_rejected(self.verify(signature=signature), "pinned primary key")
        self.assert_rejected(self.verify(fingerprint=self.second),
                             "manifest signer does not match")

    def test_malformed_or_noncanonical_manifest_is_rejected(self):
        malformed = (
            (b"{", "Expecting property name"),
            (self.payload + b"\n", "not in canonical form"),
            (b'{"attestation_byte":42,' + self.payload[1:], "not in canonical form"),
        )
        for payload, reason in malformed:
            with self.subTest(reason=reason):
                self.assert_rejected(self.verify(manifest=self.write(".json", payload)), reason)
        manifest = self.changed_manifest(attestation_byte=True)
        self.assert_rejected(self.verify(manifest=manifest), "attestation_byte must be")

    def test_different_digest_suite_is_rejected(self):
        sig = self.run_gpg(self.signing, "--local-user", self.first, "--digest-algo",
                           "SHA512", "--output", "-", "--detach-sign", payload=self.payload)
        self.assert_rejected(self.verify(signature=self.write(".sig", sig)),
                             "outside the SHA-256 binary-document suite")

    def test_multiple_signatures_are_rejected(self):
        sig = self.signature.read_bytes()
        signature = self.write(".sig", sig + sig)
        self.assert_rejected(self.verify(signature=signature), "one good detached signature")

    def test_inline_signature_is_rejected(self):
        sig = self.run_gpg(self.signing, "--local-user", self.first, "--digest-algo",
                           "SHA256", "--output", "-", "--sign", payload=self.payload)
        self.assert_rejected(self.verify(signature=self.write(".sig", sig)),
                             "one good detached signature")


if __name__ == "__main__":
    unittest.main()

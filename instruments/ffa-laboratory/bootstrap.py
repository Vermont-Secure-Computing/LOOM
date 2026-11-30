"""Verify publisher seals and V file digests, then bootstrap with GNU Patch."""

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v-adan"))
from reference import digest as keccak

FINGERPRINT = "17215D118B7239507FAFED98B98228A001ABFFC7"
HEADER = re.compile(rb"^(--- a|\+\+\+ b)/([A-Za-z0-9_./-]+) (false|[0-9a-f]{128})$", re.M)


def verify(gpg, seal, patch, expected_status):
    result = subprocess.run(
        [*gpg, "--status-fd", "1", "--verify", str(seal), str(patch)],
        capture_output=True, text=True,
    )
    statuses = [line.split()[1:] for line in result.stdout.splitlines()
                if line.startswith("[GNUPG:] ")]
    for status in statuses:
        if status[0] in ("VALIDSIG", "BADSIG", "TRUST_UNDEFINED"):
            print(" ".join(status), flush=True)
    valid = [status[1] for status in statuses if status[0] == "VALIDSIG"]
    if expected_status == "VALIDSIG":
        if result.returncode or valid != [FINGERPRINT]:
            raise RuntimeError(result.stderr)
    elif not result.returncode or valid or not any(s[0] == "BADSIG" for s in statuses):
        raise RuntimeError("changed patch did not produce BADSIG")


def check_files(tree, entries, hash_bytes):
    for name, expected in entries:
        path = tree / name
        actual = hash_bytes(path.read_bytes()) if path.is_file() else "false"
        if actual != expected:
            raise ValueError(f"{name}: expected {expected}, observed {actual}")


def apply(tree, patch):
    data = patch.read_bytes()
    headers = HEADER.findall(data)
    preimages = []
    postimages = []
    for index in range(0, len(headers), 2):
        (before, left, old), (after, right, new) = headers[index:index + 2]
        name = PurePosixPath(left.decode())
        if before != b"--- a" or after != b"+++ b" or left != right:
            raise ValueError("unexpected patch header pair")
        if name.parts[0] not in ("ffa", "ffacalc") or ".." in name.parts:
            raise ValueError(f"unexpected patch path {name}")
        preimages.append((name, old.decode()))
        postimages.append((name, new.decode()))
    if not headers or len(headers) != 2 * len(re.findall(rb"^diff ", data, re.M)):
        raise ValueError("unexpected patch header count")
    hash_bytes = keccak if patch.name.endswith(".kv.vpatch") else (
        lambda content: hashlib.sha512(content).hexdigest()
    )
    check_files(tree, preimages, hash_bytes)
    subprocess.run(
        ["patch", "--batch", "--forward", "--fuzz=0", "-p1", "-d", str(tree)],
        input=data, check=True,
    )
    check_files(tree, postimages, hash_bytes)
    print(f"Verified {len(preimages)} preimages and {len(postimages)} postimages", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=Path)
    parser.add_argument("work", type=Path, help="new temporary laboratory directory")
    parser.add_argument("patches", nargs="+", type=Path, help="one edition, in ancestry order")
    args = parser.parse_args()
    args.work.mkdir(mode=0o700)
    ring = args.work / "keyring"
    ring.mkdir(mode=0o700)
    tree = args.work / "tree"
    tree.mkdir()
    gpg = ["gpg", "--no-options", "--batch", "--no-autostart", "--homedir", str(ring)]
    subprocess.run([*gpg, "--import", str(args.key)], check=True)
    for patch in args.patches:
        seal = patch.with_name(patch.name + ".asciilifeform.sig")
        print(patch.name, flush=True)
        verify(gpg, seal, patch, "VALIDSIG")
        corrupted = args.work / "changed.vpatch"
        corrupted.write_bytes(patch.read_bytes() + b"\n")
        verify(gpg, seal, corrupted, "BADSIG")
        corrupted.unlink()
        apply(tree, patch)


if __name__ == "__main__":
    main()

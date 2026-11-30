"""Reproduce the FFACalc RSA demonstration on these historical OpenPGP witnesses."""

import argparse
import base64
import hashlib
import random
import subprocess
import time
from pathlib import Path

# DER DigestInfo prefix for SHA-512, followed by the 64-byte digest.
SHA512_INFO = bytes.fromhex("3051300D060960864801650304020305000440")


def first_packet(path, tag):
    """Read the first packet of these old-format, two-byte-length fixtures."""
    lines = path.read_text(encoding="ascii").splitlines()
    separator = lines.index("")
    payload = []
    for line in lines[separator + 1:]:
        if line.startswith(("=", "-----END")):
            break
        payload.append(line)
    data = base64.b64decode("".join(payload), validate=True)
    if len(data) < 3 or data[0] != (0x81 | (tag << 2)):
        raise ValueError(f"unexpected packet header in {path.name}")
    length = int.from_bytes(data[1:3], "big")
    if len(data) < 3 + length:
        raise ValueError(f"truncated packet in {path.name}")
    return data[3:3 + length]


def mpi(data):
    if len(data) < 2:
        raise ValueError("missing MPI length")
    bits = int.from_bytes(data[:2], "big")
    end = 2 + (bits + 7) // 8
    value = int.from_bytes(data[2:end], "big")
    if len(data) < end or value.bit_length() != bits:
        raise ValueError("invalid MPI encoding")
    return value, data[end:]


def digest_payload(data, hashed):
    trailer = b"\x04\xff" + len(hashed).to_bytes(4, "big")
    return hashlib.sha512(data + hashed + trailer).digest()


def encoded_message(digest, size):
    digest_info = SHA512_INFO + digest
    padding_size = size - len(digest_info) - 3
    if padding_size < 8:
        raise ValueError("RSA message too short for SHA-512")
    return b"\x00\x01" + b"\xff" * padding_size + b"\x00" + digest_info


def rsa_inputs(key, seal):
    public = first_packet(key, 6)
    if public[0] != 4 or public[5] != 1:
        raise ValueError("expected a v4 RSA public key")
    n, rest = mpi(public[6:])
    e, rest = mpi(rest)
    if rest or n.bit_length() != 2048:
        raise ValueError("unexpected public key encoding")
    prefix = b"\x99" + len(public).to_bytes(2, "big")
    fingerprint = hashlib.sha1(prefix + public).hexdigest().upper()
    if fingerprint != "17215D118B7239507FAFED98B98228A001ABFFC7":
        raise ValueError("publisher fingerprint mismatch")

    signature = first_packet(seal, 2)
    if signature[:4] != bytes((4, 0, 1, 10)):
        raise ValueError("expected a v4 binary RSA/SHA-512 signature")
    hashed_end = 6 + int.from_bytes(signature[4:6], "big")
    unhashed_end = hashed_end + 2 + int.from_bytes(signature[hashed_end:hashed_end + 2], "big")
    digest_hint = signature[unhashed_end:unhashed_end + 2]
    sig, rest = mpi(signature[unhashed_end + 2:])
    if rest or not 0 < sig < n or len(digest_hint) != 2:
        raise ValueError("unexpected signature encoding")
    return n, e, sig, signature[:hashed_end], digest_hint


def calculate(binary, width, op, *operands):
    tape = "".join(f".{n:X}" for n in operands) + op + "#"
    result = subprocess.run(
        [binary, str(width), "32"], input=tape, text=True,
        capture_output=True, timeout=70,
    )
    output = result.stdout.strip()
    if (result.returncode or result.stderr or len(output) != width // 4
            or not all(c in "0123456789ABCDEF" for c in output)):
        raise ValueError(f"FFACalc failed for {op} at width {width}: {result}")
    return int(output, 16)


def historical(binary, patch, seal, key, repeat):
    n, e, sig, hashed, digest_hint = rsa_inputs(key, seal)
    payload = patch.read_bytes()
    digest = digest_payload(payload, hashed)
    expected = encoded_message(digest, 256)
    if digest[:2] != digest_hint or pow(sig, e, n).to_bytes(256, "big") != expected:
        raise ValueError("Python RSA representative mismatch")
    if expected == encoded_message(digest_payload(payload + b"\n", hashed), 256):
        raise ValueError("changed payload unexpectedly matched")
    for trial in range(1, repeat + 1):
        start = time.perf_counter()
        actual = calculate(binary, 2048, "X", sig, e, n).to_bytes(256, "big")
        elapsed = time.perf_counter() - start
        if actual != expected:
            raise ValueError("FFACalc RSA representative mismatch")
        print(f"RSA-2048 public operation {trial}: {elapsed:.3f} s, "
              "FFACalc, Python pow and SHA-512 encoding agree.", flush=True)
    print("Changed payload rejected by the full encoded-message comparison.")
    print("Recovered encoded-message SHA-256", hashlib.sha256(expected).hexdigest())


def regressions(binary):
    rng = random.Random(6)
    width = 256
    limit = 1 << width
    cases = [(0, 0, 19), (0, 1, 19), (1, 0, 19), (4, 13, 497),
             (3, 1, 1), (limit - 1, limit - 1, limit - 2), (7, 21, 64)]
    cases.extend((rng.randrange(limit), rng.randrange(limit), rng.randrange(1, limit))
                 for _ in range(16))
    for x, y, m in cases:
        if calculate(binary, width, "M", x, y, m) != x * y % m:
            raise ValueError(f"modular multiplication mismatch for {x=}, {y=}, {m=}")
        if calculate(binary, width, "X", x, y, m) != pow(x, y, m):
            raise ValueError(f"modular exponentiation mismatch for {x=}, {y=}, {m=}")
    print(f"{len(cases)} modular products and powers match Python at 256 bits.")
    observed = calculate(binary, width, "X", 7, 0, 1)
    print(f"Exponent zero and modulus one: FFACalc {observed}, Python {pow(7, 0, 1)}.")
    for op in ("M", "X"):
        result = subprocess.run([binary, str(width), "32"], input=f".7.2.0{op}",
                                text=True, capture_output=True, timeout=5)
        if not result.returncode or "Division by Zero" not in result.stdout + result.stderr:
            raise ValueError(f"expected zero-modulus rejection for {op}")
    print("Both modular operators reject modulus zero.")
    result = subprocess.run([binary, str(width), "32"], input=".B.0*##",
                            text=True, capture_output=True, check=True, timeout=5)
    if result.stdout.splitlines() != ["0" * 64] * 2:
        raise ValueError("multiplication by zero did not yield zero")
    print("Chapter 5 zero-multiplier erratum confirmed in the rebuilt calculator.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("patch", type=Path)
    parser.add_argument("seal", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("--repeat", type=int, default=1, choices=range(1, 11))
    args = parser.parse_args()
    historical(args.binary, args.patch, args.seal, args.key, args.repeat)
    regressions(args.binary)

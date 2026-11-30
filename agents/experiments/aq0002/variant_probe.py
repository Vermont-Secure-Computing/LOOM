"""Bounded hypotheses, not a recovered algorithm or security validation."""
from keccak_probe import sponge, TARGET
import hashlib

REV = bytes(int(f'{i:08b}'[::-1], 2) for i in range(256))

def outputs(digest):
    yield 'native', digest
    yield 'reverse-bytes', digest[::-1]
    yield 'reverse-bits-per-byte', digest.translate(REV)
    yield 'reverse-all-bits', digest[::-1].translate(REV)
    yield 'reverse-bytes-per-lane', b''.join(digest[i:i+8][::-1] for i in range(0, 64, 8))
    yield 'reverse-lane-order', b''.join(digest[i:i+8] for i in range(56, -1, -8))

def main():
    assert sponge(b'abc', 6) == hashlib.sha3_512(b'abc').digest()
    assert sponge(b'abc', 31, 136) == hashlib.shake_256(b'abc').digest(64)
    inputs = {'abc': b'abc', 'empty': b'', 'abc LF': b'abc\n',
              'abc CRLF': b'abc\r\n', 'abc NUL': b'abc\0',
              'abc bit reversed': b'abc'.translate(REV),
              'abc UTF16LE': 'abc'.encode('utf-16le'),
              'abc UTF16BE': 'abc'.encode('utf-16be'),
              'abc reversed': b'cba'}
    count = comparisons = 0
    matches = []
    for name, data in inputs.items():
        for rate in range(8, 200, 8):
            for suffix in (1, 4, 6, 7, 31):
                digest = sponge(data, suffix, rate)
                count += 1
                for label, candidate in outputs(digest):
                    comparisons += 1
                    if candidate.hex() == TARGET:
                        matches.append((name, rate, suffix, label))
    print('SHA3-512 and SHAKE256 controls: PASS')
    print('Sponge evaluations:', count)
    print('Digest comparisons:', comparisons)
    print('Matches:', matches)

if __name__ == '__main__':
    main()

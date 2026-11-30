"""AQ-0002 boundary controls; candidate, not historical authentication."""
import hashlib
from keccak_probe import sponge, TARGET

for n in (0,1,3,167,168,169,335,336,337,1024):
    data = bytes(i % 256 for i in range(n))
    assert sponge(data,31,168,400) == hashlib.shake_128(data).digest(400)
    print(n, 'SHAKE128 PASS', sponge(data,1,168,64).hex())
assert sponge(b'abc',1,168,64).hex() == TARGET
print('abc', TARGET)

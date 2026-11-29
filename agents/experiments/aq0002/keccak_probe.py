"""Independent experimental sponge probe; not recovered Ascillian code."""
import hashlib
import sys

MASK = (1 << 64) - 1
RC = [0x0000000000000001,0x0000000000008082,0x800000000000808a,0x8000000080008000,0x000000000000808b,0x0000000080000001,0x8000000080008081,0x8000000000008009,0x000000000000008a,0x0000000000000088,0x0000000080008009,0x000000008000000a,0x000000008000808b,0x800000000000008b,0x8000000000008089,0x8000000000008003,0x8000000000008002,0x8000000000000080,0x000000000000800a,0x800000008000000a,0x8000000080008081,0x8000000000008080,0x0000000080000001,0x8000000080008008]
ROT = [[0,36,3,41,18],[1,44,10,45,2],[62,6,43,15,61],[28,55,25,21,56],[27,20,39,8,14]]

def rol(a,n):
    return ((a << n) | (a >> (64-n))) & MASK

def permute(a):
    for rc in RC:
        c=[a[x]^a[x+5]^a[x+10]^a[x+15]^a[x+20] for x in range(5)]
        d=[c[(x-1)%5]^rol(c[(x+1)%5],1) for x in range(5)]
        b=[0]*25
        for x in range(5):
            for y in range(5):
                b[y+5*((2*x+3*y)%5)] = rol(a[x+5*y]^d[x],ROT[x][y])
        for x in range(5):
            for y in range(5):
                a[x+5*y]=b[x+5*y]^((~b[(x+1)%5+5*y])&b[(x+2)%5+5*y])
        a[0]^=rc

def sponge(data, suffix, rate=72, outlen=64):
    padded=bytearray(data)
    padded.append(suffix)
    padded.extend(b'\0' *((-len(padded))%rate))
    padded[-1]^=0x80
    a=[0]*25
    for offset in range(0,len(padded),rate):
        for i in range(rate//8):
            a[i]^=int.from_bytes(padded[offset+8*i:offset+8*i+8],'little')
        permute(a)
    result=bytearray()
    while len(result)<outlen:
        result.extend(b''.join(x.to_bytes(8,'little') for x in a)[:rate])
        if len(result)<outlen: permute(a)
    return bytes(result[:outlen])

TARGET='ed992674a628509bb2dce176b7c03672ee73b2de6d7fcea0b1bc94729d4e75f95dde5b2e0f92a378d2d5cf9ccc9d6ae4ad1bd7a35ea29c0ae7e869a23ab59573'
EMPTY='0eab42de4c3ceb9235fc91acffe746b29c29a8c366b7c60e4e67c466f36a4304c00fa9caf9d87976ba469bcbe06713b435f091ef2769fb160cdab33d3670680e'
if __name__=='__main__':
    print('Python',sys.version.split()[0])
    for n in (0,1,3,71,72,73,143,144,145,256):
        data=bytes(i%256 for i in range(n))
        assert sponge(data,6)==hashlib.sha3_512(data).digest(),n
    print('SHA3-512 hashlib crosschecks: 10/10')
    assert sponge(b'',1).hex()==EMPTY
    print('Keccak-512 empty known-answer: PASS')
    for data in (b'abc',b'abc\n',b'abc\r\n',b'abc\0'):
        for suffix,name in ((1,'Keccak-512'),(6,'SHA3-512')):
            h=sponge(data,suffix).hex()
            print(repr(data),name,h,'MATCH' if h==TARGET else 'DIFFERENT')

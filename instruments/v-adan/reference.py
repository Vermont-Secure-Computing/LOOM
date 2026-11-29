# Experimental reference, not an operational dependency.
MASK=(1<<64)-1
RC=[0x1,0x8082,0x800000000000808a,0x8000000080008000,0x808b,0x80000001,0x8000000080008081,0x8000000000008009,0x8a,0x88,0x80008009,0x8000000a,0x8000808b,0x800000000000008b,0x8000000000008089,0x8000000000008003,0x8000000000008002,0x8000000000000080,0x800a,0x800000008000000a,0x8000000080008081,0x8000000000008080,0x80000001,0x8000000080008008]
def rol(a,n): return ((a<<n)|(a>>(64-n)))&MASK
def digest(data):
    a=[0]*25
    pad=bytearray(168-len(data)%168); pad[0]=1; pad[-1]|=128
    data+=pad
    for off in range(0,len(data),168):
        for i in range(21): a[i]^=int.from_bytes(data[off+8*i:off+8*i+8],'little')
        for rc in RC:
            c=[a[x]^a[x+5]^a[x+10]^a[x+15]^a[x+20] for x in range(5)]
            for i in range(25): a[i]^=c[(i%5-1)%5]^rol(c[(i%5+1)%5],1)
            x,y=1,0; v=a[1]
            for t in range(24):
                x,y=y,(2*x+3*y)%5
                i=x+5*y; a[i],v=rol(v,((t+1)*(t+2)//2)%64),a[i]
            for y in range(5):
                row=a[5*y:5*y+5]
                for x in range(5): a[5*y+x]=row[x]^((~row[(x+1)%5])&row[(x+2)%5])
            a[0]^=rc
    return b''.join(x.to_bytes(8,'little') for x in a[:8]).hex()
if __name__=='__main__':
    expected='ed992674a628509bb2dce176b7c03672ee73b2de6d7fcea0b1bc94729d4e75f95dde5b2e0f92a378d2d5cf9ccc9d6ae4ad1bd7a35ea29c0ae7e869a23ab59573'
    assert digest(b'abc')==expected, digest(b'abc')
    print('abc historical match:',digest(b'abc'))
    for n in (0,1,167,168,169,336,4097): print(n,digest(bytes(i%256 for i in range(n))))

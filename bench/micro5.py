import time
from itertools import groupby
def load(cid):
    with open(f"bench/in/{cid}.in","rb") as f: d=f.read()
    e=len(d)
    while e and d[e-1] in (10,13): e-=1
    return d[:e]
def best(fn,arg,r=7):
    b=9
    for _ in range(r):
        t=time.perf_counter(); fn(arg); dt=time.perf_counter()-t
        if dt<b: b=dt
    return b*1000

SM=[str(i) for i in range(256)]
SM1=[str(i+1) for i in range(256)]
T01=b"\x00"+b"\x01"*255
T0F=b"\x00"+b"\xff"*255

def fused(d):
    out=[]; ap=out.append
    for k,g in groupby(d.decode()):
        ap(k); c=0
        for _ in g: c+=1
        ap(SM[c] if c<256 else str(c))
    return "".join(out).encode()

def maskbytes(d):
    n=len(d); x=int.from_bytes(d,'big')
    m=(x^(x>>8)).to_bytes(n,'big')[1:].translate(T0F)+b"\xff"
    return x,n,m

def hyb4(d):
    x,n,mb=maskbytes(d)
    Lb=(x & int.from_bytes(mb,'big')).to_bytes(n,'big').replace(b"\x00",b"").decode()
    lens=map(len,mb.split(b"\xff"))
    out=[]; ap=out.append
    for k,l in zip(Lb,lens):
        ap(k); ap(SM1[l] if l<256 else str(l+1))
    return "".join(out).encode()

def bulk9(d):
    """only valid when every run length <= 9"""
    x,n,mb=maskbytes(d)
    Lb=(x & int.from_bytes(mb,'big')).to_bytes(n,'big').replace(b"\x00",b"")
    D=mb
    for L in range(9,0,-1):
        D=D.replace(b"\x00"*(L-1)+b"\xff", str(L).encode())
    out=bytearray(2*len(Lb))
    out[0::2]=Lb; out[1::2]=D
    return bytes(out)

print("case      fused     hyb4    bulk9ok  bulk9")
for cid in ["f05","f06","f08","f09","f10","f07"]:
    d=load(cid)
    base=fused(d)
    assert hyb4(d)==base, cid+" hyb4"
    ok = b"\x00"*9 not in maskbytes(d)[2]
    b9 = "-"
    if ok:
        assert bulk9(d)==base, cid+" bulk9"
        b9=f"{best(bulk9,d):6.2f}"
    print(f"{cid}: {best(fused,d):7.2f} {best(hyb4,d):7.2f}   {ok!s:5}  {b9}")

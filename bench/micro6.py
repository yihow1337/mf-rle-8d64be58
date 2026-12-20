import time
def load(cid):
    with open(f"bench/in/{cid}.in","rb") as f: d=f.read()
    e=len(d)
    while e and d[e-1] in (10,13): e-=1
    return d[:e]
def best(fn,arg,r=9):
    b=9
    for _ in range(r):
        t=time.perf_counter(); fn(arg); dt=time.perf_counter()-t
        if dt<b: b=dt
    return b*1000
T0F=b"\x00"+b"\xff"*255
DBL=[bytes((c,c)) for c in range(97,123)]

def bulk9(d):
    n=len(d); x=int.from_bytes(d,'big')
    mb=(x^(x>>8)).to_bytes(n,'big')[1:].translate(T0F)+b"\xff"
    Lb=(x & int.from_bytes(mb,'big')).to_bytes(n,'big').replace(b"\x00",b"")
    D=mb
    for L in range(9,0,-1):
        D=D.replace(b"\x00"*(L-1)+b"\xff", str(L).encode())
    out=bytearray(2*len(Lb)); out[0::2]=Lb; out[1::2]=D
    return bytes(out)

def joinpath(d):
    # includes the doubles probe cost
    for p in DBL:
        if p in d: return None
    return ("1".join(d.decode())+"1").encode()

for cid in ["f03","f04"]:
    d=load(cid)
    assert bulk9(d)==joinpath(d)
    print(f"{cid}: bulk9={best(bulk9,d):6.2f}ms  probe+join={best(joinpath,d):6.2f}ms")

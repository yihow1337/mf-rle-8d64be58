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

CH=[chr(i) for i in range(256)]
SM=[str(i) for i in range(256)]
T2={i: chr(i)+"1" for i in range(97,123)}
TBL=b"\x00"+b"\x01"*255

# --- all-length-1 interleave strategies ---
d3=load("f03")
s3=d3.decode()
f_join=lambda s: ("1".join(s)+"1").encode()
f_tr=lambda s: s.translate(T2).encode()
print("f03 n=",len(s3))
print("  join   :", round(best(f_join,s3),3),"ms")
print("  transl :", round(best(f_tr,s3),3),"ms")
assert f_join(s3)==f_tr(s3)

# --- marker + count cost ---
def marker(d):
    n=len(d)
    return (int.from_bytes(d,'big')^(int.from_bytes(d,'big')>>8)).to_bytes(n,'big')[1:].translate(TBL)
def marker2(d):
    n=len(d); x=int.from_bytes(d,'big')
    return (x^(x>>8)).to_bytes(n,'big')[1:].translate(TBL)
for cid in ["f03","f07","f08"]:
    d=load(cid)
    print(f"{cid} marker2={best(marker2,d):.2f}ms count={best(lambda m:m.count(1), marker2(d)):.2f}ms")

# --- fused loop: bytes keys (CH lookup) vs str keys ---
def fuse_bytes(d):
    out=[]; ap=out.append
    for k,g in groupby(d):
        ap(CH[k]); c=0
        for _ in g: c+=1
        ap(SM[c] if c<256 else str(c))
    return "".join(out).encode()
def fuse_str(d):
    out=[]; ap=out.append
    for k,g in groupby(d.decode()):
        ap(k); c=0
        for _ in g: c+=1
        ap(SM[c] if c<256 else str(c))
    return "".join(out).encode()
for cid in ["f03","f05","f06","f08","f09","f10","f07"]:
    d=load(cid)
    assert fuse_bytes(d)==fuse_str(d)
    print(f"{cid}: fuse_bytes={best(fuse_bytes,d):6.2f}  fuse_str={best(fuse_str,d):6.2f}")

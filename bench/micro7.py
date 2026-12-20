import time
from operator import add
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
T0F=b"\x00"+b"\xff"*255
SMALL=[str(i+1) for i in range(256)]

class Cnt(dict):
    def __missing__(self, k):
        v = str(k+1)
        self[k] = v
        return v

def prep(d):
    n=len(d); x=int.from_bytes(d,'big')
    mask=(x^(x>>8)).to_bytes(n,'big')[1:].translate(T0F)+b"\xff"
    letters=(x & int.from_bytes(mask,'big')).to_bytes(n,'big').replace(b"\x00",b"")
    return mask, letters

def v_loop(d):
    mask,letters=prep(d)
    pieces=map(len,mask.split(b"\xff"))
    out=[]; ap=out.append
    for letter,gap in zip(letters.decode(),pieces):
        ap(letter); ap(SMALL[gap] if gap<256 else str(gap+1))
    return "".join(out).encode()

def v_mapdict(d):
    mask,letters=prep(d)
    C=Cnt(enumerate(SMALL))
    pieces=map(len,mask.split(b"\xff"))
    return "".join(map(add, letters.decode(), map(C.__getitem__, pieces))).encode()

def v_maplist(d):
    """list table; only valid when no run reaches 257 letters"""
    mask,letters=prep(d)
    pieces=map(len,mask.split(b"\xff"))
    return "".join(map(add, letters.decode(), map(SMALL.__getitem__, pieces))).encode()

print("case     loop   mapdict  maplist")
for cid in ["f05","f06","f08","f09","f10","f07"]:
    d=load(cid)
    base=v_loop(d)
    assert v_mapdict(d)==base, cid
    ml="-"
    try:
        if v_maplist(d)==base: ml=f"{best(v_maplist,d):7.2f}"
    except IndexError: ml="  n/a"
    print(f"{cid}: {best(v_loop,d):7.2f} {best(v_mapdict,d):7.2f} {ml}")
# cost of building the dict table
t=time.perf_counter()
for _ in range(200): C=Cnt(enumerate(SMALL))
print("Cnt build:", round((time.perf_counter()-t)*5,4),"ms")

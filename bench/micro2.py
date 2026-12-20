import time
from itertools import groupby
def load(cid):
    with open(f"bench/in/{cid}.in","rb") as f: d=f.read()
    e=len(d)
    while e and d[e-1] in (10,13): e-=1
    return d[:e]

CH=[chr(i) for i in range(256)]
N=256
SM=[str(i) for i in range(N)]
SMB=[str(i).encode() for i in range(N)]
CHB=[bytes((i,)) for i in range(256)]

def b_cur(data):  # chr+str two append
    out=[]; o=out.append
    for k,g in groupby(data):
        o(chr(k)); c=0
        for _ in g: c+=1
        o(str(c))
    return "".join(out).encode()
def b_tab(data):  # precomp CH, SM fallback str, two append
    out=[]; o=out.append
    for k,g in groupby(data):
        o(CH[k]); c=0
        for _ in g: c+=1
        o(SM[c] if c<N else str(c))
    return "".join(out).encode()
def b_concat(data):  # one append concat
    out=[]; o=out.append
    for k,g in groupby(data):
        ch=CH[k]; c=0
        for _ in g: c+=1
        o(ch+(SM[c] if c<N else str(c)))
    return "".join(out).encode()
def b_bytes(data):  # bytearray extend bytes
    out=bytearray(); e=out.extend
    for k,g in groupby(data):
        e(CHB[k]); c=0
        for _ in g: c+=1
        e(SMB[c] if c<N else str(c).encode())
    return bytes(out)

funcs=[("cur",b_cur),("tab",b_tab),("concat",b_concat),("bytes",b_bytes)]
# correctness
d=load("f09")
base=b_cur(d)
for name,fn in funcs:
    assert fn(d)==base, name
for cid in ["f03","f05","f09","f10","f08","f06","f07","f02"]:
    data=load(cid)
    row=f"{cid}: "
    for name,fn in funcs:
        best=9
        for _ in range(7):
            t=time.perf_counter(); fn(data); dt=time.perf_counter()-t
            if dt<best: best=dt
        row+=f"{name}={best*1000:6.2f}  "
    print(row)

import time
from itertools import groupby
from collections import deque
def load(cid):
    with open(f"bench/in/{cid}.in","rb") as f: d=f.read()
    e=len(d)
    while e and d[e-1] in (10,13): e-=1
    return d[:e]

def m_loop(data):
    out=[]; o=out.append
    for k,g in groupby(data):
        o(k); c=0
        for _ in g: c+=1
        o(c)
    return len(out)
def m_sum(data):
    out=[]; o=out.append
    for k,g in groupby(data):
        o(k); o(sum(1 for _ in g))
    return len(out)

for cid in ["f03","f05","f02","f07","f09"]:
    data=load(cid)
    for name,fn in [("loop",m_loop),("sum",m_sum)]:
        best=9
        for _ in range(7):
            t=time.perf_counter(); fn(data); dt=time.perf_counter()-t
            if dt<best: best=dt
        print(f"{cid} {name}: {best*1000:6.2f}ms", end="   ")
    print()

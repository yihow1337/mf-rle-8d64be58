import time
from itertools import groupby
def load(cid):
    with open(f"bench/in/{cid}.in","rb") as f: d=f.read()
    e=len(d)
    while e and d[e-1] in (10,13): e-=1
    return d[:e]

for cid in ["f03","f02","f07","f09","f10","f05"]:
    data=load(cid); n=len(data)
    # method groupby+sum split into phases
    t0=time.perf_counter()
    # phase: produce letters and counts lists
    letters=[]; counts=[]
    la=letters.append; ca=counts.append
    for k,g in groupby(data):
        la(k); c=0
        for _ in g: c+=1
        ca(c)
    t1=time.perf_counter()
    out=[]; o=out.append
    for i in range(len(letters)):
        o(chr(letters[i])); o(str(counts[i]))
    res="".join(out).encode()
    t2=time.perf_counter()
    print(f"{cid}: runs={len(letters):7d} group+count={ (t1-t0)*1000:6.2f}ms build={(t2-t1)*1000:6.2f}ms")

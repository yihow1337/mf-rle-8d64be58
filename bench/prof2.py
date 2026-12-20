import time
from itertools import groupby
def load(cid):
    with open(f"bench/in/{cid}.in","rb") as f: d=f.read()
    e=len(d)
    while e and d[e-1] in (10,13): e-=1
    return d[:e]
TBL=bytes(1 if i else 0 for i in range(256))
def best(fn,data,r=7):
    b=9
    for _ in range(r):
        t=time.perf_counter(); fn(data); dt=time.perf_counter()-t
        if dt<b: b=dt
    return b*1000
for cid in ["f03","f05","f02","f07","f09","f08"]:
    data=load(cid); n=len(data)
    keys=best(lambda d:[k for k,_ in groupby(d)], data)
    def marker(d):
        x=int.from_bytes(d,'big'); dd=x^(x>>8); m=dd.to_bytes(n,'big')[1:]; return m.translate(TBL)
    mk=best(marker,data)
    m=marker(data)
    sp=best(lambda mm:mm.split(b'\x01'), m)
    maplen=best(lambda mm:list(map(len,mm.split(b'\x01'))), m)
    print(f"{cid}: keys={keys:6.2f} marker={mk:6.2f} split={sp:6.2f} splitmaplen={maplen:6.2f}")

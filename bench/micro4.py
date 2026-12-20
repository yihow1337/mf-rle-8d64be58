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
DBL=[bytes((c,c)) for c in range(97,123)]
p_single=lambda d: not d.rstrip(d[:1])
p_all1=lambda d: not any(p in d for p in DBL)
print("case  single_probe  all1_probe   single?  all1?")
for cid in ["f01","f02","f03","f04","f05","f06","f07","f08","f09","f10"]:
    d=load(cid)
    print(f"{cid}: {best(p_single,d):8.3f}ms {best(p_all1,d):8.3f}ms   {p_single(d)!s:5} {p_all1(d)!s:5}")
# build cost of DBL table
t=time.perf_counter()
for _ in range(100): x=[bytes((c,c)) for c in range(97,123)]
print("DBL build:", round((time.perf_counter()-t)*10,4),"ms")

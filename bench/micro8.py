import time, random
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
DIG=b"0123456789"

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

def v_bulk99(d):
    """valid only when every run length <= 99"""
    mask,letters=prep(d)
    # exactly L zeros then 0xff for each run, then divide L by 10 in unary
    T=mask.replace(b"\xff", b"\x00\xff").replace(b"\x00"*10, b"\x01")
    tens=T.translate(None, b"\x00")
    for t in range(9,0,-1):
        tens=tens.replace(b"\x01"*t+b"\xff", DIG[t:t+1])
    tens=tens.replace(b"\xff", b"\x00")          # no tens digit -> strippable pad
    ones=T.translate(None, b"\x01")
    for u in range(9,0,-1):
        ones=ones.replace(b"\x00"*u+b"\xff", DIG[u:u+1])
    ones=ones.replace(b"\xff", b"0")
    out=bytearray(3*len(letters))
    out[0::3]=letters; out[1::3]=tens; out[2::3]=ones
    return bytes(out).replace(b"\x00", b"")

def maxrun_ok(d):
    mask,_=prep(d)
    return b"\x00"*99 not in mask

# correctness on the bench cases that qualify
print("case      loop   bulk99   qualifies")
for cid in ["f05","f06","f09","f10","f03","f04","f07","f08"]:
    d=load(cid)
    ok=maxrun_ok(d)
    b99="-"
    if ok:
        assert v_bulk99(d)==v_loop(d), cid
        b99=f"{best(v_bulk99,d):7.2f}"
    print(f"{cid}: {best(v_loop,d):7.2f} {b99}  {ok}")

# hard correctness sweep
def ref(b):
    out=[];i=0;n=len(b)
    while i<n:
        c=b[i];j=i
        while j<n and b[j]==c: j+=1
        out.append(chr(c)+str(j-i)); i=j
    return "".join(out).encode()
rng=random.Random(5)
bad=0; cnt=0
for L in range(1,100):
    for pre in (b"", b"z", b"zz"):
        for post in (b"", b"q", b"qq"):
            s=pre+b"a"*L+post
            if maxrun_ok(s):
                cnt+=1
                if v_bulk99(s)!=ref(s): bad+=1; print("FAIL",L,pre,post)
for _ in range(4000):
    alpha=rng.sample(range(97,123), rng.randint(1,26))
    parts=[];tot=0;n=rng.randint(1,400)
    while tot<n:
        Lr=rng.randint(1,rng.choice([1,2,9,10,11,50,99]))
        parts.append(bytes([rng.choice(alpha)])*Lr); tot+=Lr
    s=b"".join(parts)[:n]
    if s and maxrun_ok(s):
        cnt+=1
        if v_bulk99(s)!=ref(s): bad+=1; print("FAIL rand", s[:60])
print(f"bulk99 sweep: {cnt} qualifying cases, {bad} failures")

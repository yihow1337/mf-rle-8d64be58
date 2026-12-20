import os
from itertools import groupby
idir=os.environ.get("MAKEFUN_INPUT_DIR","/input"); odir=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
name=os.listdir(idir)[0]
with open(os.path.join(idir,name),"rb") as f: data=f.read()
e=len(data)
while e and data[e-1] in (10,13): e-=1
data=data[:e]
n=e
if not data:
    res=b""
else:
    CH=[chr(i) for i in range(256)]
    SM1=[str(i+1) for i in range(256)]  # SM1[l] == str(l+1)
    letters=[k for k,_ in groupby(data)]
    x=int.from_bytes(data,'big')
    m=(x^(x>>8)).to_bytes(n,'big')[1:]
    TBL=bytes(1 if i else 0 for i in range(256))
    lengths=map(len,m.translate(TBL).split(b'\x01'))
    out=[]; ap=out.append
    for k,l in zip(letters,lengths):
        ap(CH[k]); ap(SM1[l] if l<256 else str(l+1))
    res="".join(out).encode()
with open(os.path.join(odir,name[:-3]+".out"),"wb") as f: f.write(res)

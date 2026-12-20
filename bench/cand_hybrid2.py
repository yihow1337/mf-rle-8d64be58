import os
from itertools import groupby
idir=os.environ.get("MAKEFUN_INPUT_DIR","/input"); odir=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
name=os.listdir(idir)[0]
with open(os.path.join(idir,name),"rb") as f: data=f.read()
e=len(data)
while e and data[e-1] in (10,13): e-=1
data=data[:e]
n=e
if n==0:
    res=b""
else:
    letters=[k for k,_ in groupby(data)]
    if len(letters)==1:
        res=(chr(data[0])+str(n)).encode()
    else:
        x=int.from_bytes(data,'big')
        d=x^(x>>8)
        m=d.to_bytes(n,'big')[1:]
        tbl=bytes(1 if i else 0 for i in range(256))
        m=m.translate(tbl)
        lengths=map(len,m.split(b'\x01'))
        res="".join([chr(c)+str(l+1) for c,l in zip(letters,lengths)]).encode()
with open(os.path.join(odir,name[:-3]+".out"),"wb") as f: f.write(res)

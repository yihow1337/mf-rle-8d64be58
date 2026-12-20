import os
from itertools import groupby
idir=os.environ.get("MAKEFUN_INPUT_DIR","/input"); odir=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
name=os.listdir(idir)[0]
with open(os.path.join(idir,name),"rb") as f: data=f.read()
e=len(data)
while e and data[e-1] in (10,13): e-=1
data=data[:e]
out=[]; ap=out.append
for k,g in groupby(data):
    ap(chr(k)); ap(str(len(list(g))))
res="".join(out).encode()
with open(os.path.join(odir,name[:-3]+".out"),"wb") as f: f.write(res)

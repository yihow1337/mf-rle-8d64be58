import os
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
    # diff bytes: db[i]!=0 where data[i]!=data[i+1]
    x=int.from_bytes(data[:-1],'big') ^ int.from_bytes(data[1:],'big')
    db=x.to_bytes(n-1,'big') if n>1 else b""
    # map nonzero->1
    tbl=bytes(1 if i else 0 for i in range(256))
    m=db.translate(tbl)
    # boundary positions (start indices): 0 and i+1 where m[i]==1
    pos=[0]
    ap=pos.append
    find=m.find
    i=find(1)
    while i!=-1:
        ap(i+1); i=find(1,i+1)
    pos.append(n)
    out=[]; o=out.append
    for k in range(len(pos)-1):
        s=pos[k]
        o(chr(data[s])); o(str(pos[k+1]-s))
    res="".join(out).encode()
with open(os.path.join(odir,name[:-3]+".out"),"wb") as f: f.write(res)

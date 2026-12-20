import subprocess, os, shutil, sys
PROG = sys.argv[1] if len(sys.argv)>1 else "main.py"

def expected(s):
    # independent reference
    out=[]; i=0; n=len(s)
    while i<n:
        c=s[i]; j=i
        while j<n and s[j]==c: j+=1
        out.append(c+str(j-i)); i=j
    return "".join(out)

def run(cid, indir):
    sin="bench/single/in"; sout="bench/single/out"
    for d in (sin,sout):
        if os.path.exists(d): shutil.rmtree(d)
        os.makedirs(d)
    shutil.copy(f"{indir}/{cid}.in", f"{sin}/{cid}.in")
    env=dict(os.environ, MAKEFUN_INPUT_DIR=sin, MAKEFUN_OUTPUT_DIR=sout)
    subprocess.run(["python3.13","-P","-s",PROG], env=env, check=True)
    with open(f"{sout}/{cid}.out","rb") as f: return f.read()

ok=True
# examples
for cid in ["ex1-brief","ex2-brief","ex3-brief"]:
    got=run(cid, "../kit/examples/input")
    with open(f"../kit/examples/reference/{cid}.out","rb") as f: exp=f.read()
    exp=exp.rstrip(b"\n")
    g=got.rstrip(b"\n")
    status = "OK" if g==exp else "FAIL"
    if g!=exp: ok=False
    print(f"{cid}: {status} got={got!r} exp={exp!r}")
# bench inputs
for c in sorted(os.listdir("bench/in")):
    cid=c[:-3]
    with open(f"bench/in/{cid}.in","rb") as f: raw=f.read()
    s=raw.rstrip(b"\r\n").decode()
    exp=expected(s).encode()
    got=run(cid,"bench/in").rstrip(b"\n")
    status="OK" if got==exp else "FAIL"
    if got!=exp: ok=False
    print(f"{cid}: {status} (outlen {len(got)} vs {len(exp)})")
print("ALL OK" if ok else "SOME FAILED")

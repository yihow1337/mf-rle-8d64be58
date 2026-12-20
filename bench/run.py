import subprocess, os, time, sys, resource

PROG = sys.argv[1] if len(sys.argv) > 1 else "main.py"
IN = "bench/in"
cases = sorted(os.listdir(IN))

os.makedirs("bench/out", exist_ok=True)
os.makedirs("bench/single", exist_ok=True)

def run_case(cid):
    # mimic grader: one input file in input dir
    import shutil
    sin = "bench/single/in"; sout = "bench/single/out"
    if os.path.exists(sin): shutil.rmtree(sin)
    if os.path.exists(sout): shutil.rmtree(sout)
    os.makedirs(sin); os.makedirs(sout)
    shutil.copy(f"{IN}/{cid}.in", f"{sin}/{cid}.in")
    env = dict(os.environ, MAKEFUN_INPUT_DIR=sin, MAKEFUN_OUTPUT_DIR=sout)
    best = 1e9
    for _ in range(5):
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        subprocess.run(["python3.13","-P","-s",PROG], env=env, check=True)
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = (r1.ru_utime+r1.ru_stime)-(r0.ru_utime+r0.ru_stime)
        if cpu<best: best=cpu
    with open(f"{sout}/{cid}.out","rb") as f:
        return best, f.read()

total=0.0
for c in cases:
    cid=c[:-3]
    cpu, out = run_case(cid)
    total+=cpu
    print(f"{cid}: {cpu*1000:7.2f} ms  outlen={len(out)}")
print(f"TOTAL best-of-5 CPU: {total*1000:.2f} ms")

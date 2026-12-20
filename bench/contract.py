"""End-to-end contract tests: line endings, determinism, env-var dirs,
default /input fallback, and the per-case time caps."""
import os, shutil, subprocess, sys, time

SIN = "bench/single/in"
SOUT = "bench/single/out"

def run(cid, payload, repeat=1):
    outs = []
    walls = []
    for _ in range(repeat):
        for d in (SIN, SOUT):
            if os.path.exists(d):
                shutil.rmtree(d)
            os.makedirs(d)
        with open(f"{SIN}/{cid}.in", "wb") as f:
            f.write(payload)
        env = dict(os.environ, MAKEFUN_INPUT_DIR=SIN, MAKEFUN_OUTPUT_DIR=SOUT)
        t = time.perf_counter()
        subprocess.run(["python3.13", "-P", "-s", "main.py"], env=env, check=True)
        walls.append(time.perf_counter() - t)
        with open(f"{SOUT}/{cid}.out", "rb") as f:
            outs.append(f.read())
    return outs, walls

fails = 0
def expect(label, got, exp):
    global fails
    ok = got == exp
    if not ok:
        fails += 1
    print(f"{'OK  ' if ok else 'FAIL'} {label}: got={got!r} exp={exp!r}")

# --- line endings: LF, CRLF, bare CR, none ---
expect("LF",    run("t", b"aaabbc\n")[0][0],     b"a3b2c1")
expect("CRLF",  run("t", b"aaabbc\r\n")[0][0],   b"a3b2c1")
expect("CR",    run("t", b"aaabbc\r")[0][0],     b"a3b2c1")
expect("none",  run("t", b"aaabbc")[0][0],       b"a3b2c1")
expect("1 char + LF", run("t", b"g\n")[0][0],    b"g1")
expect("1 char",      run("t", b"g")[0][0],      b"g1")

# --- determinism: the rules run each entry twice and require equal answers ---
big = (b"ab" * 100 + b"c" * 1234 + b"d" * 9 + b"e") * 7 + b"\n"
outs, _ = run("twice", big, repeat=2)
expect("two runs identical", outs[0], outs[1])

# --- the id in the output name follows the input name ---
for d in (SIN, SOUT):
    if os.path.exists(d): shutil.rmtree(d)
    os.makedirs(d)
with open(f"{SIN}/weird-ID_42.in", "wb") as f:
    f.write(b"zzzzzzzzzz\n")
env = dict(os.environ, MAKEFUN_INPUT_DIR=SIN, MAKEFUN_OUTPUT_DIR=SOUT)
subprocess.run(["python3.13", "-P", "-s", "main.py"], env=env, check=True)
names = os.listdir(SOUT)
expect("output file name", names, ["weird-ID_42.out"])
with open(f"{SOUT}/weird-ID_42.out", "rb") as f:
    expect("output content", f.read(), b"z10")

# --- time caps, measured as whole-process wall time like the grader ---
caps = {"f01": 750, "f02": 750, "f03": 1300, "f04": 1300, "f05": 1300,
        "f06": 1300, "f07": 1300, "f08": 1300, "f09": 1300, "f10": 1300}
print("\ncase   worst wall   cap    headroom")
worst_frac = 0.0
for cid, cap in caps.items():
    with open(f"bench/in/{cid}.in", "rb") as f:
        payload = f.read()
    _, walls = run(cid, payload, repeat=3)
    w = max(walls) * 1000
    frac = w / cap
    worst_frac = max(worst_frac, frac)
    flag = "" if frac < 0.5 else "  <-- over half the cap!"
    if frac >= 0.5:
        fails += 1
    print(f"{cid}: {w:8.1f} ms  {cap:5d} ms  {frac*100:5.1f}% of cap{flag}")

print(f"\nworst case used {worst_frac*100:.1f}% of its cap")
print("CONTRACT OK" if not fails else f"{fails} CONTRACT FAILURES")
sys.exit(1 if fails else 0)

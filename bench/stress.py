"""Stress/edge-case tests for main.py's encode(), against an independent
reference written separately from it."""
import random, sys

src = open("main.py").read()
assert src.rstrip().endswith("main()")
ns = {}
exec(src.rstrip()[: -len("main()")], ns)   # load encode() without running main()
encode = ns["encode"]

def ref(b):
    """independent reference: count each run byte by byte"""
    out = []
    i = 0
    n = len(b)
    while i < n:
        c = b[i]
        j = i
        while j < n and b[j] == c:
            j += 1
        out.append(chr(c) + str(j - i))
        i = j
    return "".join(out).encode()

fails = 0
checked = 0
def ck(b, label):
    global fails, checked
    checked += 1
    got = encode(b)
    exp = ref(b)
    if got != exp:
        fails += 1
        print(f"FAIL [{label}] len={len(b)} got={got[:80]!r} exp={exp[:80]!r}")

AL = [bytes([c]) for c in range(97, 123)]

# 1. every single letter
for c in AL:
    ck(c, "single letter")

# 2. every 2-letter and 3-letter combination
for a in AL:
    for b in AL:
        ck(a + b, "pair")
for a in AL[:6]:
    for b in AL[:6]:
        for c in AL[:6]:
            ck(a + b + c, "triple")

# 3. one run of every length 1..600 (crosses 1->2->3 digit widths and SMALL=256)
for L in range(1, 601):
    ck(b"a" * L, "one run")

# 4. digit-width boundaries, alone and surrounded
for L in [8, 9, 10, 11, 98, 99, 100, 101, 254, 255, 256, 257, 998, 999, 1000,
          1001, 9998, 9999, 10000, 10001, 99999, 100000, 100001]:
    ck(b"a" * L, f"len {L}")
    ck(b"z" + b"a" * L, f"pre len {L}")
    ck(b"a" * L + b"z", f"post len {L}")
    ck(b"q" + b"a" * L + b"q", f"around len {L}")
    ck(b"a" * L + b"b" * L, f"double len {L}")

# 5. max-run boundary of the single-digit bulk path: max run exactly 9 vs 10
for L in (9, 10):
    ck((b"a" * L + b"b") * 50, f"max run {L}")
    ck(b"ab" * 50 + b"c" * L + b"ab" * 50, f"embedded run {L}")

# 6. all 26 letters, runs length 1
ck(bytes(range(97, 123)), "alphabet")
ck(bytes(range(97, 123)) * 100, "alphabet x100")

# 7. a letter coming back after another one
ck(b"abba", "abba")
ck(b"aabbaa", "aabbaa")
ck(b"abab", "abab")

# 8. randomized: many alphabets and run-length shapes
rng = random.Random(99)
for trial in range(1500):
    alpha = rng.sample(range(97, 123), rng.randint(1, 26))
    maxrun = rng.choice([1, 2, 3, 5, 9, 10, 11, 40, 300, 5000])
    n = rng.randint(1, 3000)
    parts = []
    tot = 0
    while tot < n:
        L = rng.randint(1, maxrun)
        parts.append(bytes([rng.choice(alpha)]) * L)
        tot += L
    ck(b"".join(parts)[:n], f"random {trial}")

# 9. all-one-letter long lines and the 900000 maximum
ck(b"f" * 900000, "max single run")
ck((b"ab" * 450000)[:900000], "max alternating")
ck((bytes(range(97, 123)) * 40000)[:900000], "max alphabet")
rng2 = random.Random(7)
ck(bytes(rng2.choice((97, 98)) for _ in range(900000)), "max random ab")

# 10. empty (defensive; the rules never send one)
ck(b"", "empty")

print(f"{checked} cases checked, {fails} failures")
sys.exit(1 if fails else 0)

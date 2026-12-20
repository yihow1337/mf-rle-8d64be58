import random, os
random.seed(12345)
os.makedirs("bench/in", exist_ok=True)

def write(name, s):
    with open(f"bench/in/{name}.in", "wb") as f:
        f.write(s.encode() + b"\n")

# f01: single letter
write("f01", "g")
# f02: 900000 f
write("f02", "f"*900000)
# f03: alternating two letters, 205000, all runs len1
write("f03", ("wj"*102500)[:205000])
# f04: alphabet over and over starting at u, 200000, runs len1
al = "abcdefghijklmnopqrstuvwxyz"
start = al.index('u')
seq = (al[start:]+al*8000)
write("f04", seq[:200000])
# f05: 378000 random a/b, runs up to 18
write("f05", "".join(random.choice("ab") for _ in range(378000)))
# f06: 212000 random a-z, runs up to 5
write("f06", "".join(random.choice(al) for _ in range(212000)))
# f07: 900000 letters, 197000 short runs 1-4 and 60 long runs 100-54068
parts=[]
total=0
longs=60
# approximate
import random as R
while total < 840000 and longs>0:
    c=R.choice(al); L=R.randint(100,54068); parts.append(c*L); total+=L; longs-=1
while total < 900000:
    c=R.choice(al); L=R.randint(1,4); parts.append(c*L); total+=L
write("f07", "".join(parts)[:900000])
# f08: runs with digit-boundary lengths among short runs
parts=[]; total=0
special=[9,10,99,100,999,1000,9999,10000,99999,100000,8,11,98,101,998,1001,9998,10001]
for L in special:
    parts.append(R.choice(al)*L); total+=L
while total < 900000:
    parts.append(R.choice(al)*R.randint(1,8)); total+=R.randint(1,8)
parts.append(R.choice(al)*10)
write("f08", "".join(parts)[:900000])
# f09: 704791 letters a,b,c, 188000 runs 1-10
parts=[]; total=0
while total < 704791:
    parts.append(R.choice("abc")*R.randint(1,10)); total+=1
write("f09", "".join(parts)[:704791])
# f10: 393000 letters x,y,z, run lengths halving distribution up to 17
parts=[]; total=0
def rlen():
    # length k with prob 1/2^k
    k=1
    while k<17 and R.random()<0.5:
        k+=1
    return k
while total < 393000:
    L=rlen(); parts.append(R.choice("xyz")*L); total+=L
write("f10", "".join(parts)[:393000])
print("generated")

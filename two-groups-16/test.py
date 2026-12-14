"""Independent shift counts, cost calculations and robustness checks."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from random import Random
from runpy import run_path
import sys

if not __debug__:
    raise SystemExit("Enable assertions.")
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from optimum import optimum, selector, table, progression, layer, group_selector, group_optimum
first = run_path(str(HERE.parent/"priority-join-16"/"optimum.py"))["optimum"]

# Classify the 131072 directed shifts independently by run-length multiset.
# On a nonconstant mask the cut starts at a zero.
hist = {n: Counter() for n in "APQU"}
moves = {n: Counter() for n in hist}
spacing = Counter()
extra = {n: Counter() for n in hist}
tables = {n:table(n) for n in hist}
for w in range(131072):
    t = format(w,"017b")
    if w==131071:
        lengths = None
    else:
        i = t.index("0")
        lengths = tuple(sorted(len(r) for r in (t[i:]+t[:i]).split("0") if r))
    for name,tab in tables.items():
        advance = 1+tab[w&65535]-tab[w>>1]
        assert advance>=0
        if lengths is None:
            continue
        hist[name][lengths]+=1
        moves[name][lengths]+=int(advance>0)
    if not lengths:
        continue
    spacing[sum((v+1)//2 for v in lengths)]+=1
assert [spacing[i] for i in range(1,9)]==[17*i for i in (2,28,208,880,2112,2688,1536,256)]
for name,tab in tables.items():
    assert moves[name][()]==1
    for t,num in hist[name].items():
        if not t:
            continue
        assert num%17==0
        k = moves[name][t]-2*(num//17)
        assert k>=0
        if k:
            extra[name][t]=k
    if name!="U":
        assert tab[32767]==0 and tab[65534]==15
        assert all(max(r)==1 for r in extra[name])
assert extra["A"]=={(1,)*7:1}
assert extra["P"]=={(1,)*6:1}
assert extra["Q"]=={(1,)*5:4,(1,)*4:5,(1,)*3:3}
u = Counter()
for runs,count in extra["U"].items():
    u[len(runs)]+=count
assert u=={5:2,4:10,3:6}
print("All 524288 shifts forward. Run lengths and four exact excess profiles passed.")


def row_costs(q,b,c,order,split=1):
    # Count every oriented shift by its mask. Compute exact filling weights
    # by extending runs one symbol at a time, keeping the last letter.
    # Letters below split form the left group. We drop the all-ones shift at each stage.
    def weight(a,z):
        return 1 if (a<split)==(z<split) else (b if a<split else c)
    mass = total = F(1)  # final constant word
    for i,a in enumerate(order[:-1]):
        others = order[i+1:]
        ends = {z:weight(a,z) for z in others}
        run = [1]
        for _ in range(16):
            run.append(sum(v*weight(z,a) for z,v in ends.items()))
            ends = {z:sum(v*weight(w,z) for w,v in ends.items()) for z in others}
        one = {}
        for lengths in hist["A"]:
            value = 1
            for r in lengths:
                value *= run[r]
            one[lengths] = value
            if any((z<split)==(a<split) for z in others):
                assert value >= run[1]**sum((r+1)//2 for r in lengths)
        mass += sum(one[t]*count for t,count in hist["A"].items())
        eligible = "APQU" if len(others)==1 else "APQ"
        # Each of these tables has an attainable completion in this order.
        # For the final pair keep the table's actual all-ones entry.
        total += min(sum(count*one[t] for t,count in moves[n].items()) for n in eligible)
    return mass,total


def phi(x):
    return min(x**7,x**6,4*x**5+5*x**4+3*x**3)


def psi(x):
    return min(x**7,x**6,2*x**5+10*x**4+6*x**3)


def all_orders(q,y):
    # All ranks in sizes 3 and 4. The previously published result supplies
    # the exact cost of the suffix when the distinguished letter comes first.
    costs = []
    for r in range(q-1,0,-1):
        v = psi(y) if r==1 else first(r,y,1).excess
        costs.append(v+sum(phi(k+y) for k in range(r,q-1)))
    return costs+[costs[-1]]


rng = Random(170016)
trials = 0
for q in (2,3,4,5,7,10):
    for y in map(F,("1/100","1/4","1/2","99/100","1","101/100","2","5","6","40/3","1000")):
        b,c = F(3,2),y*F(2,3)
        r = optimum(q,b,c)
        assert r==optimum(q,y,1)
        for rank in sorted(set((r.ranks.start,r.ranks.stop-1))):
            order,choose = selector(range(q),0,b,c,rank)
            assert order.index(0)==rank-1
            z,v = row_costs(q,b,c,order)
            assert z==r.mass and v==r.probability*z and v-r.baseline==r.excess
            for k in range(q):
                words = [[order[k]]*17, rng.choices(order[k:],k=17)]
                if k+1<q:
                    rest = rng.choices(order[k+1:],k=16)
                    words += [[order[k]]+rest,rest+[order[k]]]
                for w in words:
                    a,d = choose(w[:-1]),choose(w[1:])
                    assert 0<=a<16 and 0<=d<16 and 1+d>=a
                    idx = min(q-2,min(order.index(ch) for ch in w[:-1]))
                    leader = order[idx]
                    x = sum((1 if leader and other else y) for other in order[idx+1:])
                    mask = int("".join("0" if ch==leader else "1" for ch in w[:-1]),2)
                    name = "A" if x<=1 else "P" if (psi(x) if idx==q-2 else phi(x))==x**6 else "U" if idx==q-2 else "Q"
                    assert a==tables[name][mask]
            trials+=1
print(trials,"exact order scores matched by directed shift counts, including asymmetric weights.")

for count in (0,1,2,3,4,5,6,7,8,12,38,100,250):
    for y in map(F,("0","1/11","1","4","40/3","87")):
        assert progression(count,1+y)==sum(phi(k+y) for k in range(1,count+1))
assert optimum(10**6,1,1).excess==progression(10**6-1,1)
checks = 0
for q in (3,4):
    for y in [F(n,50) for n in range(1,551)]+[F(40,3),F(10000),F(1,10**8)]:
        costs = all_orders(q,y)
        r = optimum(q,y,1)
        assert min(costs)==r.excess
        assert tuple(r.ranks)==tuple(i+1 for i,x in enumerate(costs) if x==r.excess)
        checks+=len(costs)
print(checks,"individual ranks compared with the fixed-first formula.")
for y in (F(1,2),F(1),F(2),F(10),F(40,3)):
    row = all_orders(4,y)
    r = optimum(4,y,1)
    print("bc",y,"four excesses",*row,"savings per million",float(1000000*(row[0]-r.excess)/r.mass))
assert all_orders(4,F(2))==[38297,8193,4889,4889]
for bad in [lambda:optimum(1,1,1),lambda:optimum(2,0,1),lambda:optimum(3,1,-1),
            lambda:selector("ABC","D",1,1),lambda:selector("AAA","A",1,1),
            lambda:selector("ABC","A",1,2,1),lambda:selector("ABC","B",1,1)[1]("F"*16)]:
    try:
        bad()
    except ValueError:
        continue
    raise AssertionError("expected rejection")
print("Series, ranks, selector and input checks passed.")

from itertools import combinations
from functools import lru_cache


def reference(i,j,y):
    # Full dynamic program over both choices. The one-letter ends for more
    # than three remaining symbols use the proved singleton result.
    @lru_cache(None)
    def dp(m,n):
        if m>n:
            return dp(n,m)
        if m==0:
            return sum(phi(k) for k in range(1,n))
        if m==1:
            if n<=3:
                return min(all_orders(n+1,y))
            return min(phi(n*y)+dp(0,n),phi(n-1+y)+dp(1,n-1))
        return min(phi(m-1+n*y)+dp(m-1,n),phi(n-1+m*y)+dp(m,n-1))
    return dp(i,j)


cases = 0
for i,j in ((2,2),(3,2),(3,3),(5,2),(4,5),(7,9),(11,11),(15,27),(43,2)):
    for y in map(F,("1/200","1/2","49/50","1","1001/1000","11/10","2","10","40/3","3333")):
        r = group_optimum(i,j,y,1)
        assert r.excess==reference(i,j,y)
        assert r==group_optimum(j,i,1,y)
        if i+j<=9:
            order,choose = group_selector(range(i),range(i,i+j),y,1)
            z,v = row_costs(i+j,y,1,order,i)
            assert z==r.mass and v==r.baseline+r.excess
            for k in range(len(order)):
                for w in (rng.choices(order[k:],k=17),[order[k]]*17):
                    assert 1+choose(w[1:])>=choose(w[:-1])
        cases+=1
print(cases,"two-group splits and weights matched the recursion.")
# Exact enumeration of every interleaving for groups of at most four each.
# Once a singleton is reached its fixed-first cost is computed from the
# earlier certificate result if 2 or 3 ordinary symbols remain.
checked = 0
for i in range(1,5):
    for j in range(1,5):
        for y in map(F,("1/5","1/2","99/100","1","101/100","2","17")):
            r = group_optimum(i,j,1,y)
            for positions in combinations(range(i+j),i):
                left,right = iter(range(i)),iter(range(i,i+j))
                order = tuple(next(left) if k in positions else next(right) for k in range(i+j))
                cost = 0
                m,n = i,j
                for a in order:
                    if m*n==0:
                        cost += sum(phi(k) for k in range(1,m+n))
                        break
                    p,s = (m,n) if a<i else (n,m)
                    if p==1:
                        if s<=3:
                            cost += all_orders(s+1,y)[0]
                        else:
                            # Only possible here for an initial 1 vs 4 split,
                            # or a singleton reached while four remain opposite.
                            # For y>4 use a strict lower bound sufficient for rejection.
                            cost += (phi(s*y) if y<=s else psi(s*y))+sum(phi(k) for k in range(1,s))
                        break
                    cost+=phi(p-1+s*y)
                    m-=int(a<i)
                    n-=int(a>=i)
                assert cost>=r.excess
                try:
                    supplied,_ = group_selector(range(i),range(i,i+j),1,y,order)
                except ValueError:
                    assert cost>r.excess
                else:
                    assert supplied==order and cost==r.excess
                checked+=1
print(checked,"interleavings checked against the optimum and every tie.")
for y in map(F,("1/2","1","2","10")):
    r = group_optimum(2,2,1,y)
    order,_ = group_selector("AC","GT",1,y)
    print("2+2 bc",y,"order","".join(order),"excess",r.excess,"probability",r.probability)

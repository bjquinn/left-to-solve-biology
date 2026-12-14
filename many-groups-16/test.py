"""Enumerate small partitions and independently count costs by oriented masks."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from random import Random
from itertools import permutations
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from grouping import optimum, selector, binary
if not __debug__:
    raise SystemExit("Enable assertions.")


def phi(x):
    return min(x**7,x**6,4*x**5+5*x**4+3*x**3)


def psi(x):
    return min(x**7,x**6,2*x**5+10*x**4+6*x**3)


def partitions(n,a=1):
    if n==0:
        yield ()
    for k in range(a,n+1):
        for z in partitions(n-k,k):
            yield (k,)+z


def lower(size,rest,h):
    # Price for any first choice. At a problematic singleton use
    # the weaker run-count bound alone, even if it cannot be attained.
    r = sum(rest)
    x = size-1+(r+1-size)*h*h
    if r==1:
        return psi(x)
    if size>1 or h*h<=r or max(rest)==1:
        return phi(x)
    if len(rest)==1:
        return psi(x)
    if len(rest)==2 and min(rest)==1:
        if r==3 and h<=2:
            return phi(x)
        return psi(x)
    return phi(x)


@lru_cache(None)
def recurse(p,h):
    if sum(p)==1:
        return F(0),()
    costs = {}
    for size in set(p):
        items = list(p)
        items.remove(size)
        if size>1:
            items.append(size-1)
        rest = tuple(sorted(items))
        costs[size] = lower(size,rest,h)+recurse(rest,h)[0]
    best = min(costs.values())
    return best,tuple(sorted(s for s,c in costs.items() if c==best))


weights = list(map(F,("1/100","1/2","2/3","999/1000","1","1001/1000","6/5","3/2",
                      "7/4","2","201/100","9/4","3","5","100")))
trials = 0
for q in range(2,13):
    for p in partitions(q):
        for h in weights:
            best,slots = recurse(p,h)
            want = (p[0],) if h<1 else (p[-1],) if h>1 else tuple(sorted(set(p)))
            assert slots==want,(p,h,slots,want)
            result = optimum(p,h)
            assert result.excess==best,(p,h,result.excess,best)
            if len(p)==2:
                assert result.probability==binary["group_optimum"](*p,h,h).probability
            if h==1:
                assert result.mass==q**17
            trials+=1
print(trials,"partition and weight combinations passed through size 12.")

# Check the selected letter, the order of equally good choices, and forwardness.
rng = Random(17)
checks = 0
for p in ((2,1,1),(3,2,1),(3,1,1,1),(2,2,2),(1,1,1,1)):
    g = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ"[sum(p[:i]):sum(p[:i+1])] for i in range(len(p)))
    ids = {letter:i for i,part in enumerate(g) for letter in part}
    for h in (F(1,2),F(1),F(2),F(10)):
        for order in permutations("".join(g)):
            k = list(p)
            for ch in order:
                active = tuple(sorted(t for t in k if t))
                ok = len(active)==1 or k[ids[ch]] in recurse(active,h)[1]
                if not ok:
                    break
                k[ids[ch]]-=1
            try:
                rr,fn = selector(g,h,order)
            except ValueError:
                assert not ok
            else:
                assert ok and rr==order
                w = rng.choices(rr,k=17)
                assert 1+fn(w[1:])>=fn(w[:-1])
            checks+=1
print(checks,"permutations checked including all minimizing ties.")

# Direct count for each table by exact lengths of all one-runs. Include
# the all-zero shift. The all-ones shift is delegated to the next stage.
direct = {n:Counter() for n in "APQU"}
sizes = Counter()
tab = {n:binary["table"](n) for n in direct}
for w in range(131071):
    s = format(w,"017b")
    i = s.index("0")
    lengths = tuple(sorted(len(r) for r in (s[i:]+s[:i]).split("0") if r))
    sizes[lengths]+=1
    for name,t in tab.items():
        advance = 1+t[w&65535]-t[w>>1]
        assert advance>=0
        if advance:
            direct[name][lengths]+=1


def count(p,h):
    answer = optimum(p,h)
    remaining = list(answer.order)
    total = mass = F(1)
    for label in answer.rules:
        a = remaining.pop(0)
        def edge(i,j):
            return 1 if i==j else h
        ends = [edge(a,j) for j in remaining]
        weights = [1]
        for _ in range(16):
            weights.append(sum(x*edge(i,a) for i,x in zip(remaining,ends)))
            ends = [sum(x*edge(i,j) for i,x in zip(remaining,ends)) for j in remaining]
        for lengths,num in sizes.items():
            price = F(1)
            for r in lengths:
                price*=weights[r]
            total += direct[label][lengths]*price
            mass += num*price
    assert mass==answer.mass and total==answer.baseline+answer.excess
    assert total/mass==answer.probability


samples = ((2,1,1),(1,1,1),(3,2,1),(2,2,2),(1,4,2,1),(3,1,1,1,1),(1,1,2,2,3,3))
for p in samples:
    for h in map(F,("1/4","1/2","1","5/4","2","3","10")):
        count(p,h)
print(7*len(samples),"exact move totals and masses matched the oriented mask counts.")
# Endpoint checks for the estimates in the singleton argument.
assert 5*((F(9,4))**5+2**5)+6 < 2*3**5
assert 5*F(5,2)**5<2*4**4 and 5*3**5<2*5**4
assert (2+2)**2>3*2**2
for bad in (lambda:optimum([2,0],1),lambda:optimum([1],1),lambda:optimum([2,3],0),
            lambda:selector(["AC","CG"],2),lambda:selector(["AC","G","T"],2,"GCAT")):
    try:
        bad()
    except ValueError:
        continue
    raise AssertionError("bad input accepted")
print("Analytic endpoint and invalid-input checks passed.")

"""Exact flow checks. Use Python 3.10+ with assertions on."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

PRICES = {
    "a": ((0,1,6),(4,10,25),(0,15,90)),
    "b": ((1,3,6),(0,4,24),(15,30,90)),
    "c": ((1,3,6),(0,25,30),(0,30,90)),
}


def rotations(word):
    return {word[i:]+word[:i] for i in range(len(word))}


def children(w):
    return {min(rotations(u[1:])) for u in rotations(w) if u[0] in u[1:]}


def audit(filename):
    edges = {}
    for row in Path(filename).read_text().splitlines():
        b,j,u,v,amount = row.split()
        b = int(b)
        key = b,j,u,v
        assert b in (2,3) and j in PRICES and key not in edges
        assert 4<=len(u)<=6 and u==min(rotations(u))
        assert set(u)==set("012"[:b]) and v in children(u)
        edges[key] = F(amount)
        assert edges[key]>0
    for b in (2,3):
        target = 62 if b==2 else 540
        incoming = Counter()
        for r in (6,5,4,3):
            following = Counter()
            mass = F()
            for word in product("012"[:b],repeat=r):
                u = "".join(word)
                if len(set(u))!=b or u!=min(rotations(u)):
                    continue
                orbit = rotations(u)
                n = len(orbit)
                if r==3:
                    m = sum(incoming[j,u] for j in PRICES)
                    assert m<=90*n
                    mass+=m
                    continue
                one,two,three = Counter(),Counter(),0
                vertex = F()
                for j,prices in PRICES.items():
                    out = F()
                    p1,p2,p3 = prices[r-4]
                    for v in children(u):
                        a = edges.pop((b,j,u,v),F())
                        out+=a
                        following[j,v]+=a
                        one[v]+=a*p1
                        two[v]+=a*p2
                        three+=a*p3
                    if r<6:
                        assert incoming[j,u]==out
                    vertex+=out
                if r==6:
                    assert vertex==n
                mass+=vertex
                # With s>=3 the cost divided by (s-2) is at most p3,
                # including case b with a double charge at s>=4.
                assert three<=90*n
                # Enumerate the distinct spellings directly, so periodic
                # necklaces are counted at their true multiplicity.
                adj = Counter(min(rotations(x[1:])) for x in orbit if x[0]==x[1])
                slot = Counter(min(rotations(x[1:])) for x in orbit)
                for v in children(u):
                    assert one[v]<=90*adj[v]
                    assert sum(two[d] for d in two if slot[d]<=slot[v])<=90*slot[v]
            assert mass==target
            print("Other letters",b,"level",r,"mass",mass)
            incoming = following
    assert not edges
    print("All downward flows and cost bounds verified.")


def expand(seed, sizes):
    return "".join(x*n for x,n in zip(seed,sizes))


def templates(b, increments):
    # All length-six spellings have unit mass. At each longer length,
    # place the first two copies of the enlarged block at a fixed pair.
    seeds = [x for x in product("012"[:b],repeat=6) if len(set(x))==b]
    total = {2:62,3:540}[b]
    assert len(seeds)==total and len(increments)==6
    sizes = [1]*6
    print(b,"other letters, blocks enlarged in order",increments)
    for r,block in enumerate(increments,7):
        old = sizes.copy()
        sizes[block]+=1
        first = sum(sizes[:block])
        classes = set()
        for site in range(r):
            seen = set()
            for seed in seeds:
                u = expand(seed,sizes)
                v = expand(seed,old)
                assert len(u)==r and len(v)==r-1
                d = (first-site)%r
                x = u[d:]+u[:d]
                assert x[site]==x[(site+1)%r]
                for h in (site,(site+1)%r):
                    assert x[:h]+x[h+1:] in rotations(v)
                assert x not in seen
                seen.add(x)
                if site==0:
                    classes.add(min(rotations(x)))
            assert len(seen)==total
        print("Slots",r,"classes",len(classes),"distinct spellings per site",total)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    audit(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name("flow.txt"))
    for b in (2,3):
        templates(b,[0]*6)
        templates(b,list(range(6)))
    print("All template and fixed-site checks passed.")

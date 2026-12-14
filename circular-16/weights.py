"""Verify weights when some longer lists fail the rotation test. Use Python 3.10+ with assertions enabled."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb


def turns(w):
    for j in range(len(w)):
        yield w[j:]+w[:j]


def upward(b):
    # Store the total mass of each class, keyed by its least rotation.
    # Duplicate at a uniformly chosen index and rotate uniformly.
    mass = Counter()
    for w in product(range(b),repeat=6):
        if len(set(w))==b:
            mass[min(turns(w))]+=1
    total = {2:62,3:540}[b]
    for k in range(6,12):
        nxt = Counter()
        for u,m in mass.items():
            for j in range(k):
                w = u[:j]+u[j:j+1]+u[j:]
                nxt[min(turns(w))]+=F(m,k)
        assert sum(nxt.values())==total
        # Check one fixed site. Each incoming class is realized with exactly
        # its prescribed mass by putting the duplicated pair at slots 0,1.
        fixed = Counter()
        for u,m in mass.items():
            spellings = set(turns(u))
            weight = F(m,len(spellings))
            assert weight<=1
            for v in spellings:
                out = v[:1]+v
                assert out[1:]==out[:1]+out[2:]==v
                fixed[min(turns(out))]+=weight
        assert fixed==nxt
        largest=max(F(m,len(set(turns(w)))) for w,m in nxt.items())
        assert largest<=1
        # Check the formula on every class and count all spellings with
        # that many changes directly by choosing the edges and run labels.
        observed = Counter()
        worst = Counter()
        for w,m in nxt.items():
            ell = sum(x!=y for x,y in zip(w,w[1:]+w[:1]))
            assert 2<=ell<=6
            n = len(set(turns(w)))
            assert m==n*F(comb(6,ell),comb(k+1,ell))
            observed[ell]+=n
            worst[ell]=max(worst[ell],m)
        for ell in range(2,7):
            colorings = sum(len(set(v))==b and all(x!=y for x,y in zip(v,v[1:]+v[:1]))
                            for v in product(range(b),repeat=ell))
            assert observed[ell]==comb(k+1,ell)*colorings
        if k==11:
            assert worst[6]==F(1,77)
            print(b,"other letters, maximum mass at length twelve with six changes",worst[6])
        print(b,"letters",k+1,"slots","classes",len(nxt),"max mass per spelling",largest)
        mass = nxt


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for b in (2,3):
        upward(b)
    print("All rotation weights and spelling counts verified.")

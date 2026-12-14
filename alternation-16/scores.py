"""Exact arithmetic for circular binary sampling at width 16. Standard library."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
FILES = ("../six-exceptions/21141.bin", "../six-exceptions/18725.bin",
         "../threshold-16/offsets.bin", "runs.bin")
CASES = [(1,1,1,1), (4,1,1,4), (1,3,1,1), (1,5,1,1),
         (1,3,3,1), (1,10,10,1), (2,12,4,3), (3,4,12,2), (1,12,1,15)]


def rotations(x):
    for _ in range(17):
        yield x
        x = 2*(x % 65536) + x//65536


@lru_cache(None)
def census():
    tables = [(HERE/file).read_bytes() for file in FILES]
    assert all(len(t)==65536 and max(t)<=15 for t in tables)
    extras = [Counter() for _ in tables]
    for w in range(1,131071):
        ring = list(rotations(w))
        if w != min(ring):
            continue
        runs = sum(x%4==1 for x in ring)
        ell = sum(x%4==3 for x in ring)
        assert runs+ell==w.bit_count() and sum(x%4==2 for x in ring)==runs
        for table,counts in zip(tables,extras):
            jumps = [1+table[x%65536]-table[x//2] for x in ring]
            assert min(jumps)>=0 and sum(jumps)==17
            more = sum(v>0 for v in jumps)-2
            assert more>=0
            if more:
                counts[runs,ell] += more
    assert extras[:3] == [{(7,0):1},{(6,0):1},{(5,0):4,(4,0):5,(3,0):3}]
    assert extras[3] == {(5,0):2,(4,0):6,(4,1):1,(4,2):1,(4,3):1,(4,4):1,
                         (3,0):4,(3,6):1,(3,7):1}
    return tuple(tuple(sorted(t.items())) for t in extras)


def trace(a,b,c,d):
    s,t = F(2),a+d
    for _ in range(2,18):
        s,t = t,(a+d)*t-(a*d-b*c)*s
    return t


class Result(NamedTuple):
    lower: F
    upper: F
    table: str
    swap: bool
    mass: F
    baseline: F
    costs: tuple


def bounds(a,b,c,d):
    """Return two probability bounds, an attaining upper table and exact raw costs.

    Use integers or Fraction values. The weights are for 00, 01, 10, 11.
    Complement each bit before indexing when swap is true.
    """
    a,b,c,d = map(F,(a,b,c,d))
    if min(a,b,c,d)<=0:
        raise ValueError("all edge weights must be positive")
    swap = d<a
    if swap:
        a,b,c,d = d,c,b,a
    x,z = b*c/a**2,d/a
    mass = trace(a,b,c,d)
    k = a**17 + d**17
    base = k + 2*(mass-k)/17
    costs = tuple(a**17*sum(n*x**j*z**ell for (j,ell),n in terms)
                  for terms in census())
    i = costs.index(min(costs))
    if x<=1:
        low = x**7
    elif x<=z:
        low = min(x**6,4*x**5+5*x**4+3*x**3)
    else:
        low = min(x**6,2*x**5+10*x**4+6*x**3)
    assert a**17*low<=costs[i]
    return Result((base+a**17*low)/mass,(base+costs[i])/mass,
                  FILES[i],swap,mass,base,costs)


def selector(a,b,c,d):
    """Build the indicated upper rule. Pass a 16-bit integer, oldest bit first."""
    r = bounds(a,b,c,d)
    table = (HERE/r.table).read_bytes()
    flip = 65535 if r.swap else 0
    def choose(u):
        if not isinstance(u,int) or not 0<=u<65536:
            raise ValueError("expected a 16-bit integer")
        return table[u ^ flip]
    return choose


def polynomial(x):
    return x**3-2*x**2-10*x-6


def switches():
    lo = F(4511404664226,10**12)
    hi = lo+F(1,10**12)
    assert polynomial(lo)<0<polynomial(hi)
    assert F(2124006747,10**9)**2 < lo < hi < F(2124006748,10**9)**2
    assert 3*F(1226295867,10**9)**2 < lo < hi < 3*F(1226295868,10**9)**2
    for x in (F(9,2),lo,hi,F(5),F(9),F(20)):
        R = 2*x**5+10*x**4+6*x**3
        expressions = [R,2*x**5+11*x**4+2*x**3,2*x**5+12*x**4,
                       3*x**5+8*x**4,4*x**5+5*x**4,5*x**5]
        differences = [0,x-4,2*x-6,x**2-2*x-6,2*x**2-5*x-6,3*x**2-10*x-6]
        assert all(x>=0 for x in differences)
        assert [(p-R)/x**3 for p in expressions]==differences
        for z in (F(1), F(101,100), F(4), x, x+1):
            r = bounds(1,x,1,z)
            if z==1:
                assert r.upper==r.lower
                assert r.table==FILES[1 if x<=lo else 3]
            if x<=lo:
                assert r.lower==r.upper and r.table==FILES[1]
    print("Exact switch brackets and polynomial comparisons passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    switches()
    for f,t in zip(FILES,census()):
        print(f,dict(t))
    for weights in CASES:
        a,b,c,d = weights
        r = bounds(*weights)
        assert bounds(d,c,b,a)[:2] == r[:2]
        assert 0 < r.lower <= r.upper <= 1
        x = F(b*c,min(a,d)**2)
        if b*c<=a*d or a==d or x**3<=2*x**2+10*x+6:
            assert r.lower==r.upper
        if weights==(1,3,3,1):
            assert r.costs[3]==188082 and min(r.costs[:3])==271188
        if weights==(1,1,1,1):
            assert r.lower==r.upper==F(15423,131072)
        assert all(x.denominator==1 for x in (r.mass,r.baseline,*r.costs))
        print(",".join(map(str,weights)), "mass", r.mass, "base",r.baseline,
              "extras", *r.costs, "lower",r.lower, "upper",r.upper)
    direct = selector(2,12,4,3)
    reverse = selector(3,4,12,2)
    assert all(direct(u)==reverse(65535-u) for u in range(65536))
    print("Table and letter exchange checks passed")

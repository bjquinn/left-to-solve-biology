"""Width 16, binary circular weights. Python 3.10+, standard library only."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"high-change-16"))
import compare as high
assert Path(high.__file__).resolve()==HERE.parent/"high-change-16"/"compare.py"
earlier=high.earlier

FILES=tuple("../high-change-16/"+f if "/" not in f else f for f in high.FILES)+("bridge.bin",)
CASES=high.CASES + [(1,1,2,12),
                    (1,6,1,12),
                    (1,467,1,12),
                    (1,468,1,12),
                    (1,500,1,12),
                    (1,864,1,12),
                    (1,869,1,12),
                    (1,870,1,12),
                    (1,22463,1,12),
                    (1,22464,1,12),
                    (1,22465,1,12),
                    (12,1,500,1),
                    (2,49,62,29),
                    (1,2000,1,20),
                    (1,6000,1,20),
                    (1,100000,1,100)]
ORDER=(0,1,2,7,6,5)


@lru_cache(None)
def census():
    """Read every table. Include one representative per nonconstant circle."""
    tables = [(HERE/name).read_bytes() for name in FILES]
    assert all(len(t)==65536 and max(t)<=15 for t in tables)
    counters=[Counter() for t in tables]
    seen=set()
    for i in range(1,131071):
        if i in seen:
            continue
        cycle=list(earlier.rotations(i))
        assert len(set(cycle))==17
        seen.update(cycle)
        j=sum(w%4==1 for w in cycle)
        ell=i.bit_count()-j
        for t,count in zip(tables,counters):
            advances=[1+t[w%65536]-t[w//2] for w in cycle]
            assert min(advances)>=0 and sum(advances)==17
            moves=sum(u>0 for u in advances)
            assert moves>=2
            if moves>2:
                count[j,ell]+=moves-2
    assert len(seen)==131070
    assert tuple(tuple(sorted(c.items())) for c in counters[:7])==high.census()
    assert counters[7]=={(5,0):3,(4,0):4,(4,1):3,(4,2):3,
                         (3,0):3,(3,1):1,(3,2):1}
    return tuple(tuple(sorted(c.items())) for c in counters)


def bridge(x,z):
    """Excess divided by x^4 with the smaller repeat weight normalized to one."""
    s=z*z+z
    return 3*x+3*s+4+(s+3)/x


def switch(z):
    """Exact threshold from bridge.bin to cross.bin in the theorem."""
    z=F(z)
    s=z*z+z
    return (s*(z**3-1)+1)/(2*(s-1))


def interval(x,z):
    """First cheapest table number at a tie. Use exact comparisons throughout."""
    x,z=F(x),F(z)
    if not (x>0 and z>=12):
        raise ValueError("interval requires x>0 and z>=12")
    s=z*z+z
    if x<=1:
        return 0
    if x**3<=4*x*x+5*x+3:
        return 1
    if x*x<=(3*s-1)*x+s:
        return 2
    if x<=switch(z):
        return 7
    if x<=z**4+z**3:
        return 6
    return 5


def price_floor(x,z):
    """Previous lower bound outside the new region, exact minimum inside."""
    x,z=F(x),F(z)
    if z<12:
        return high.price_floor(x,z)
    i=interval(x,z)
    scaled={0:x**3,1:x*x,2:4*x+5+3/x,7:bridge(x,z),
            6:high.cross(x,z),5:high.stair(x,z)}
    return x**4*scaled[i]


def bounds(a,b,c,d):
    """Return probability bounds, upper rule, swap flag, mass, baseline and costs."""
    a,b,c,d=map(F,(a,b,c,d))
    if min(a,b,c,d)<=0:
        raise ValueError("all edge weights must be positive")
    swap=d<a
    if swap:
        a,b,c,d=d,c,b,a
    x,z=b*c/a**2,d/a
    mass=earlier.trace(a,b,c,d)
    k=a**17+d**17
    base=k+2*(mass-k)/17
    costs=tuple(a**17*sum(n*x**j*z**ell for (j,ell),n in terms)
                for terms in census())
    i=interval(x,z) if z>=12 else costs.index(min(costs))
    assert costs[i]==min(costs)
    low=a**17*price_floor(x,z)
    assert 0<low<=costs[i] and costs[5]<=costs[3]
    assert costs[5]==a**17*x**4*high.stair(x,z)
    assert costs[6]==a**17*x**4*high.cross(x,z)
    assert costs[7]==a**17*x**4*bridge(x,z)
    if z>=12:
        assert low==costs[i]
    return earlier.Result((base+low)/mass,(base+costs[i])/mass,FILES[i],swap,
                          mass,base,costs)


def selector(a,b,c,d):
    r=bounds(a,b,c,d)
    table=(HERE/r.table).read_bytes()
    flip=65535 if r.swap else 0
    def choose(u):
        if type(u)!=int or not 0<=u<65536:
            raise ValueError("expected a 16-bit integer")
        return table[u^flip]
    return choose


def check():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    for name,terms in zip(FILES,census()):
        print(name,dict(terms))
    for weights in CASES:
        r=bounds(*weights)
        a,b,c,d=weights
        assert bounds(d,c,b,a)[:2]==r[:2]
        assert 0<r.lower<=r.upper<=1
        assert all(n.denominator==1 for n in (r.mass,r.baseline,*r.costs))
        print(",".join(map(str,weights)), "mass",r.mass,"base",r.baseline,
              "extras",*r.costs,"lower",r.lower,"upper",r.upper)
    for x,which in zip((1,3,467,468,869,870,22464,22465),(0,1,2,7,7,6,6,5)):
        r=bounds(1,x,1,12)
        assert r.lower==r.upper and r.table==FILES[which]
        f=selector(1,x,1,12)
        g=selector(12,1,x,1)
        assert all(f(i)==g(i^65535) for i in range(65536))
    print("All six regions and letter exchange passed")


if __name__=="__main__":
    check()

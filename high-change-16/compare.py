"""Width 16, binary circular weights. Python 3.10+, standard library only."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"unequal-16"))
import scores as earlier
assert Path(earlier.__file__).resolve()==HERE.parent/"unequal-16"/"scores.py"

FILES = ("../six-exceptions/21141.bin", "../six-exceptions/18725.bin",
         "../threshold-16/offsets.bin", "../alternation-16/runs.bin",
         "../unequal-16/middle.bin", "stair.bin", "cross.bin")
CASES = earlier.CASES + [(1,7,4,2),(1,4,7,2),(1,10,10,3),(1,12,10,3),
                         (1,17,18,4),(1,20,16,4),(1,20,17,4),(1,30,25,5),
                         (1,33,27,5),(1,105,100,10),(1,111,100,10),
                         (4,18,17,5),(5,17,18,4),(1,1000,1010,100),
                         (1,1300,1,6),(1,1511,1,6),(1,1512,1,6),(1,1513,1,6)]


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
    assert tuple(tuple(sorted(c.items())) for c in counters[:5])==earlier.census()
    assert counters[5]=={(5,0):2,(4,0):6,(4,1):1,(4,2):1,(4,3):1,(4,4):1,
                         (3,0):4,(3,4):1,(3,5):1}
    assert counters[6]=={(5,0):3,(4,0):6,(4,1):1,(4,2):1,
                         (3,0):4,(3,4):1,(3,5):1}
    return tuple(tuple(sorted(c.items())) for c in counters)


def high(z):
    z=F(z)
    return max(4+4*z+2*z*z+z**3,z**4+z**3+2*z)


def stair(x,z):
    return 2*x+6+z+z**2+z**3+z**4+(4+z**4+z**5)/x


def cross(x,z):
    return 3*x+6+z+z**2+(4+z**4+z**5)/x


def three_floor(x,z):
    # Lower bounds when there are three extras at five runs.
    p=z**4/x
    high_degree=z**2*min(p,p**2,p**3)
    second=z*min(p**2,p**3)
    small=min(p,z/x,second/z**4,4/x)
    final=min(z-1,z*p,second,1,p+small)
    return 3*x+min(8+x*(z-1),7+z**3,6+2*z**2,
                   7+z**2+high_degree,7+z**2+3*z*p,
                   6+z+z**2+z*p+final)


def price_floor(x,z):
    """A lower bound in units of the smaller repeat weight to power 17."""
    x,z=F(x),F(z)
    old=earlier.price_floor(x,z)
    if x<=F(9,2):
        return old
    # Divide by x^4. The two five-run moves can include a repeated 1,
    # or both can be on circles with isolated ones.
    C=6+z+z**2+z**3+z**4
    mixed=(1+z)*x+10+6/x
    gain=min(x*z*(z-1), z**5-1+min(z**4-1,x-4))
    isolated=2*x+C+(6+gain)/x
    three=three_floor(x,z)
    return max(old,x**4*min(x*x,4*x,mixed,isolated,three))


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
    i=costs.index(min(costs))
    low=a**17*price_floor(x,z)
    assert 0<low<=costs[i] and costs[5]<=costs[3]
    assert costs[5]==a**17*x**4*stair(x,z)
    assert costs[6]==a**17*x**4*cross(x,z)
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
    for x,which in ((1300,"cross.bin"),(1511,"cross.bin"),(1512,"stair.bin"),(1513,"stair.bin")):
        r=bounds(1,x,1,6)
        assert r.lower==r.upper and r.table==which
        f=selector(1,x,1,6)
        g=selector(6,1,x,1)
        assert all(f(i)==g(i^65535) for i in range(65536))
    print("Direct tables, crossover and letter exchange passed")


if __name__=="__main__":
    check()

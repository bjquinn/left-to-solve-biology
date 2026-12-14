"""Check the cost formula by counting oriented shifts, with integer arithmetic."""
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from random import Random
sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimum import optimum, selector, FILES, HERE

if not __debug__:
    raise SystemExit("Enable assertions.")
tables = {r:(HERE.parent / path).read_bytes() for r,path in FILES.items()}
profiles = {}
for r,t in tables.items():
    assert len(t)==65536 and max(t)<16
    L,R = t[32767],t[65534]
    if r in "APQ":
        assert (L,R)==(0,15)
        assert all(min(1+s-L,1+R-s)>0 for s in range(16))
    else:
        assert L != R+1 and t[-1] in (L-1,R+1)
    # Every oriented binary word, including the two constant shifts.
    c = Counter()
    for w in range(131072):
        u,v = w>>1,w&65535
        a = 1+t[v]-t[u]
        assert a>=0
        y = ((w<<1)&131071)+(w>>16)
        j = (w & ~y).bit_count()
        ell = (w & y).bit_count()
        c[j,ell,int(a>0)] += 1
    assert sum(c.values())==131072 and c[0,17,1]==c[0,0,1]==1
    profiles[r] = c
print("All 655360 oriented binary shifts checked, including forwardness.")


def direct(m, x, r):
    # Exclude the all-ones context. Fill it recursively using the actual tables.
    def layer(k, y, name):
        mass = moves = 0
        for (j,ell,d),mult in profiles[name].items():
            if ell==17:
                continue
            term = mult*y**j*k**ell
            mass += term
            moves += term*d
        return mass,moves
    mass,moves = layer(m,x,r)
    if r in "VG":
        mass += m**17
        moves += m**17
    else:
        for k in range(1,m):
            z,t = layer(k,k,"A" if k==1 else "P")
            mass += z
            moves += t
        mass += 1
        moves += 1
    return mass,moves


def gap(m,x):
    return x**3*(x**2-(m*m+m+1)*x-m**5-m**4-1)


def bounds(m):
    low,split,high = (11,14,28) if m==2 else (25,42,114)
    S = m*m+m
    H = m**5+m**4+4
    delta = 15*((m**17-m)//17)-(1 if m==2 else 65)
    assert gap(m,low)<0<gap(m,low+1)
    assert low*m**15>delta and low>=2*m*m
    assert low**2 > 4*low+5+F(3,low) and low>5+F(3,low)
    # At x <= split compare the three heavy bounds with Q.
    assert 2+m >= 4
    assert 7+m**4 - split > 5+F(3,low)
    assert 6+S+2*m**4 - 2*split > 5+F(3,low)
    assert 7+m**2+m**3+m**4 + min(0,m-3)*split > 5+F(3,low)
    # At x >= split compare them with V,G,G respectively.
    margins = [1+m**4-S, m**4-m**3, (m-1)*split+1-m]
    assert min(margins)*split**4 - H*split**3 > delta
    # For three isolated five-run extras with a one-run surcharge.
    assert 2*m**5 >= (m-1)*high and m**8>=3*m**5
    t = F(m**5,m*m-m)
    loss = max(H*t**2, (m**4+4)*high**2)
    assert low*(m**15-loss)>delta
    # Isolate the switch using rational endpoints a millionth apart.
    a = 13772338 if m==2 else 45856487
    l,h = F(a,10**6),F(a+1,10**6)
    assert low+1 < l < h < m**3+m**4
    assert gap(m,l)<delta<gap(m,h)
    assert optimum(m,l/m,1).winners=='Q'
    assert optimum(m,h/m,1).winners=='V'
    print(f"m={m} penalty={delta} switch between {l} and {h}")


rng = Random(16)
trials = 0
for m in (2,3):
    bounds(m)
    for x in [F(1,100),F(1,2),F(3,2),F(107,21),F(10**9)]+list(map(F,range(1,121))):
        result = optimum(m,x/m,1)
        assert result==optimum(m,17,x/(17*m))
        scores = {}
        for name in tables:
            z,cost = direct(m,x,name)
            assert result.mass==z
            assert result.by_rule[name]+result.baseline==cost
            scores[name] = F(cost,z)
            trials += 1
        assert result.probability==min(scores.values())
        assert result.winners=="".join(k for k,v in scores.items() if v==min(scores.values()))
    assert optimum(m,1,1).excess==(65 if m==2 else 794)
    for x,r in ((F(1,3),'A'),(1,'AP'),(2,'P'),(6,'Q'),(m**3+m**4,'VG'),(120,'G')):
        r0 = optimum(m,F(x)/m,1)
        assert r0.winners==r
        for order in ("ACGT"[:m+1],"TGCA"[:m+1]):
            choose = selector(order,F(x)/m,1)
            words = [s*17 for s in order]
            for k in range(1,m+1):
                words += [order[0]+order[k]*16,order[k]*16+order[0]]
            for k in range(m+1):
                words.extend("".join(rng.choices(order[k:],k=17)) for _ in range(100))
            for w in words:
                a,b = choose(w[:-1]),choose(w[1:])
                assert 0<=a<=15 and 0<=b<=15 and 1+b>=a
                letter = next(t for t in order if t in w[:-1])
                k = order.index(letter)
                if k and r[0] in "VG":
                    assert a==tables[r[0]][-1]
                elif k==m:
                    assert a==tables["A"][-1]
                else:
                    bits = int("".join("0" if ch==letter else "1" for ch in w[:-1]),2)
                    assert a==tables[r[0] if not k else "P" if m-k==2 else "A"][bits]
for invalid in ((1,1,1),(4,1,1),(2,0,1),(3,1,-1)):
    try:
        optimum(*invalid)
    except ValueError:
        continue
    raise AssertionError(invalid)
print(trials,"exact prices matched. Both alphabet sizes, all five rules and selector checks passed.")

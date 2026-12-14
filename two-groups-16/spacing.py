"""Exact sampling for a binary mask priced by separated ones.

Run from two-groups-16 with its original sibling directories. Python 3.10+.
"""
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
from typing import NamedTuple
from collections import Counter

HERE = Path(__file__).resolve().parent
binary = run_path(str(HERE/"optimum.py"))
NECKLACES = (0,2,28,208,880,2112,2688,1536,256)


class Solution(NamedTuple):
    probability: F
    rule: str
    mass: F
    baseline: F
    excess: F


def solve(prices):
    """Nine rational prices in order 0 through 8. Reject unsupported curves."""
    p = tuple(map(F,prices))
    if len(p)!=9 or min(p)<0:
        raise ValueError("expected nine nonnegative weights")
    constants = p[0]+p[8]
    z = constants+17*sum(n*w for n,w in zip(NECKLACES,p))
    if not z:
        raise ValueError("zero total mass")
    base = constants+2*(z-constants)/17
    if all(p[i]>=p[i+1] for i in range(1,8)):
        extra,name = p[7],"A"
    elif all(p[i]<=p[i+1] for i in range(1,8)):
        extra,name = min((p[6],"P"),(4*p[5]+5*p[4]+3*p[3],"Q"))
        floor = min(6*p[5],5*p[5]+2*p[4],4*p[5]+6*p[4])
        if extra>floor:
            raise ValueError("curve outside the proved increasing region")
    else:
        raise ValueError("curve outside the proved monotone regions")
    return Solution((base+extra)/z,name,z,base,extra)


def geometric(x):
    """Price a word at x to the maximum number of nonadjacent ones."""
    x = F(x)
    if x<=0:
        raise ValueError("expected positive ratio")
    return solve(x**j for j in range(9))


def separated(w):
    """Cycle independent-set size by conditioning on the initial position."""
    bits = [int(i) for i in format(w,"017b")]
    def path(items):
        before,last = 0,0
        for bit in items:
            before,last = last,max(last,before+bit)
        return last
    return max(path(bits[1:]),bits[0]+path(bits[2:-1]))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    amounts = Counter()
    moves = {r:Counter() for r in "APQ"}
    tables = {r:binary["table"](r) for r in moves}
    for w in range(131072):
        k = separated(w)
        amounts[k]+=1
        for r,t in tables.items():
            adv = 1+t[w&65535]-t[w>>1]
            assert adv>=0
            moves[r][k]+=int(adv>0)
    assert [amounts[i] for i in range(9)] == [17*n+int(i in (0,8)) for i,n in enumerate(NECKLACES)]
    examples = [tuple(F(j+1)**2 for j in range(9)),
                tuple(F(9-j)**2 for j in range(9)),
                tuple(F(1) if i<6 else F(4) for i in range(9))]
    for x in map(F,("1/100","1/2","1","2","5","5096/1000","5097/1000","6","100")):
        ans = geometric(x)
        assert ans.excess==binary["layer"](x)[0]
        print("ratio",x,"rule",ans.rule,"excess",ans.excess,"probability",ans.probability)
        examples.append(tuple(x**i for i in range(9)))
    for p in examples:
        ans = solve(p)
        assert ans.mass==sum(p[k]*v for k,v in amounts.items())
        observed = {r:sum(p[k]*v for k,v in counts.items()) for r,counts in moves.items()}
        assert observed[ans.rule]==min(observed.values())==ans.excess+ans.baseline
    for outside in ((0,0,0,0,0,0,0,0,0),(1,1,1,1,1,1,100,101,102),(1,2,1,2,1,2,1,2,1)):
        try:
            solve(outside)
        except ValueError:
            continue
        raise AssertionError("unsupported prices accepted")
    print("All 131072 cycle sizes counted. All pricing checks passed.")

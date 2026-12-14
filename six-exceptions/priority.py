"""Exact evaluation of the circular priority optimum at width 16.

Use equal-letter weight A and different-letter weight H, both positive integers.
All tests use only the local table files and the Python standard library.
"""
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLES = ("21141.bin", "18725.bin", "../threshold-16/offsets.bin")


def group():
    tables = [(HERE/name).read_bytes() for name in TABLES]
    for t in tables:
        assert len(t)==65536 and max(t)<=15
        assert t[32767]==0 and t[65534]==15
    counts = Counter()
    for x in range(1,131071):
        y = (x>>1) + (x%2)*65536
        ones = x.bit_count()
        j = (x & ~y).bit_count()
        assert 1<=j<=8
        ell = ones-j
        assert ell==(x & y).bit_count()
        steps = tuple(1+t[x%65536]-t[x//2] for t in tables)
        assert min(steps)>=0
        # A boundary window that hides a unique minimum can take any offset.
        if x//2==65535 or x%65536==65535:
            assert min(steps)>0
        counts[j,ell,tuple(v>0 for v in steps)] += 1
    assert sum(counts.values())==131070
    return counts


def check(q,A,H,counts):
    assert q>=2 and A>=H>0
    def Z(m):
        return (A+(m-1)*H)**17+(m-1)*(A-H)**17

    constant = A**17
    base = q*constant + 2*((Z(q)-q*constant)//17)
    best = base
    baseline_rule = base
    lower = base + q*(q-1)//2*H**14*A**3
    order = []
    for b in range(1,q):
        d = A+(b-1)*H
        y = b*H*H
        mass = 0
        paid = [0,0,0]
        for (j,ell,fees),multiplicity in counts.items():
            weight = multiplicity*A**(17-2*j-ell)*y**j*d**ell
            mass += weight
            for i,fee in enumerate(fees):
                paid[i] += fee*weight
        assert mass == Z(b+1)-Z(b)-constant and mass%17==0
        extra = [v-2*(mass//17) for v in paid]
        pol = lambda j: A**(17-2*j)*y**j
        assert extra == [pol(7),pol(6),3*pol(3)+5*pol(4)+4*pol(5)]
        if q<=4:
            assert min(extra) == min(pol(7),pol(6))
        order.append(extra.index(min(extra)))
        best += min(extra)
        baseline_rule += extra[1]
    assert lower<=best<=baseline_rule<=Z(q)
    print("q", q, "repeat weight", Fraction(A,H), "tables by increasing b", order,
          "lower", lower, "priority", best, "denominator", Z(q),
          "old minus new", baseline_rule-best)
    return (lower,best,Z(q),baseline_rule)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    data = group()
    assert check(4,1,1,data)[:3] == (2021161090,2021161878,17179869184)
    for A,H in [(5,4),(3,2),(2,1),(4,1),(10,1)]:
        check(4,A,H,data)
    for q in (2,3,6,7,10,30):
        for A,H in ((1,1),(2,1)):
            check(q,A,H,data)

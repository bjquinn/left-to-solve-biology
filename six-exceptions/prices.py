"""Exact sums for binary circles with weights on adjacent letters."""
from fractions import Fraction as F
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
TABLES = ("21141.bin", "18725.bin", "../threshold-16/offsets.bin")
EXCESS = [Counter({(7,0):1}), Counter({(6,0):1}),
          Counter({(3,0):3, (4,0):5, (5,0):4})]
CASES = [(4,1,1,4), (2,3,1,4), (2,4,1,5),
         (2,8,1,9), (4,36,3,37), (1,1,1,1), (10,11,10,10)]


def rotations(x):
    for _ in range(17):
        yield x
        x = 2*(x % 65536) + x//65536


def check_tables():
    tables = [(HERE/name).read_bytes() for name in TABLES]
    assert all(len(t)==65536 and max(t)<=15 for t in tables)
    excess = [Counter() for _ in tables]
    patterns = Counter()
    near = []
    for x in range(1,131071):
        if x != min(rotations(x)):
            continue
        circle = list(rotations(x))
        j = sum(y % 4 == 1 for y in circle)
        ell = sum(y % 4 == 3 for y in circle)
        assert 1 <= j <= 8 and j+ell == x.bit_count()
        assert j == sum(y % 4 == 2 for y in circle)
        assert 17-2*j-ell == sum(y % 4 == 0 for y in circle)
        if j == 8:
            near.append(x)
        patterns[j,ell] += 1
        for costs,table in zip(excess,tables):
            jumps = [1+table[y % 65536]-table[y//2] for y in circle]
            assert min(jumps)>=0 and sum(jumps)==17
            extra = sum(z>0 for z in jumps)-2
            assert extra >= 0
            if extra:
                costs[j,ell] += extra
    print("Extra moves by counts of 01 and 11", [dict(v) for v in excess])
    assert excess == EXCESS and sum(patterns.values()) == 7710
    print("Eight runs", near)
    assert near == [21845,43691]
    return patterns


def trace17(a,b,c,d):
    # Trace recurrence for powers of a two-by-two matrix.
    s, t = 2, a+d
    for _ in range(2,18):
        s, t = t, (a+d)*t-(a*d-b*c)*s
    return t


def score(a,b,c,d,patterns):
    assert min(a,b,c,d)>0 and d>=a
    x, z = F(b*c,a*a), F(d,a)
    assert x <= z or x**5 <= 2
    def weight(j,l):
        return a**(17-2*j-l)*(b*c)**j*d**l
    base = a**17+d**17
    circles = sum(n*weight(*k) for k,n in patterns.items())
    normalizer = trace17(a,b,c,d)
    assert base+17*circles == normalizer
    extras = [sum(n*weight(*k) for k,n in coeff.items()) for coeff in EXCESS]
    exact = a**17*min(x**7,x**6,4*x**5+5*x**4+3*x**3)
    assert exact == min(extras)
    best = [i for i,v in enumerate(extras) if v==exact]
    print((a,b,c,d), "x =", x, "tables", best, "baseline numerator", base+2*circles,
          "extra", exact, "normalizer", normalizer)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    data = check_tables()
    for case in CASES:
        score(*case,data)

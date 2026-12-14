"""Exact binary forward sampling at width 16, circular pair weights.

Python 3.10 or later, standard library. All arithmetic is rational.
The cost function needs no data files. selector() reads one sibling table.
"""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
RULES = "APQNVG"
FILES = dict(zip(RULES, (
    '../six-exceptions/21141.bin',
    '../six-exceptions/18725.bin',
    '../threshold-16/offsets.bin',
    '../six-rules-16/bridge.bin',
    '../high-change-16/cross.bin',
    '../high-change-16/stair.bin')))

# Count extra moves by (runs of ones, number of 11 edges).
PROFILES = {
    "A": {(7,0):1},
    "P": {(6,0):1},
    "Q": {(5,0):4, (4,0):5, (3,0):3},
    "N": {(5,0):3, (4,2):3, (4,1):3, (4,0):4, (3,2):1, (3,1):1, (3,0):3},
    "V": {(5,0):3, (4,2):1, (4,1):1, (4,0):6, (3,5):1, (3,4):1, (3,0):4},
    "G": {(5,0):2, (4,4):1, (4,3):1, (4,2):1, (4,1):1, (4,0):6,
          (3,5):1, (3,4):1, (3,0):4},
}


class Result(NamedTuple):
    probability: F
    winners: str
    swap: bool
    mass: F
    baseline: F
    extras: tuple


def optimum(a,b,c,d):
    """Minimum probability and all winners among the six normalized rules.

    Pass edge weights in the order 00, 01, 10, 11. Use integers, decimal
    strings or fractions. A float is interpreted as its exact binary value.
    """
    a,b,c,d = map(F,(a,b,c,d))
    if min(a,b,c,d)<0 or max(a,d)==0:
        raise ValueError("expected nonnegative weights and positive total mass")
    swap = d<a
    if swap:
        a,b,c,d = d,c,b,a
    # Trace recurrence from the characteristic polynomial of a 2 by 2 matrix.
    prev,mass = F(2),a+d
    for _ in range(2,18):
        prev,mass = mass,(a+d)*mass-(a*d-b*c)*prev
    k = a**17+d**17
    base = k+2*(mass-k)/17

    def charge(j,ell):
        return a**(17-2*j-ell)*(b*c)**j*d**ell

    costs = tuple(sum(n*charge(*key) for key,n in PROFILES[r].items())
                  for r in RULES)
    best = min(costs)
    names = "".join(r for r,v in zip(RULES,costs) if v==best)
    return Result((base+best)/mass,names,swap,mass,base,costs)


def selector(a,b,c,d):
    """Return an optimal deterministic choice function on 16-bit integers."""
    result = optimum(a,b,c,d)
    table = (HERE/FILES[result.winners[0]]).read_bytes()
    if len(table)!=65536 or max(table)>15:
        raise ValueError("invalid table")
    flip = 65535 if result.swap else 0

    def choose(window):
        if type(window) is not int or not 0<=window<65536:
            raise ValueError("expected a 16-bit integer")
        return table[window^flip]
    return choose


def census(table):
    assert len(table)==65536 and max(table)<=15
    seen = set()
    profile = Counter()
    for least in range(1,131071):
        if least in seen:
            continue
        ring = []
        w = least
        for _ in range(17):
            assert w not in seen
            ring.append(w)
            seen.add(w)
            w = 2*(w%65536)+w//65536
        assert w==least
        j = sum(w%4==1 for w in ring)
        ell = sum(w%4==3 for w in ring)
        advances = [1+table[w%65536]-table[w//2] for w in ring]
        assert min(advances)>=0 and sum(advances)==17
        extra = sum(a>0 for a in advances)-2
        assert extra>=0
        if extra:
            profile[j,ell] += extra
    assert len(seen)==131070
    return dict(profile)


CASES = [
    (1,1,1,1),
    (4,1,1,4),
    (1,3,1,1),
    (1,5,1,1),
    (1,3,3,1),
    (1,10,10,1),
    (2,12,4,3),
    (3,4,12,2),
    (1,12,1,15),
    (1,5,4,2),
    (1,8,16,4),
    (1,6,18,6),
    (1,3,6,3),
    (1,30,100,4),
    (1,7,4,2),
    (1,4,7,2),
    (1,10,10,3),
    (1,12,10,3),
    (1,17,18,4),
    (1,20,16,4),
    (1,20,17,4),
    (1,30,25,5),
    (1,33,27,5),
    (1,105,100,10),
    (1,111,100,10),
    (4,18,17,5),
    (5,17,18,4),
    (1,1000,1010,100),
    (1,1300,1,6),
    (1,1511,1,6),
    (1,1512,1,6),
    (1,1513,1,6),
    (1,1,2,12),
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
    (1,100000,1,100),
    (1,25,1,3),
    (1,26,1,3),
    (1,107,1,3),
    (1,108,1,3),
    (1,109,1,3),
    (3,1,26,1),
    (1,47,1,4),
    (1,48,1,4),
    (1,119,1,6),
    (1,120,1,6),
    (4,2500,1,27),
    (4,2501,1,27),
    (1,167,1,7),
    (1,168,1,7),
    (1,174,1,7),
    (1,175,1,7),
    (1,2743,1,7),
    (1,2744,1,7),
    (1,2745,1,7),
    (10000,15627570787,1,67501),
    (0,1,1,1),
    (2,1,1,0),
    (1,1,0,2),
    (1,0,7,3),
    (0,0,0,1),
    (1,0,0,0),
    (1,0,0,1),
    (10,450,1,11),
    (10,490,1,11),
    (10,500,1,12),
    (4,81,1,5),
    (3,46,1,4),
    (3,47,1,4),
    (3,48,1,4),
    (3,50,1,4),
    (4,1,48,3),
    (10,600,1,14),
    (10,640,1,14),
    (10,660,1,14),
    (10,1200,1,18),
    (1,10,1,2),
    (1,11,1,2),
    (1,12,1,2),
    (1,23,1,2),
    (1,24,1,2),
    (1,25,1,2),
    (2,49,1,5),
    (2,100,1,5),
    (1,6,2,2),
    (2,1,10,1),
    (2,3,4,1),
    (2,5,5,1)]


def check():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    profiles = set()
    for name in RULES:
        data = (HERE/FILES[name]).read_bytes()
        original = census(data)
        reflected = census(data[::-1])
        assert original==PROFILES[name]
        assert reflected=={(j,17-2*j-ell):n for (j,ell),n in original.items()}
        for p in (original,reflected):
            profiles.add(tuple(sorted(p.items())))
        print(name,original)
    assert len(profiles)==12
    for weights in CASES:
        r = optimum(*weights)
        a,b,c,d = weights
        assert optimum(d,c,b,a).probability==r.probability
        assert all(v.denominator==1 for v in (r.mass,r.baseline,*r.extras))
        assert 0<r.probability<=1
        print(",".join(map(str,weights)),"mass",r.mass,"base",r.baseline,
              "extras",*r.extras,"winners",r.winners,"probability",r.probability)
    print("Twelve distinct profiles and exact scores verified")


if __name__=="__main__":
    check()

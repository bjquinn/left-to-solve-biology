"""Exact move probabilities under a symmetric four-letter Markov model."""
from fractions import Fraction
from math import comb
from pathlib import Path
from runpy import run_path

# This file can live beside run.py or in the research note next to the evidence.
here = Path(__file__).resolve().parent
witness = here / "run.py"
if not witness.is_file():
    witness = here.parent / "evidence-15-16" / "run.py"
proof = run_path(str(witness))
tree = proof["TREE"]
check = proof["require"]
n = 31
Z = 1 << 64


def extend(b, old, new):
    """Polynomial for one step, evaluated at Z, one Z per equal letter pair."""
    if old == 0:
        return Z if new == 0 else b
    return 1 if new == 0 else Z + b - 1


def histogram():
    charged = total = 0
    for b in range(4):
        # First read the final bit of the context, then the common 29 bits.
        states = {(0, tree[30][0][0], 0): 1}
        if b:
            states[0, tree[30][0][1], 1] = b
        for h in range(29, 0, -1):
            dest = {}
            for (p, s, last), v in states.items():
                for u in range(2 if b else 1):
                    k = (tree[h+1][p][u], tree[h][s][u], u)
                    dest[k] = dest.get(k, 0) + v * extend(b, last, u)
            states = dest
        # Finish the prefix by adding the first letter of the context.
        for (p, s, last), v in states.items():
            for a, x in enumerate(tree[1][p]):
                check(x <= s + 1)
                inc = v * extend(b, last, a)
                total += inc
                if x != s + 1:
                    charged += inc
        # The minimum has to appear. An all-one mask is constant and pays.
        impossible = b * (Z + b - 1)**30
        total -= impossible
        charged -= impossible
    check(total == 4 * (Z + 3)**30)
    hist = [(charged >> (64*i)) & (Z-1) for i in range(31)]
    check(sum(hist) == 446292195331682704 and hist[-1] == 4)
    check(sum(v * Z**i for i, v in enumerate(hist)) == charged)
    for i, v in enumerate(hist):
        check(v <= 4 * comb(30,i) * 3**(30-i))
    return hist


def lower_count(A, B):
    """Combine a count of cheap cuts and a bound using mean advance one."""
    result = 4 * A**30
    slack = 14 * result
    necklaces = 0
    for r in range(2,32):
        t = n - r
        words = comb(n,r) * (3**r + 3 * (-1)**r)
        check(words % n == 0)
        necklaces += words // n
        weights = [A**t * B**(r-1)] * r
        if t:
            weights.extend([A**(t-1) * B**r] * t)
        result += (words // n) * sum(sorted(weights)[:3])
        slack += (words // n) * 14 * min(weights)
    check(n * necklaces + 4 == 4**n)
    unit = 4 * (A + 3*B)**30
    return max(result, (unit + slack + 14)//15)


def bounds(hist, repeat):
    """Probability of an identical next letter. The other three choices are equal."""
    p = Fraction(repeat)
    check(0 <= p <= 1)
    A, B = 3 * p.numerator, p.denominator - p.numerator
    normalizer = 4 * (A + 3*B)**30
    used = sum(v * A**s * B**(30-s) for s, v in enumerate(hist))
    lo = lower_count(A,B)
    check(lo <= used <= normalizer)
    return Fraction(lo,normalizer), Fraction(used,normalizer)


if __name__ == "__main__":
    hist = histogram()
    print("By equal adjacent pairs, 0 through 30")
    print(*hist)
    print("Repeat probability | lower bound | exact sampler rate | upper minus lower")
    for p in ["0", "1/10", "1/4", "1/2", "3/4", "9/10", "1"]:
        lo, used = bounds(hist, p)
        print(p,lo,used,used-lo,sep=" | ")
        if p == "1/4":
            check(used == lo == Fraction(27893262208230169,288230376151711744))
        if p == "1":
            check(lo == used == 1)

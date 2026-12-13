"""Exact weighted counts for a width-16 minimum-based sampler. No dependencies."""
from fractions import Fraction
from itertools import permutations, combinations_with_replacement
from pathlib import Path
import sys

T = Path(__file__).resolve().parents[1].joinpath("binary-optimum", "offsets.bin").read_bytes()


def rule(window, order, flip_last=False):
    """Use the common table, optionally exchanging the two final symbols."""
    if len(window) != 16:
        raise ValueError("expected 16 letters")
    ranks = [order.index(a) for a in window]
    low = min(ranks)
    if low >= len(order) - 2:
        one = len(order) - (2 if flip_last else 1)
        bits = [x == one for x in ranks]
    else:
        bits = [x != low for x in ranks]
    return T[sum(int(v) << i for i, v in enumerate(reversed(bits)))]


def weighted(w):
    """Integer letter weights in priority order. Normalize only at the end."""
    if len(w) < 2 or not all(type(a) is int and a > 0 for a in w):
        raise ValueError("need positive integer weights")
    denom = sum(w)**17
    constants = sum(a**17 for a in w)
    baseline = constants + 2 * ((denom - constants)//17)
    assert (denom - constants) % 17 == 0
    flip = w[-2] > w[-1]
    extra = lower = 0
    for i, a in enumerate(w[:-1]):
        c = sum(w[i+1:])
        small, big = sorted((a, c))
        lower += min(small**11 * big**6, 64*small**14 * big**3)
        if flip and i == len(w)-2:
            a, c = c, a
        extra += a**11 * c**6
    return baseline, lower, extra, denom


def mask_check(w):
    """Independent count using all 131072 overlapping binary masks."""
    assert len(T) == 65536 and max(T) < 16 and (T[32767], T[65534]) == (0, 15)
    result = total = 0
    masses = [0] * 18
    # Earlier minima have at least one zero. The final pair is treated
    # as one genuine binary rule including both constant words.
    for i, a in enumerate(w[:-1]):
        c = sum(w[i+1:])
        final = i == len(w)-2
        if final and a > c:
            a, c = c, a
        for r in range(18 if final else 17):
            masses[r] += a**(17-r) * c**r
    for x in range(131072):
        step = 1 + T[x & 65535] - T[x >> 1]
        assert step >= 0
        mass = masses[x.bit_count()]
        total += mass
        if step:
            result += mass
    base, lower, extra, denom = weighted(w)
    assert total == denom and result == base + extra and extra >= lower
    return Fraction(result, total)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    for weights in [(1, 1, 1, 1), (3, 3, 2, 2), (4, 2, 3, 1), (1, 3), (3, 1), (1, 1, 1, 1, 1)]:
        d = mask_check(weights)
        b, lo, ex, total = weighted(weights)
        print(weights, "base", b, "lower excess", lo, "achieved excess", ex,
              "exact for order", ex == lo, "density", d)
    print("All distinct orders of weights 3,3,2,2")
    for w in sorted(set(permutations((3, 3, 2, 2)))):
        b, lo, ex, total = weighted(w)
        d = mask_check(w)
        print(w, "lower extra", lo, "table extra", ex, "per", total)

    # A finite stress test of the adjacent-exchange conclusion. The proof
    # for all real probabilities is given in the accompanying note.
    cases = 0
    for values in combinations_with_replacement(range(4, 9), 4):
        if min(values) * 5 < sum(values):
            continue
        cases += 1
        rows = [weighted(p) for p in set(permutations(values))]
        assert all(lo == ex for _, lo, ex, _ in rows)
        assert weighted(values)[2] == min(ex for _, _, ex, _ in rows)
    print("Sorted-order checks", cases)

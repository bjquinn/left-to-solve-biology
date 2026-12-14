"""Integer checks for the five-row certificate and its direct-shift size bound."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROWS = runpy.run_path(str(HERE / 'test.py'))['ROWS']
T = (ROOT / 'binary-optimum/offsets.bin').read_bytes()
P = {u: p for u, p, *_ in json.loads((ROOT / 'pair-rule-16/rules.json').read_bytes())}
S, L = 18725, 4681
HARD = [
    (S, 4, [8, 7, 6, 5, 4, 3, 2, 1, 8, 7, 6, 5, 4, 3, 2, 1, 9]),
    (S, 1, [8, 7, 6, 5, 4, 3, 2, 1, 8, 7, 6, 5, 4, 3, 2, 1, 0]),
    (S, 2, [2, 1, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 7, 6, 5, 4, 3]),
    (S, 3, [4, 3, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 5]),
    (L, 2, [4, 6, 5, 4, 3, 2, 1, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5]),
]


def windows(x):
    word = format(x, '017b') * 2
    return [int(word[h+1:h+17], 2) for h in range(17)]


def twos():
    # Two jumps cut the circle into two intervals. Each interval chooses
    # one target outside it. A nonempty interval cannot target its own hole.
    for i, j in combinations(range(17), 2):
        for a in list(range(i)) + list(range(j, 17)):
            for b in range(i, j):
                yield [((a if i <= h < j else b) - h - 1) % 17 for h in range(17)]


def verify_rows():
    assert len(T) == 65536 and len(P) == 103
    for u, f, lo, hi in ROWS:
        assert u & f == f and u not in P and lo <= T[u] <= hi
    pairs = list(twos())
    assert len(pairs) == len(set(map(tuple, pairs))) == 6936
    for w in pairs:
        steps = [1 + b - a for a, b in zip(w, w[1:] + w[:1])]
        assert min(steps) >= 0 and sum(j > 0 for j in steps) == 2 and max(w) <= 15
    # Match the human-readable table of distances, including both inequalities.
    for x, h, first, d, last, e, lo, hi in (
        (S,2,4,11,9473,6,3,9), (S,11,20,9,18722,3,5,5),
        (S,14,4,12,18722,3,2,5), (S,16,4,11,18722,4,3,6),
        (L,7,4,11,8449,6,3,9), (L,16,4,9,18722,3,5,5)):
        v = windows(x)[h]
        free, a, _ = next(row[1:] for row in ROWS if row[0] == first)
        assert first & (65535 >> d) == free & (65535 >> d) == v >> d
        free, _, b = next(row[1:] for row in ROWS if row[0] == last)
        assert last >> e == free >> e == v & (65535 >> e)
        assert (a-d, b+e) == (lo, hi)
    for x in (S, L):
        low, high = [0]*17, [15]*17
        for h, v in enumerate(windows(x)):
            for u, free, a, b in ROWS:
                for d in range(16):
                    # Probe first, then the hole window at distance d.
                    tail = (1 << (16-d))-1
                    if u & tail == v >> d and u & tail & ~free == 0:
                        low[h] = max(low[h], a-d)
                    # Hole window first, then the probe.
                    if u >> d == v & tail and u >> d & ~(free >> d) == 0:
                        high[h] = min(high[h], b+d)
        rem = [w for w in pairs if all(i <= j <= k for i, j, k in zip(low, w, high))]
        if x == S:
            assert rem and all((w[14], w[16]) == (2, 6) for w in rem)
        else:
            assert rem and all(w[1] != 6 for w in rem)
        print(x, 'two-move walks remaining', len(rem), 'of', len(pairs))
    for x, k, w in HARD:
        assert w in pairs and ((w[14], w[16]) != (2, 6) if x == S else w[1] == 6)
    for b in (2, 3):
        price = sum(b**f.bit_count() for u, f, _, _ in ROWS)
        assert price == sum(b**k for x, k, w in HARD)
        print('b', b, 'row cost and witness weight', price)


def price_rows():
    # For each (mask, exact answer), list which mandatory free positions
    # suffice to exclude each witness at one hole by one forward comparison.
    possible = defaultdict(set)
    for i, (x, k, w) in enumerate(HARD):
        for v, j in zip(windows(x), w):
            for d in range(15):  # d >= 15 cannot separate two legal answers
                for prefix in range(1 << d):
                    # The probe precedes v.
                    f = v >> d
                    u = (prefix << (16-d)) | f
                    for p in {T[u], P.get(u, T[u])}:
                        if p > j+d:
                            possible[u, p].add((f, i))
                    # The probe follows v.
                    f = (v << d) & 65535
                    u = f | prefix
                    for p in {T[u], P.get(u, T[u])}:
                        if j > p+d:
                            possible[u, p].add((f, i))
    weights = [sum(2**k for i, (_, k, _) in enumerate(HARD) if z >> i & 1)
               for z in range(32)]
    best = [0]*7
    unions = 0
    for (u, p), outcomes in possible.items():
        # Any useful subset of exclusions needs at least the union of its bits.
        masks = {0}
        for f, _ in outcomes:
            masks |= {m | f for m in masks}
        for free in masks:
            hit = 0
            for f, i in outcomes:
                if f & ~free == 0:
                    hit |= 1 << i
            r = free.bit_count()
            assert weights[hit] <= 2**r, (u, p, free, hit)
            best[min(6, r)] = max(best[min(6, r)], weights[hit])
            unions += 1
    print('Probe/answer pairs with a conflict', len(possible), 'unions checked', unions)
    print('Greatest binary weights at minimal free sets of sizes 0 to 5, then 6+', best)
    assert best == [0, 2, 4, 8, 16, 32, 34]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    verify_rows()
    price_rows()

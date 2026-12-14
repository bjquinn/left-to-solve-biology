"""Exact bounds for the count paths. Python 3.10 or later, no solver."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import factorial, prod


def compositions(n, b):
    if b == 1:
        yield (n,)
    else:
        for j in range(1, n - b + 2):
            for rest in compositions(n - j, b - 1):
                yield (j,) + rest


def change(c, j, delta):
    v = list(c)
    v[j] += delta
    return tuple(v)


def count(c):
    return factorial(sum(c)) // prod(map(factorial, c))


def deletion(c):
    # Pick a letter with at least two copies so every letter stays visible.
    if sorted(c) == [1, 2, 3]:
        weight = [{1: 0, 2: 7, 3: 13}[v] for v in c]
    else:
        weight = [v * (v - 1) for v in c]
    return {j: Fraction(w, sum(weight)) for j, w in enumerate(weight) if w}


def witnesses(c, js):
    # Exact minimum union count by enumerating all locations of one
    # specified hole per bad letter. At most three holes are needed.
    k = len(js)
    covered = Counter()
    for word in product(range(len(c)), repeat=k):
        rest = tuple(v - word.count(j) for j, v in enumerate(c))
        if min(rest) < 0:
            continue
        ways = count(rest)
        for h in product(range(k), repeat=k):
            if any(word[i] == j for i, j in zip(h, js)):
                covered[h] += ways
    assert len(covered) == k**k
    return min(covered.values())


def check(b):
    target = {2: 62, 3: 540}[b]
    initial = {c: Fraction(count(c)) for c in compositions(6, b)}
    mass = initial
    print("Non-anchor letters", b, "total mass", target)
    for r in range(6, 2, -1):
        assert sum(mass.values()) == target
        nxt = Counter()
        for c, m in sorted(mass.items()):
            full = 90 * count(c) / m
            assert full >= {3: 1, 4: 6, 5: 25, 6: 90}[r]
            if r == 3:
                if c == tuple(sorted(c)):
                    print(c, "mass", m, "units", int(full))
                continue
            flow = {j: p*m for j, p in deletion(c).items()}
            assert sum(flow.values()) == m
            pair, one = [], []
            for j, x in flow.items():
                d = change(c, j, -1)
                assert min(d) > 0
                nxt[d] += x
                pair.append(90 * count(change(d, j, -1)) / x)
            for size in range(1, len(flow)+1):
                for group in combinations(flow, size):
                    one.append(90 * witnesses(c, group) / sum(flow[j] for j in group))
            assert min(pair) >= {4: 1, 5: 4, 6: 16}[r]
            assert min(one) >= {4: 1, 5: 9, 6: 55}[r]
            if c == tuple(sorted(c)):
                print(c, "mass", m, "units", int(min(pair)), int(min(one)), int(full))
        mass = nxt
    mass = initial
    for r in range(7, 13):
        nxt = Counter()
        for d, w in mass.items():
            for j, v in enumerate(d):
                x = w * v / (r-1)
                assert x <= count(change(d, j, -1))
                nxt[change(d, j, 1)] += x
        assert sum(nxt.values()) == target
        assert all(x <= count(c) for c, x in nxt.items())
        mass = nxt
    print("All extensions through twelve verified")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check(2)
    check(3)

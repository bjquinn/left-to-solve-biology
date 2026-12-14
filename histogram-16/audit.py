"""Explicit audit with strings, integer path multiplicities and no solver."""
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path


def audit(b):
    alphabet = tuple(range(b))
    layer = {}
    for r in (3, 4, 5, 6):
        layer[r] = {}
        for u in product(alphabet, repeat=r):
            c = tuple(u.count(i) for i in alphabet)
            if all(c):
                layer[r].setdefault(c, []).append(u)
    target = sum(map(len, layer[6].values()))
    assert target == (62 if b == 2 else 540)

    # Each possible six-letter string seeds 140 copies. This clears
    # denominators of the deletion probabilities all the way to three.
    mass = {c: len(words)*140 for c, words in layer[6].items()}
    for r in (6, 5, 4, 3):
        nxt = Counter()
        assert sum(mass.values()) == 140 * target
        for c, words in layer[r].items():
            assert len(words)*90*140 >= mass[c]*(1, 6, 25, 90)[r-3]
            if r == 3:
                continue
            pairs = [x*(x-1) for x in c]
            if b == 3 and set(c) == {1, 2, 3}:
                pairs = [(0, 7, 13)[v-1] for v in c]
            flow = {}
            for j, weight in enumerate(pairs):
                if weight == 0:
                    continue
                v, rem = divmod(weight * mass[c], sum(pairs))
                assert rem == 0
                flow[j] = v
                nxt[tuple(u-(i==j) for i, u in enumerate(c))] += v
                for a, d in combinations(range(r), 2):
                    paid = sum(x[a] == j == x[d] for x in words)
                    assert 90*140*paid >= v*(1, 4, 16)[r-4]
            for n in range(1, len(flow)+1):
                for js in combinations(flow, n):
                    for holes in product(range(r), repeat=n):
                        paid = sum(any(x[h] == j for h, j in zip(holes, js)) for x in words)
                        assert 90*140*paid >= sum(flow[j] for j in js)*(1, 9, 55)[r-4]
        mass = nxt
    print(b, "labels pass the explicit assignment test")


def construction():
    file = Path(__file__).resolve().parents[1] / "binary-optimum" / "offsets.bin"
    table = file.read_bytes()
    assert len(table) == 65536 and max(table) <= 15
    assert table[32767] == 0 and table[65534] == 15
    penalty = Counter()
    seen = set()
    for k in range(1, 2**17-1):
        if k in seen:
            continue
        s = f"{k:017b}"
        jumps = []
        for i in range(17):
            t = s[i:] + s[:i]
            seen.add(int(t, 2))
            jumps.append(1 + table[int(t[1:], 2)] - table[int(t[:-1], 2)])
        assert min(jumps) >= 0 and sum(jumps) == 17
        extras = sum(v > 0 for v in jumps) - 2
        assert extras >= 0
        if extras:
            penalty[s] = extras
    assert len(seen) == 2**17 - 2 and penalty == {"00100100100100101": 1}
    for q in (2, 3, 4):
        base = q + 2*((q**17 - q)//17)
        extra = sum(comb(q, b+1)*sum(len(set(t)) == b for t in product(range(b), repeat=6))
                    for b in range(1, q))
        print(q, "letters", base, "+", extra, "=", base + extra)
        assert base+extra == (15423, 15193028, 2021161878)[q-2]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    audit(2)
    audit(3)
    construction()

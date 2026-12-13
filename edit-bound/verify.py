"""Check the edit-distance lower bounds. Python 3.10+, standard library only."""
import json
import lzma
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 1 << 16
ROOT = 18725
SCALE = 1000000
UNIT = SCALE + 4
SEED = (HERE.parent / "binary-optimum" / "offsets.bin").read_bytes()


def rotations(x):
    for _ in range(17):
        yield x
        x = 2*(x % N) + x//N


def circles():
    seen = bytearray(2*N)
    for x in range(1, 2*N-1):
        if seen[x]:
            continue
        ring = list(rotations(x))
        assert len(set(ring)) == 17 and min(ring) == x
        for y in ring:
            seen[y] = 1
        yield x, ring


def seed_check():
    assert len(SEED) == N and max(SEED) < 16
    assert SEED[32767] == 0 and SEED[65534] == 15
    counts = []
    for x, ring in circles():
        p = [SEED[y % N] for y in ring]
        steps = [1 + b - a for a, b in zip(p, p[1:] + p[:1])]
        assert min(steps) >= 0 and sum(steps) == 17
        c = sum(t > 0 for t in steps)
        assert c == 2 + (x == ROOT)
        counts.append((x.bit_count(), c))
    assert ROOT.bit_count() == 6 and len(counts) == 7710
    total = 4 + sum(c * sum(b**r for b in (1, 2, 3)) for r, c in counts)
    assert total == 2021161878
    print("Seed", total, "charges. Only exceptional binary mask", ROOT)


def read(b):
    # Each stored row assigns the zero-hole endpoint its signed amounts.
    # The one-hole endpoint receives the remainder by construction.
    raw = lzma.decompress((HERE / f"layer-{b}.xz").read_bytes())
    rate, rows = json.loads(raw)
    assert type(rate) is int and rate > 0 and type(rows) is list
    table = {}
    for u, row in rows:
        assert type(u) is int and 0 < u < N-1 and u not in table
        assert len(row) == 15 and all(type(t) is int for t in row)
        row.insert(SEED[u], 0)
        table[u] = row
    return rate, table


def values(y, table, b):
    u = y % N
    if u == 0 or u not in table:
        return [0]*16
    assert u < N-1
    left = table[u]
    if y < N:
        return left
    cap = UNIT * b**u.bit_count()
    return [0 if j == SEED[u] else cap - t for j, t in enumerate(left)]


def arc(cost, a, b):
    # Holes in [a,b), cyclically. The first selects b. Subsequent
    # holes may switch to a at most once. Keep a cost for each state.
    first = cost[a][b]
    other = None
    h = (a + 1) % 17
    while h != b:
        other = (first if other is None else min(first, other)) + cost[h][a]
        first += cost[h][b]
        h = (h + 1) % 17
    return first if other is None else min(first, other)


def best_two(v):
    # Convert relative offsets to absolute positions, excluding the hole.
    c = [[None if h == p else v[h][(p-h-1) % 17] for p in range(17)]
         for h in range(17)]
    return min(arc(c, i, j) + arc(c, j, i)
               for i in range(17) for j in range(i+1, 17))


def check(b):
    rate, table = read(b)
    active = 0
    for x, ring in circles():
        r = x.bit_count()
        if r == 16:
            # The hidden minimum need not be the visible minimum. This
            # circle receives no negative amounts and needs only cost >= 2.
            for y in ring:
                if y % N != N-1:
                    assert min(values(y, table, b)) >= 0
            continue
        v = [values(y, table, b) for y in ring]
        loose = sum(min(row) for row in v)
        weight = b**r
        if x == ROOT:
            assert loose >= 0
            assert best_two(v) >= rate * weight
        elif loose < 0:
            assert loose >= -rate * weight, (b, x, loose, rate * weight)
            m = best_two(v)
            assert m >= 0, (b, x, m)
            active += 1
    ratio = Fraction(rate, UNIT)
    print("Layer", b, "rows", len(table), "other masks requiring two-charge check", active)
    print("Concrete windows tested", sum(b**u.bit_count() for u in table))
    print("Certified changes per saved charge", ratio)
    return ratio


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("run with assertions enabled")
    seed_check()
    low = min(check(2), check(3))
    print("Minimum number of changed windows for a strict improvement",
          -(-low.numerator // low.denominator))

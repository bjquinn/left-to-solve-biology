"""Independent, score-preserving changes to the reference width-16 table."""
from collections import Counter
from math import comb
from pathlib import Path


T = (Path(__file__).resolve().parents[1] / "binary-optimum" / "offsets.bin").read_bytes()
N = 1 << 16


def options(b):
    # b letters exceed the minimum. A smaller new letter forces a move.
    assert b > 0
    assert (T[32767], T[65534]) == (0, 15)
    assert (T[0], T[32768], T[1]) == (4, 1, 3)
    assert (T[16383], T[49151], T[65532], T[65533]) == (1, 1, 14, 14)
    flips = {}
    for u in range(N-1):
        if u in (32767, 65534):
            # The two boundary cases with a unique minimum are proved in the note.
            continue
        left0, left1 = T[u//2], T[u//2 + N//2]
        right0, right1 = T[2*u % N], T[2*u % N + 1]
        if u == 0:
            # Count the constant loop once. It stays charged at every offset.
            valid = [a for a in range(16) if left1 <= a+1 and a <= right1+1]
            cost = {a: 1+b*((a >= left1)+(right1 >= a)) for a in valid}
        else:
            lo, hi = max(0, max(left0, left1)-1), min(15, min(right0, right1)+1)
            cost = {a: (a >= left0)+(right0 >= a)+b*((a >= left1)+(right1 >= a))
                    for a in range(lo, hi+1)}
        assert cost[T[u]] == min(cost.values())
        other = [a for a in cost if a != T[u] and cost[a] == cost[T[u]]]
        assert len(other) <= 1
        if other:
            flips[u] = other[0]
    return flips


def interactions(f):
    edges = [(u, v) for u in f if u for v in (2*u % N, 2*u % N + 1) if v in f]
    incoming = {v for u, v in edges}
    outgoing = {u for u, v in edges}
    assert not incoming & outgoing
    assert {(2*u % N) + (u >> 15) for u in outgoing} == incoming
    assert all((u, (2*u % N)+(u >> 15)) in edges for u in outgoing)
    assert (len(edges), len(incoming), len(outgoing)) == (193, 97, 97)
    assert 1 not in f and N//2 not in f and f[0] == 0
    legal = []
    for u, v in edges:
        a, x, d, y = T[u], f[u], T[v], f[v]
        assert a <= 1+d and x <= 1+d and a <= 1+y
        if x <= 1+y:
            assert (x <= y) + (a <= d) - (a <= y) - (x <= d) == 1
            legal.append((u, v))
    assert legal == [(5461, 10922)]
    middle = Counter(u % (N//2) for u, v in edges)
    assert middle[5461] == 1 and (5461, 10922) in edges
    assert (5461).bit_count() == 7
    assert Counter(middle.values()) == {4: 48, 1: 1}
    isolated = set(f) - incoming - outgoing
    for b in range(1, 4):
        big = sum(b**u.bit_count() for u, size in middle.items() if size == 4)
        small = b**7
        single = sum(b**u.bit_count() for u in isolated)
        print("Larger letters", b, "isolated", single, "large blocks", big, "single pairs", small)
        assert sum(b**u.bit_count() for u in outgoing) == big*(b+1) + small
    return set(f) - outgoing


def example(free, flips):
    assert 14 in free and T[14] == 0 and flips[14] == 15
    assert (T[7], T[32775], T[28], T[29]) == (1, 1, 14, 14)

    def pick(s):
        m = min(s)
        u = int("".join("0" if x == m else "1" for x in s), 2)
        return 15 if u == 14 and Counter(s) == {"A": 13, "C": 2, "G": 1} else T[u]

    for anchor, a, d in [("A", "CCG", "CGG"), ("C", "AGG", "GAG"), ("G", "ACC", "CAC")]:
        u = anchor*12 + a + anchor
        v = anchor*12 + d + anchor
        assert set(u) == set(v) == set("ACG")
        assert pick(u) != pick(v)
        print(anchor, u, pick(u), v, pick(v))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert len(T) == N and max(T) <= 15
    f = options(1)
    assert f == options(2) == options(3)
    assert len(f) == 6227 and all(u == 0 or 2 <= u.bit_count() <= 14 for u in f)
    free = interactions(f)
    print(len(f), "masks including the constant, 193 edges, 97 left endpoints")
    hist = Counter(x.bit_count() for x in free)
    print("Free mask counts by number of ones", [hist[i] for i in range(17)])
    words, counts = 1, 1  # all copies of the greatest letter
    for b in (1, 2, 3):
        w = sum(b**u.bit_count() for u in free)
        c = sum(comb(u.bit_count()+b-1, b-1) for u in free)
        words += w
        counts += c
        print("Larger letters", b, "free words", w, "free count classes", c)
    print("DNA totals", words, counts)
    assert (words, counts) == (356136556, 348695)
    example(free, f)

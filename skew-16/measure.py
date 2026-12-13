"""Verify both tables, count by weight, and evaluate exact model examples."""
from fractions import Fraction
from pathlib import Path
from itertools import combinations

HERE = Path(__file__).resolve().parent
OLD = (HERE.parent / "binary-optimum" / "offsets.bin").read_bytes()
NEW = (HERE / "offsets.bin").read_bytes()
COEFF = (0, 1, 3, 12, 7, 4)


def census(table):
    """Use the least cyclic rotation of each nonconstant word, once."""
    assert len(table) == 65536 and max(table) < 16
    assert table[32767] == 0 and table[65534] == 15
    visited = bytearray(1 << 17)
    classes = [0] * 18
    extra = [0] * 18
    high = {}
    for least in range(1, 131071):
        if visited[least]:
            continue
        x = least
        picks = []
        for hole in range(17):
            assert x >= least and not visited[x]
            visited[x] = 1
            picks.append(table[x & 65535])
            x = 2 * (x & 65535) + (x >> 16)
        assert x == least
        moves = [1+b-a for a, b in zip(picks, picks[1:]+picks[:1])]
        assert min(moves) >= 0 and sum(moves) == 17
        count = sum(bool(v) for v in moves)
        selected = {(j+1+p) % 17 for j, p in enumerate(picks)}
        assert count == len(selected) >= 2
        r = least.bit_count()
        classes[r] += 1
        extra[r] += count - 2
        if count > 2 and r >= 5:
            high[least] = count
    assert sum(visited) == 131070 and sum(classes) == 7710
    assert classes[5] == 364
    print("excess by weight 1 to 6", extra[1:7], "high classes", high)
    return tuple(extra)


def costs(a, b):
    """Masses for the least letter and the combined later letters."""
    return a**11 * b**6, sum(h * a**(17-r) * b**r for r, h in enumerate(COEFF))


def choose(word, masses):
    """Pick a zero-based offset on a 16-symbol tuple of integer labels.
    Pass fixed positive integer masses sorted in increasing order. Label 0
    has the smallest mass. The sorted order may break ties arbitrarily.
    """
    assert len(word) == 16 and len(masses) >= 2
    assert all(isinstance(v, int) and v > 0 for v in masses)
    assert list(masses) == sorted(masses)
    assert all(0 <= v < len(masses) for v in word)
    j = min(word)
    old, new = costs(masses[j], sum(masses[j+1:]))
    table = NEW if new < old else OLD
    u = 0
    for x in word:
        u = 2*u + int(x != j)
    return table[u]


def pair(a, b):
    return min(a**11 * b**6, 4 * a**12 * b**5)


def measure(masses):
    assert list(masses) == sorted(masses) and min(masses) > 0
    total = sum(masses)**17
    pure = sum(a**17 for a in masses)
    assert (total - pure) % 17 == 0
    base = pure + 2 * ((total - pure) // 17)
    lower = sum(pair(a, b) for a, b in combinations(masses, 2))
    old = new = 0
    for i, a in enumerate(masses[:-1]):
        b = sum(masses[i+1:])
        x, y = costs(a, b)
        old += x
        new += min(x, y)
    assert lower <= new <= old
    print(masses, "pair floor", lower, "old", old, "hybrid", new,
          "base", base, "denominator", total)
    print("drop in density", float(Fraction(old-new, total)))
    return base, lower, old, new


if __name__ == "__main__":
    assert census(OLD) == (0,)*6 + (1,) + (0,)*11
    assert census(NEW) == COEFF + (0,)*12
    assert measure([1]*4) == (2021161084, 6, 794, 794)
    for w in ([1, 5], [1, 6], [1, 7], [1, 9], [1, 99],
              [1, 1, 1, 7], [1, 1, 1, 97], [1] * 7, [1] * 8):
        measure(w)
    for size in (4, 5, 6, 7, 8, 16, 20, 256):
        floor = sum(pair(1, b) for b in range(1, size))
        old = sum(b**6 for b in range(1, size))
        hybrid = sum(min(costs(1, b)) for b in range(1, size))
        assert floor <= hybrid <= old
        assert (hybrid < old) == (size >= 7)
        print("uniform alphabet", size, "priority floor", floor,
              "hybrid", hybrid, "old", old)
    for w in ([1, 1, 1, 97], [1]*4, [1, 1, 7, 7]):
        for j in range(len(w)):
            for x in (0, 1, 7, 15):
                word = [len(w)-1] * 16
                word[x] = j
                assert 0 <= choose(word, w) < 16

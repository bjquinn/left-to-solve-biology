"""Distance from a fixed binary forward sampler's flags to any optimum UHS."""
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = 1 << 16
F = (HERE.parent / "binary-optimum" / "offsets.bin").read_bytes()
ORIGINAL = frozenset(x for x in range(2*M) if F[x//2] <= F[x % M])


def rotations(x):
    words = []
    for _ in range(17):
        words.append(x)
        x = (x >> 1) + (x % 2)*M
    return words


def witness(deleted, added):
    """Find a 16-step uncovered walk. A new miss must traverse a removed flag."""
    @lru_cache(None)
    def extend(vertex, left, cap):
        if not cap:
            return ()
        best = ()
        for x in ((vertex, vertex+M) if left else (2*vertex, 2*vertex+1)):
            if x in added or (x in ORIGINAL and x not in deleted):
                continue
            v = x//2 if left else x % M
            walk = (x,) + extend(v, left, cap-1)
            if len(walk) > len(best):
                best = walk
                if len(walk) == cap:
                    break
        return best

    for x in deleted:
        a = extend(x//2, True, 15)
        b = extend(x % M, False, 15-len(a))
        if len(a)+len(b) == 15:
            path = a[::-1] + (x,) + b
            assert all(u % M == v//2 for u, v in zip(path, path[1:]))
            assert all(z not in added and (z not in ORIGINAL or z in deleted) for z in path)
            extend.cache_clear()
            return path
    extend.cache_clear()
    return None


def exclude(deleted, added, remaining, nodes):
    # The trail records final changes. No later choice can undo one.
    nodes[len(added)] += 1
    path = witness(deleted, added)
    if path is None:
        raise AssertionError(("a smaller repair exists", deleted, added))
    if not remaining:
        return
    for x in sorted(set(path) - ORIGINAL):
        for y in sorted((set(rotations(x)) & ORIGINAL) - set(deleted)):
            exclude(deleted+(y,), added+(x,), remaining-1, nodes)


def check():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    assert len(F) == M and max(F) == 15
    assert all(F[x//2] <= 1+F[x % M] for x in range(2*M))
    assert len(ORIGINAL) == 15423
    exceptional = []
    for i in range(1, 2*M-1):
        orbit = rotations(i)
        if i != min(orbit):
            continue
        old = sorted(ORIGINAL.intersection(orbit))
        if len(old) != 2:
            exceptional.append((i, old))
    assert exceptional == [(18725, [37449, 37522, 74900])]
    print("exceptional class and flags", exceptional[0])
    # Every solution deletes one or more original flags from this class.
    nodes = Counter()
    for y in exceptional[0][1]:
        exclude((y,), (), 2, nodes)
    print("excluded search nodes by additions", *(nodes[i] for i in range(3)))
    data = (HERE / "flags.bin").read_bytes()
    assert len(data) == M//4
    chosen = {x for x in range(2*M) if data[x//8] & (1 << (x % 8))}
    deleted = tuple(sorted(ORIGINAL - chosen))
    added = tuple(sorted(chosen - ORIGINAL))
    assert (len(deleted), len(added)) == (4, 3)
    assert witness(deleted, added) is None
    print("deleted", *deleted, "added", *added)
    print("minimum binary symmetric difference", len(deleted) + len(added))


if __name__ == "__main__":
    check()

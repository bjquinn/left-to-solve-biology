"""Generate the window comparisons from the support obstruction.

Call screen(rule, symbols, anchor) with a forward sampler returning 0..15.
Windows are strings. The first disagreement is returned as a dictionary.
"""
from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
import runpy

M = runpy.run_path(str(Path(__file__).with_name("masks.py")))["comparison_set"]()
FULL = (1 << 16) - 2


@lru_cache(None)
def assigned(b, r):
    """The test uses 62 or 540 oriented fillings for each large circle."""
    first = (z for z in product(range(b), repeat=7) if all(z.count(j) >= 2 for j in range(b)))
    return tuple(next(first) + (0,)*(r-7) for _ in range({2:62, 3:540}[b]))


def slots(s, hidden):
    """Indices of visible ones in a filling of the least rotation."""
    circle = hidden + s
    h = min(range(17), key=lambda j: circle[j:] + circle[:j])
    order = [(h+j) % 17 for j in range(17) if circle[(h+j) % 17] == "1"]
    which = {p: j for j, p in enumerate(order)}
    return tuple(which[i+1] for i, c in enumerate(s) if c == "1")


@lru_cache(None)
def short(b, k):
    return tuple(row for row in product(range(b), repeat=k) if len(set(row)) == b)


@lru_cache(None)
def choices(b, p, q):
    # Each filling of the lower circle omits an anchor. Each filling
    # of the upper one omits a non-anchor. Deduplicate after projection.
    k = len(p)
    a = {tuple(row[j] for j in p) for row in assigned(b, k)}
    a.update(tuple(row[j] for j in q) for row in assigned(b, k+1))
    return tuple(sorted(a))


def groups(b):
    """Yield mask, relevant offset thresholds and labelings of its ones."""
    for u in range(1, 65535):
        k = u.bit_count()
        if 3 <= k <= 6:
            yield format(u, '016b'), FULL, short(b, k)
        if u in M:
            s = format(u, '016b')
            yield s, M[u], choices(b, slots(s, '0'), slots(s, '1'))


def screen(rule, symbols, anchor):
    if len(set(symbols)) != len(symbols) or len(symbols) not in (3, 4) or anchor not in symbols:
        raise ValueError("expected three or four different letters and an anchor among them")
    others = [s for s in symbols if s != anchor]
    for s, relevant, rows in groups(len(others)):
        one = [j for j, c in enumerate(s) if c == '1']
        data = [anchor]*16
        previous = None
        for row in rows:
            for j, v in zip(one, row):
                data[j] = others[v]
            word = ''.join(data)
            pos = rule(word)
            if not 0 <= pos < 16:
                raise ValueError("bad offset")
            signature = ((1 << (pos+1))-1) & relevant
            if previous is None:
                previous = (word, pos, signature)
            elif previous[2] != signature:
                return dict(mask=s, first=previous[:2], second=(word, pos),
                            thresholds=[i for i in range(1, 16) if (signature ^ previous[2]) & (1 << i)])
    return None


def counts():
    total = 0
    for b, copies in ((2, 4), (3, 1)):
        amount = 0
        for s, thresholds, rows in groups(b):
            assert thresholds and len(s) == 16
            amount += len(rows)
        total += copies * amount
        print("symbols", b+1, "number of supports", copies, "windows per support", amount)
    print("windows tested", total, "unrestricted", 4**16-total, "out of", 4**16)
    print("fraction tested", total/4**16)


if __name__ == "__main__":
    counts()

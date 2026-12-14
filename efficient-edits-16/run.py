"""List all candidates for equality in one layer. Python 3.10+, standard library."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import json
import runpy

BASE = Path(__file__).resolve().parent.parent
PROOF = runpy.run_path(str(BASE / "connected-edits-16" / "verify.py"))
T = PROOF["TABLE"]
S = 18725
N = 65536


def rotations(x):
    for _ in range(17):
        yield x
        x = (x % N) * 2 + x // N


def tight(rows, domains, target, rate):
    """Return every minimum walk of cost target. Assert there is no cheaper one."""
    # Begin at the smallest domain. Fix one starting offset at a time.
    cut = min(range(17), key=lambda i: len(domains[i]))
    v = rows[cut:] + rows[:cut]
    allowed = domains[cut:] + domains[:cut]
    inf = 1 + 40 * rate + 2 * sum(max(map(abs, r)) for r in rows)
    best = inf
    for start in allowed[0]:
        costs = [inf] * 16
        costs[start] = v[0][start]
        path = [costs]
        for h in range(1, 17):
            prefix = inf
            tmp = [inf] * 16
            for j in range(16):
                prefix = min(prefix, costs[j])
                if j in allowed[h]:
                    z = costs[j+1] if j < 15 else inf
                    tmp[j] = v[h][j] + min(prefix + rate, z)
            costs = tmp
            path.append(costs)
        closing = min(costs[:start+1]) + rate
        if start < 15:
            closing = min(closing, costs[start+1])
        best = min(best, closing)
        if closing != target:
            continue

        def trace(h, successor, remaining, suffix):
            if h == 0:
                assert start <= successor + 1
                assert v[0][start] + rate * (start <= successor) == remaining
                walk = (start,) + suffix
                yield walk[-cut:] + walk[:-cut] if cut else walk
                return
            for j in allowed[h]:
                if j > successor + 1:
                    continue
                charge = rate * (j <= successor)
                if path[h][j] + charge == remaining:
                    yield from trace(h-1, j, remaining-v[h][j]-charge, (j,) + suffix)

        yield from trace(16, start, target, ())
    assert best == target


def enumerate_walks(b):
    unit, R, table = PROOF["load"](b)
    rate = b * R
    assert all(2 <= u.bit_count() <= 13 for u in table)
    assert T[32767] == 0 and T[65534] == 15
    nodes = []
    visited = set()
    for x in range(1, 2*N-1):
        if x in visited:
            continue
        ring = tuple(rotations(x))
        visited.update(ring)
        base = tuple(T[y % N] for y in ring)
        assert all(i <= j+1 for i, j in zip(base, base[1:]+base[:1]))
        c0 = 2 + int(x == S)
        assert sum(i <= j for i, j in zip(base, base[1:]+base[:1])) == c0
        rows = [PROOF["values"](y % N, y // N, b, unit, table) for y in ring]
        domains = [range(16) if y % N in table else (T[y % N],) for y in ring]
        if x != S and all(v[p] > 0 for v, ps, old in zip(rows, domains, base)
                          for p in ps if p != old):
            continue
        for walk in tight(rows, domains, rate*c0, rate):
            if walk == base:
                continue
            # A signed label records the mask and proposed value. A plus
            # indicates a hidden minimum. A minus indicates a larger letter.
            labels = tuple((16*(y % N)+p) * (1 if y < N else -1)
                           for y, p, r in zip(ring, walk, base) if p != r)
            assert len({abs(a) for a in labels}) == len(labels)
            nodes.append((x, walk, labels))
    assert len(visited) == 131070
    return nodes


def prune(nodes):
    # Any changed answer must appear under both types of hidden letter.
    while True:
        present = {t for _, _, row in nodes for t in row}
        keep = [n for n in nodes if all(-t in present for t in n[2])]
        if len(keep) == len(nodes):
            return sorted(keep)
        nodes = keep


def reduce_balance(nodes):
    # Frequencies are divided by b**(number of ones on the circle).
    # For each changed answer, the two normalized frequencies must agree.
    labels = sorted({abs(l) for _, _, L in nodes for l in L})
    rows = [[int(k in L)-int(-k in L) for _, _, L in nodes] for k in labels]
    pivots = []
    for j in range(len(nodes)):
        q = len(pivots)
        k = next((i for i in range(q, len(rows)) if rows[i][j]), None)
        if k is None:
            continue
        base = [Fraction(t, rows[k][j]) for t in rows[k]]
        rows[k], rows[q] = rows[q], base
        for i, row in enumerate(rows):
            if i != q and row[j]:
                rows[i] = [x-row[j]*y for x, y in zip(row, base)]
        pivots.append(j)
    zeros = {j for j,row in zip(pivots,rows) if sum(bool(t) for t in row) == 1}
    return [r for i,r in enumerate(nodes) if i not in zeros], len(pivots), len(labels)


def surviving(b):
    walks = enumerate_walks(b)
    reduced = prune(walks)
    live, rank, nrows = reduce_balance(reduced)
    print("Layer", b, "tight nonreference walks", len(walks),
          "matched", len(reduced), "equations", nrows, "rank", rank,
          "survive", len(live))
    return live

OPTIONS = {38052: 1, 38054: 15, 50340: 2, 54436: 11}


def structure(live):
    """Check the complete list as 84 events with 8 single-slot alternatives."""
    rules = json.loads((BASE / "pair-rule-16" / "rules.json").read_bytes())
    info = {u: (p, i, j) for u, p, i, j in rules}
    assert len(rules) == len(info) == 103 and set(OPTIONS) <= info.keys()
    assert Counter(u.bit_count() for u in OPTIONS) == {6: 2, 7: 2}
    for u, (p, i, j) in info.items():
        assert 0 <= p < 16 and p != T[u] and i != j
        assert all(0 <= z < 16 and (u >> (15-z)) & 1 for z in (i, j))
        if u in OPTIONS:
            assert OPTIONS[u] not in (p, T[u]) and 0 <= OPTIONS[u] < 16
    expected = set()
    ports = defaultdict(dict)
    events = []
    root = None
    for x in sorted(set(x for x, _, _ in live)):
        ring = tuple(rotations(x))
        baseline = [T[y % N] for y in ring]
        groups = defaultdict(list)
        for h, y in enumerate(ring):
            u = y % N
            if u in info:
                p, i, j = info[u]
                groups[(h+1+i) % 17, (h+1+j) % 17].append(h)
        if x == S:
            assert set(groups) == {(8, 11), (11, 14)}
            both = baseline.copy()
        else:
            assert len(groups) == 1
        for pair, holes in groups.items():
            num = len(events)
            events.append((x, pair))
            if x == S and pair == (11, 14):
                root = num
            row = baseline.copy()
            optional = []
            for h in holes:
                side, u = divmod(ring[h], N)
                assert side not in ports[u]
                ports[u][side] = num, h
                row[h] = info[u][0]
                if u in OPTIONS:
                    optional.append((h, OPTIONS[u]))
                if x == S:
                    both[h] = row[h]
            assert len(optional) <= 1
            gain = 2 + int(x == S) - sum(i <= j for i,j in zip(row, row[1:]+row[:1]))
            assert gain == int(num == root) - int(x == 4681)
            expected.add((x, tuple(row)))
            for h, alt in optional:
                assert x not in (S, 4681)
                row[h] = alt
                assert sum(i <= j for i,j in zip(row, row[1:]+row[:1])) == 2
                expected.add((x, tuple(row)))
        if x == S:
            assert both[14] == 5 and both[15] == 1
    assert set(info) == set(ports)
    assert len(events) == 84 and len(expected) == 92 and root is not None
    assert len(live) == len(expected) and {(x, p) for x,p,_ in live} == expected
    # For an event to occur on one side, each shared window must trigger
    # the unique event on the opposite side for every possible completion.
    graph = [[] for _ in events]
    for u, port in ports.items():
        (a, i), (c, j) = port[0], port[1]
        graph[a].append((c, i, j))
        graph[c].append((a, j, i))
        assert i not in events[a][1] and j not in events[c][1]
        assert tuple((z-i+j) % 17 for z in events[a][1]) == events[c][1]
    found = {root}
    todo = [root]
    for a in todo:
        for c, _, _ in graph[a]:
            if c not in found:
                todo.append(c)
                found.add(c)
    assert len(found) == 84

    def drop(start):
        # A path ending by hiding the tracked letter proves independence
        # of that coordinate, even if it could change places around a cycle.
        seen = {(root, start)}
        queue = [(root, start, 0)]
        for n, z, distance in queue:
            for m, h, k in graph[n]:
                if z == h:
                    return distance+1
                new = (z - h + k) % 17
                if (m, new) not in seen:
                    seen.add((m, new))
                    queue.append((m, new, distance+1))
        return None

    result = {i: drop(i) for i, v in enumerate(format(S, "017b")) if v == "1"}
    assert {i for i,k in result.items() if k is None} == {11, 14}
    print("Events", len(events), "shared masks", len(ports), "first hiding distances", result)
    return info


def count(b, info):
    unit, R, table = PROOF["load"](b)
    assert set(info) <= set(table)
    edits = sum(b**(u.bit_count()-2) for u in info)
    free = sum(b**(u.bit_count()-2) for u in OPTIONS)
    saved = b**4 - b**3
    assert edits * unit == saved * R
    rel = Counter()
    for mask in range(1 << (b*b)):
        pairs = [divmod(i, b) for i in range(b*b) if mask & (1 << i)]
        if {i for i,j in pairs}.isdisjoint({j for i,j in pairs}):
            rel[len(pairs)] += 1
    assert rel == {2: {0: 1, 1: 2}, 3: {0: 1, 1: 6, 2: 6}}[b]
    for e in sorted(rel):
        print("Layer", b, "pairs", e, "relations", rel[e], "gain", saved*e,
              "edits", edits*e, "free choices", free*e)
    return max(rel)*free, rel[max(rel)]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    total = 0
    factor = 1
    for b in (2, 3):
        live = surviving(b)
        answers = structure(live)
        k, n = count(b, answers)
        total += k
        factor *= n
    assert (factor, total) == (12, 1392)
    print("With other layers fixed, maximum-saving equality rules: 12 * 2^1392")

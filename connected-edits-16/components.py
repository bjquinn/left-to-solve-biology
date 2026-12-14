"""Audit a finite list of edits. Every unlisted answer stays at the reference."""
from collections import Counter, deque
from functools import cache
from pathlib import Path
import json
import runpy
import sys

mod = runpy.run_path(str(Path(__file__).with_name("verify.py")))
T, load, values = mod["TABLE"], mod["load"], mod["values"]
alphabet = "ACGT"


def mask(w):
    m = min(w)
    return int("".join("1" if a != m else "0" for a in w), 2)


def ref(w):
    return T[mask(w)]


def rotations(s):
    return [s[i:] + s[:i] for i in range(len(s))]


@cache
def layer(b):
    U, R, table = load(b)
    active = set(rotations("00100100100100101"))
    for u in table:
        for h in (0, 1):
            if min(values(u, h, b, U, table)) < 0:
                active.update(rotations(str(h) + format(u, "016b")))
    return U, R, table, {int(w, 2) for w in active}


def verify_edits(proposal):
    """Return actual saving, plus (vertices, priced, saving, ceiling) per component."""
    if not __debug__:
        raise SystemExit("Enable assertions")
    edits = {}
    for w, p in proposal.items():
        if len(w) != 16 or set(w) - set(alphabet) or type(p) != int or not 0 <= p < 16:
            raise ValueError((w, p))
        if p != ref(w):
            edits[w] = p
    # Include each directed transition with at least one edited endpoint once.
    incident = {v for w in edits for a in alphabet for v in (a + w, w + a)}
    links = {2: {}, 3: {}}
    shifts = {2: [], 3: []}
    savings = Counter()
    for word in sorted(incident):
        u, v = word[:16], word[1:]
        r, s = ref(u), ref(v)
        i, j = edits.get(u, r), edits.get(v, s)
        old, new = 1 + s - r, 1 + j - i
        if new < 0:
            raise ValueError(f"Moves backward on {word}")
        b = 3 - alphabet.index(min(word))
        savings[b] += int(old > 0) - int(new > 0)
        if b < 2 or mask(word) not in layer(b)[3]:
            continue
        shifts[b].append((u, v, r, s))
        graph = links[b]
        for w in (u, v):
            if w in edits:
                graph.setdefault(w, set())
        if u in edits and v in edits and (not old or not new or i > s+1 or r > j+1):
            graph[u].add(v)
            graph[v].add(u)
    assert savings[0] == 0 and savings[1] <= 0
    summary = {}
    for b in (2, 3):
        U, R, table, _ = layer(b)
        graph = links[b]
        color = {}
        counts, priced, gains = Counter(), Counter(), Counter()
        for seed in graph:
            if seed in color:
                continue
            queue = [seed]
            while queue:
                w = queue.pop()
                if w in color:
                    continue
                color[w] = seed
                counts[seed] += 1
                priced[seed] += int(mask(w) in table)
                queue.extend(graph[w])
        for u, v, r, s in shifts[b]:
            for key in {color.get(u), color.get(v)} - {None}:
                i = edits[u] if color.get(u) == key else r
                j = edits[v] if color.get(v) == key else s
                assert i <= j + 1
                gains[key] += int(r <= s) - int(i <= j)
        assert savings[b] <= min(b**6 - b, sum(gains.values()))
        summary[b] = []
        for key in counts:
            limit = priced[key] * U // R
            assert gains[key] <= limit
            summary[b].append((counts[key], priced[key], gains[key], limit))
        summary[b].sort(reverse=True)
    return sum(savings.values()), summary


def repair(word):
    """Try the same two-charge walk on either example. Propagate forced offsets."""
    target = [5, 4, 3, 2, 1, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 6]
    windows = [s[1:] for s in rotations(word)]
    edits = {w: p for w, p in zip(windows, target) if p != ref(w)}
    assert len(edits) == 9
    queue = deque(edits)
    while queue:
        w = queue.popleft()
        p = edits[w]
        for a in alphabet:
            v, u = w[1:] + a, a + w[:-1]
            if edits.get(v, ref(v)) < p - 1:
                assert ref(v) < p - 1
                edits[v] = p - 1
                queue.append(v)
            if edits.get(u, ref(u)) > p + 1:
                assert ref(u) > p + 1
                edits[u] = p + 1
                queue.append(u)
    assert [edits.get(w, ref(w)) for w in windows] == target
    for offsets, expected in ((list(map(ref, windows)), 3), (target, 2)):
        assert sum(i <= j for i, j in zip(offsets, offsets[1:] + offsets[:1])) == expected
    return edits


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    if len(sys.argv) == 2:
        print(verify_edits(json.loads(Path(sys.argv[1]).read_text())))
    else:
        for word, n, loss in [("CCGCCTCCGCCTCCGCT", 143, 86),
                              ("AACAAGAATAACAAGAT", 585, 427)]:
            edits = repair(word)
            delta, details = verify_edits(edits)
            assert len(edits) == n and delta == -loss
            print(word, "local 3 -> 2, edits", n, "overall extra moves", loss)
            for b, groups in details.items():
                if groups:
                    print("Layer", b, "components", len(groups), "largest", groups[0])

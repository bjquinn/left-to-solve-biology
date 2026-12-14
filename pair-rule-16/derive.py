"""Recover all 103 mask rules from the earlier 84-walk price witness."""
from pathlib import Path
from collections import defaultdict
import json

BASE = Path(__file__).resolve().parent
T = (BASE.parent / "binary-optimum" / "offsets.bin").read_bytes()
WALKS = json.loads((BASE.parent / "connected-edits-16" / "mixture-2.json").read_bytes())


def derive():
    # Index both appearances of each changed answer, one per hidden bit.
    seen = {}
    changes = defaultdict(list)
    for n, (x, p, *_) in enumerate(WALKS):
        for h, value in enumerate(p):
            a, u = divmod(x, 65536)
            if value != T[u]:
                key = (u, value, a)
                assert key not in seen
                seen[key] = n, h
                changes[n].append(key)
            x = 2*u + a
    root, = [n for n, (x, p, *_) in enumerate(WALKS)
             if x == 18725 and sum(i <= j for i, j in zip(p, p[1:] + p[:1])) == 2]
    # Propagate each possible distinguished coordinate across shared windows.
    def propagate(start):
        coords = {root: start}
        queue = [root]
        for n in queue:
            for u, v, a in changes[n]:
                h = seen[u, v, a][1]
                m, k = seen[u, v, 1-a]
                if coords[n] == h:
                    return None
                other = (coords[n] - h + k) % 17
                if m in coords and coords[m] != other:
                    return None
                if m not in coords:
                    coords[m] = other
                    queue.append(m)
        assert len(queue) == len(WALKS) == 84
        return coords

    survivors = {}
    for i, bit in enumerate(format(WALKS[root][0], "017b")):
        if bit == "1":
            vector = propagate(i)
            if vector is not None:
                survivors[i] = vector
    assert list(survivors) == [11, 14]
    rules = {}
    for (u, value, a), (n, h) in seen.items():
        pair = [(v[n] - h - 1) % 17 for v in survivors.values()]
        rule = [u, value, *pair]
        assert rules.setdefault(u, rule) == rule
    return [rules[u] for u in sorted(rules)]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    result = derive()
    assert result == json.loads((BASE / "rules.json").read_bytes())
    print("Two coordinates survive. Recovered", len(result), "rules.")

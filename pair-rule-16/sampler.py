"""A two-letter test for forward sampling with window 16 and k=1. Python 3.10+."""
from collections import Counter, defaultdict
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
T = (BASE.parent / "binary-optimum" / "offsets.bin").read_bytes()
ROWS = json.loads((BASE / "rules.json").read_text(encoding="ascii"))
RULES = {u: (p, i, j) for u, p, i, j in ROWS}


def select(window, order="ACGT"):
    """Return a zero-based index. Use the balanced split of larger letters."""
    if len(window) != 16 or len(set(order)) != len(order):
        raise ValueError("Use a 16-letter window and an order without duplicates")
    w = [order.index(letter) for letter in window]
    m = min(w)
    u = int("".join("0" if c == m else "1" for c in w), 2)
    if u in RULES:
        p, i, j = RULES[u]
        cut = m + (len(order) - 1 - m) // 2
        if w[i] <= cut < w[j]:
            return p
    return T[u]


def check_walk(row, cost):
    advances = [1 + j - i for i, j in zip(row, row[1:] + row[:1])]
    assert min(advances) >= 0 and sum(advances) == 17
    assert sum(v > 0 for v in advances) == cost


def check():
    assert len(T) == 65536 and max(T) < 16 and T[32767] == 0 and T[65534] == 15
    assert len(ROWS) == len(RULES) == 103
    for u, p, i, j in ROWS:
        assert all(type(x) == int for x in (u, p, i, j))
        assert 0 < u < 65535 and 0 <= p < 16 and p != T[u]
        assert 0 <= i < 16 and 0 <= j < 16 and i != j
        assert format(u, "016b")[i] == format(u, "016b")[j] == "1"
    histogram = Counter(u.bit_count() for u in RULES)
    assert histogram == {4: 1, 5: 15, 6: 35, 7: 34, 8: 14, 9: 3, 10: 1}
    S = "00100100100100101"
    L = "00001001001001001"
    seen = set()
    classes = special = neutral = 0
    used = Counter()
    for n in range(1, 131071):
        mask = format(n, "017b")
        if mask in seen:
            continue
        classes += 1
        baseline = []
        groups = defaultdict(dict)
        for h in range(17):
            rotation = mask[h:] + mask[:h]
            assert rotation not in seen
            seen.add(rotation)
            u = int(rotation[1:], 2)
            baseline.append(T[u])
            if u in RULES:
                p, i, j = RULES[u]
                pair = ((h + 1 + i) % 17, (h + 1 + j) % 17)
                groups[pair][h] = p
                used[u] += 1
        check_walk(baseline, 3 if mask == S else 2)
        if not groups:
            assert mask not in (S, L)
            continue
        # Every listed change is on a circle with at least two minima.
        assert mask.count("0") >= 2
        special += 1
        if mask == S:
            assert set(groups) == {(11, 14), (8, 11)}
            both = baseline.copy()
            for changes in groups.values():
                for h, p in changes.items():
                    both[h] = p
            assert 1 + both[15] - both[14] < 0
        else:
            assert len(groups) == 1
            if mask != L:
                neutral += 1
        for pair, changes in groups.items():
            row = baseline.copy()
            for h, p in changes.items():
                row[h] = p
            cost = 3 if mask == L or (mask == S and pair == (8, 11)) else 2
            check_walk(row, cost)
            if mask in (S, L):
                print(mask, "pair", pair, "edits", len(changes), "moves", cost)
    assert len(seen) == 131070 and classes == 7710
    assert special == 83 and neutral == 81
    assert used == Counter({u: 2 for u in RULES})
    print("Mask circles", classes, "affected", special, "neutral", neutral)
    for q in (2, 3, 4, 5):
        old = q + 2 * ((q**17 - q) // 17) + sum(b**6 for b in range(1, q))
        saved = edited = 0
        for b in range(1, q):
            pairs = b*b // 4
            saved += pairs * (b**4 - b**3)
            edited += pairs * sum(b**(u.bit_count()-2) for u in RULES)
        print("Alphabet", q, "moves", old-saved, "saved", saved, "edits", edited)
        if q == 4:
            assert (old-saved, saved, edited) == (2021161762, 116, 72986)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()

"""Direct audit on concrete windows. Run from any directory with assertions on."""
from collections import Counter
from itertools import product
from pathlib import Path
import runpy

if not __debug__:
    raise SystemExit("Enable assertions")
sampler = runpy.run_path(str(Path(__file__).with_name("sampler.py")))
rules, table, select = (sampler[key] for key in ("RULES", "T", "select"))


def reference(w):
    m = min(w)
    return table[sum((v != m) << (15-i) for i, v in enumerate(w))]


def verify(order):
    changed = {}
    for u, (p, i, j) in rules.items():
        for level, m in enumerate(order):
            higher = order[level+1:]
            cut = len(higher) // 2
            pools = [higher if int(c) else m for c in format(u, "016b")]
            pools[i], pools[j] = higher[:cut], higher[cut:]
            if not pools[i]:
                continue
            for symbols in product(*pools):
                w = "".join(symbols)
                old = reference(w)
                assert w not in changed and old != p and select(w, order) == p
                changed[w] = old, p
    # Visit every incident slide once, counting each concrete fill separately.
    costs = Counter()
    before = after = touched = 0
    for w in changed:
        for a in order:
            for v in (w+a, a+w):
                left, right = v[:16], v[1:]
                if right == w and left in changed:
                    # A changed window cannot be constant, so left != right.
                    assert left != right
                    continue
                rows = []
                for t in (left, right):
                    if t in changed:
                        rows.append(changed[t])
                    else:
                        base = reference(t)
                        assert select(t, order) == base
                        rows.append((base, base))
                (i, p), (j, q) = rows
                assert i <= j+1 and p <= q+1
                before += int(i <= j)
                after += int(p <= q)
                touched += 1
                costs[min(v)] += int(i <= j) - int(p <= q)
    print(order, "edits", len(changed), "slides", touched,
          "before", before, "after", after, "saved", before-after)
    return len(changed), before-after, costs


assert verify("ACG") == (3308, 8, Counter(A=8))
assert verify("ACGT") == (72986, 116, Counter(A=108, C=8))

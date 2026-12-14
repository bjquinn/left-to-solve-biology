"""Independent ternary upper bound. A search on strings with explicit colors."""
from functools import cache
from itertools import product


def words(n):
    return ["".join(w) for w in product("012", repeat=n)]


GROUP = words(3)
SLOTS = [[a+s for a in "012"] + [s+a for a in "012"] for s in GROUP]
VERTICES = words(4)
INCIDENT = {w: {int(w[:3],3), int(w[1:],3)} for w in VERTICES}
LIMIT = 43


def choices(t):
    # Distinguish an isolated loop L from an ordinary mixed vertex M.
    scope = list(dict.fromkeys(SLOTS[t]))
    colors = ["PNML" if w == w[0]*4 else "PNM" for w in scope]
    table = {}
    for labels in product(*colors):
        state = dict(zip(scope, labels))
        a, b = SLOTS[t][:3], SLOTS[t][3:]
        sources = sum(state[w]=="P" for w in a)
        sinks = sum(state[w]=="N" for w in b)
        if any(state[w]=="M" for w in a) and sinks!=1:
            continue
        if any(state[w]=="M" for w in b) and sources!=1:
            continue
        if "L" in labels and (sources or sinks):
            continue
        # Count pairs independently, comparing the two indicators directly.
        value = sum((state[u]=="P") != (state[v]=="N") for u in a for v in b)
        value += 2*labels.count("L")
        table[labels] = value
    return scope, table


SCOPES, FULL = zip(*(choices(t) for t in range(27)))
OPTIONS = [[dict(zip(SCOPES[i], k)) for k,cost in full.items() if cost==0]
           for i,full in enumerate(FULL)]
assert all(len(opts) == (0 if len(SCOPES[i])==5 else 2) for i,opts in enumerate(OPTIONS))


@cache
def lower(t, fixed, pay):
    # Precompute by forgetting one chosen color at a time.
    if "." not in fixed:
        value = FULL[t].get(fixed, 100)
        return value if value or not pay else 100
    i = fixed.index(".")
    opts = 'PNML' if len(fixed)==5 else 'PNM'
    return min(lower(t, fixed[:i]+(c,)+fixed[i+1:], pay) for c in opts)


def minimum(t, fixed, charged):
    return lower(t, tuple(fixed.get(w, ".") for w in SCOPES[t]), t in charged)


def find(fixed, charged, costs, todo):
    total = sum(costs)
    if total>LIMIT:
        return False
    if not todo:
        return True
    best = -1
    for w in todo:
        i = INCIDENT[w]
        room = LIMIT - total + sum(costs[t] for t in i)
        feasible = []
        for c in ("PNML" if w==w[0]*4 else "PNM"):
            fixed[w] = c
            price = {t: minimum(t, fixed, charged) for t in i}
            if sum(price.values())<=room:
                feasible.append((c,price))
        del fixed[w]
        if not feasible:
            return False
        rank = 10*(4-len(feasible)) + min(sum(p.values()) for _,p in feasible)
        if rank>best:
            best, pick, nexts = rank,w,feasible
            if len(nexts)==1:
                break
    tail = [w for w in todo if w!=pick]
    for c, price in nexts:
        trial = costs.copy()
        for t, v in price.items():
            trial[t] = v
        fixed[pick] = c
        ok = find(fixed, charged, trial, tail)
        del fixed[pick]
        if ok:
            return True
    return False


def visit(fixed, charged, costs):
    if sum(costs)>LIMIT:
        return False
    free = [i for i,c in enumerate(costs) if c==0 and not all(w in fixed for w in SCOPES[i])]
    if not free:
        return find(fixed, charged, costs, [w for w in VERTICES if w not in fixed])
    j = max(free, key=lambda t: sum(w in fixed for w in SCOPES[t]))
    for zero in OPTIONS[j]:
        if any(w in fixed and fixed[w]!=c for w,c in zero.items()):
            continue
        future = fixed | zero
        update = costs.copy()
        for t in set().union(*(INCIDENT[w] for w in zero if w not in fixed)):
            update[t] = minimum(t, future, charged)
        if visit(future, charged, update):
            return True
    pay = charged | {j}
    updated = costs.copy()
    updated[j] = minimum(j, fixed, pay)
    return visit(fixed, pay, updated)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert not visit({}, set(), [minimum(i, {}, set()) for i in range(27)])
    print("Four separate colors checked. Ternary saving is at most", 243-LIMIT-1)

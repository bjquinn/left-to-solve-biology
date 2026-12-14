"""A width-16 forward sampler. All positions are zero-based."""
import json
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parent
T = (BASE.parent / "binary-optimum" / "offsets.bin").read_bytes()
PAIR = json.loads((BASE.parent / "pair-rule-16" / "rules.json").read_bytes())
CHOICES = {u: p for u, p, *_ in PAIR}
SETS = {b: set(json.loads((BASE / f"words-{b}.json").read_bytes())) for b in [2, 3]}
# The first index of a length-five test. Other indices follow at stride 3.
START = {9362: 2, 18724: 1, 18725: 1, 37448: 0, 37450: 0,
         37451: 0, 42130: 2, 53833: 3}
DOUBLE = 37449
VARIABLE = set(START) | {DOUBLE}


def decision(u, letters, selected):
    """letters[i] gives the rank among the larger letters, zero-based."""
    if u not in CHOICES:
        return T[u]
    if u in START:
        i = START[u]
        change = ''.join(str(letters[k]) for k in range(i, i+13, 3)) in selected
    elif u == DOUBLE:
        word = ''.join(str(letters[k]) for k in range(0, 16, 3))
        change = word[1:] in selected and word[:-1] not in selected
    else:
        change = True
    return CHOICES[u] if change else T[u]


def select(window, order="ACGT"):
    """Select one character in a 16-letter window over two to four letters."""
    if len(window) != 16 or not 2 <= len(order) <= 4 or len(set(order)) != len(order):
        raise ValueError("Use a length-16 word and a total order of two to four letters")
    w = [order.index(a) for a in window]
    m = min(w)
    u = int(''.join("0" if a == m else "1" for a in w), 2)
    b = len(order)-1-m
    if b < 2:
        return T[u]
    return decision(u, [a-m-1 for a in w], SETS[b])


def score(b, selected):
    """Count length-six overlaps and the net saving."""
    assert all(len(x) == 5 and set(x) <= set("012"[:b]) for x in selected)
    cross = sum(w[1:] in selected and w[:5] not in selected
                for letters in product("012"[:b], repeat=6)
                for w in [''.join(letters)])
    return cross, cross - len(selected)


def test_walk(w, cost):
    adv = [1+y-x for x, y in zip(w, w[1:] + w[:1])]
    assert all(0 <= p < 16 for p in w)
    assert min(adv) >= 0 and sum(adv) == 17
    assert sum(v > 0 for v in adv) == cost


def check():
    assert len(T) == 65536 and max(T) < 16 and T[32767] == 0 and T[65534] == 15
    assert len(PAIR) == len(CHOICES) == 103
    assert VARIABLE <= set(CHOICES)
    assert all(4 <= u.bit_count() <= 10 and T[u] != p for u,p in CHOICES.items())
    seen = set()
    touched = {}
    S, L = 18725, 4681
    for x in range(1, 131071):
        if x in seen:
            continue
        s = format(x, '017b')
        flags = {}
        masks = []
        for h in range(17):
            r = s[h:] + s[:h]
            assert int(r,2) not in seen
            seen.add(int(r,2))
            u = int(r[1:], 2)
            masks.append(u)
            if u in VARIABLE:
                i = START.get(u, 0)
                positions = tuple((h+1+k) % 17 for k in range(i, i+(16 if u==DOUBLE else 13), 3))
                assert all(s[k] == '1' for k in positions)
                flags[h] = positions
        test_walk([T[u] for u in masks], 2 + int(x == S))
        if not flags:
            test_walk([CHOICES.get(u,T[u]) for u in masks], 2)
            continue
        touched[x] = len(flags)
        queries = set()
        for w in flags.values():
            queries.update([w[:5], w[-5:]])
        if x == S:
            prev, cur = (16,2,5,8,11), (2,5,8,11,14)
            assert queries == {prev,cur}
        else:
            assert len(queries) == (2 if x==18727 else 1)
        keys = sorted(queries)
        # Membership bits may be assigned arbitrarily, even when a
        # concrete word could make two queried five-letter strings equal.
        for bits in product([False,True], repeat=len(keys)):
            member = dict(zip(keys,bits))
            walk = []
            for h,u in enumerate(masks):
                y = CHOICES.get(u,T[u])
                if h in flags:
                    w = flags[h]
                    match = member[w[-5:]] and (len(w)==5 or not member[w[:5]])
                    if not match:
                        y = T[u]
                walk.append(y)
            cost = 2
            if x == S:
                cost = 3 - int(member[cur] and not member[prev])
            if x == L:
                assert set(keys) == {(4,7,10,13,16)}
                cost = 2 + int(bits[0])
            test_walk(walk, cost)
    assert len(seen) == 131070 and len(touched)==8 and sum(touched.values())==18
    print("Variable mask circles", touched)
    for b in (2,3):
        print("Layer", b, "active words", len(SETS[b]), "entries and saving", score(b, SETS[b]))
    for q in (2,3,4):
        ref = q+2*((q**17-q)//17)+sum(b**6 for b in range(q))
        saved = sum(score(b, SETS[b])[1] for b in range(2,q))
        print("Alphabet", q, "total", q**17, "moves", ref-saved, "saved", saved)
        assert ref-saved == {2:15423, 3:15193016, 4:2021161667}[q]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()

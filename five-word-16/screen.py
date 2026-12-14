"""Upper bound on savings using 1,294 windows. The tested rule must be forward."""
from itertools import product, permutations
from pathlib import Path
import runpy

MOD = runpy.run_path(str(Path(__file__).with_name("sampler.py")))
T, select, score = MOD["T"], MOD["select"], MOD["score"]
TESTS = {9364: set(range(16)) - {0, 14}, 9508: {8}, 18724: set(range(16)) - {8},
         9362: {3, 6}, 9360: {6}, 9252: {11}}


def test(rule, order="ACGT"):
    """Return the saving ceiling relative to 2,021,161,878 and the layer details."""
    if len(order) != 4 or len(set(order)) != 4:
        raise ValueError("A four-letter order is required")
    cap = 0
    details = {}
    for b in (2, 3):
        minimum, larger = order[-b-1], order[-b:]
        words = set()
        errors = 0
        queries = 0
        for u, allowed in TESTS.items():
            mask = format(u, "016b")
            for letters in product(larger, repeat=mask.count("1")):
                it = iter(letters)
                w = "".join(next(it) if bit == "1" else minimum for bit in mask)
                p = rule(w)
                if type(p) != int or not 0 <= p < 16:
                    raise ValueError((w, p))
                queries += 1
                errors += int(p not in allowed)
                if u == 9362 and p == 6:
                    words.add("".join(str(larger.index(a)) for a in letters))
        entries, net = score(b, words)
        layer = min(b**6-b, net+b*errors)
        details[b] = dict(queries=queries, failures=errors, active=len(words),
                          entries=entries, net=net, ceiling=layer)
        cap += layer
    return cap, details


def positions(s, h):
    # The hole at h is followed by the 16-letter window.
    w = s[h+1:] + s[:h]
    return int(w,2), [(h+1+j) % 17 for j,v in enumerate(w) if v=='1']


def verify():
    S, L = "00100100100100101", "00001001001001001"
    assert positions(S,16) == (9362,[2,5,8,11,14])
    assert positions(S,14) == (18724,[16,2,5,8,11])
    assert positions(L,1) == (9362,[4,7,10,13,16])
    assert positions(L,2) == (18724,[4,7,10,13,16])
    for s, holes in [(S, {2:9364, 8:9508, 14:18724, 16:9362}), (L,{4:9360,10:9252})]:
        for h,u in holes.items():
            assert s[h]=='1' and positions(s,h)[0]==u
    # Check the two-target argument without assuming the rest of the sampler.
    for p,q,r,t in product(*(TESTS[u] for u in [9364,9508,18724,9362])):
        targets = {(3+p)%17,(9+q)%17,(15+r)%17,t}
        if len(targets) <= 2:
            assert (t,r) == (6,2)
    for p,q in product(TESTS[9360],TESTS[9252]):
        assert len({(5+p)%17,(11+q)%17,8}) == 3
    cap, details = test(select)
    assert cap == 211 and all(d["failures"]==0 for d in details.values())
    assert sum(d["queries"] for d in details.values()) == 1294
    def reference(w):
        m = min(w)
        return T[int("".join("0" if a==m else "1" for a in w),2)]
    assert test(reference)[0] == 0
    for perm in permutations("ACGT"):
        order = "".join(perm)
        assert test(lambda w: select(w,order), order) == (cap,details)
        assert test(select, order)[0] >= 211
    print("Candidate", details)
    print("Checked 24 letter orders. Maximum saving under the six tests", cap)
    assert (62-12+1)//2 == 25 and (726-199+2)//3 == 176
    print("Lower endpoint requires at least 25 + 176 failed tests per order.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    verify()

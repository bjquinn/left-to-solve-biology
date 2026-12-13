"""Upper bound on how many charges a proposed forward rule could save."""
from itertools import product
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from verify import SEED, UNIT, read


def inputs(b, order="ACGT"):
    if sorted(order) != sorted("ACGT") or b not in (2, 3):
        raise ValueError("use a permutation of ACGT and layer 2 or 3")
    letters = order[3-b:]
    _, rows = read(b)
    for mask in rows:
        indices = [i for i in range(16) if mask & (32768 >> i)]
        ref = SEED[mask]
        word = [letters[0]]*16
        for label in product(letters[1:], repeat=len(indices)):
            for i, c in zip(indices, label):
                word[i] = c
            yield "".join(word), ref


def ceiling(changes):
    result = 0
    for b, cap in ((2, 62), (3, 726)):
        rate, _ = read(b)
        result += min(cap, changes[b]*UNIT//rate)
    return result


def test(rule, order="ACGT"):
    """Give the bound for a callable on 16-character strings. Assumes forwardness."""
    changed, totals = {}, {}
    for b in (2, 3):
        n = d = 0
        for word, ref in inputs(b, order):
            choice = rule(word)
            if choice not in range(16):
                raise ValueError("invalid offset")
            n += 1
            d += int(choice != ref)
        totals[b] = n
        changed[b] = d
    return {"windows": totals, "differences": changed, "max_gain": ceiling(changed)}


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("run with assertions enabled")
    cap = {2:62, 3:726}
    sizes = {}
    for b in (2, 3):
        rate, rows = read(b)
        sizes[b] = sum(b**u.bit_count() for u in rows)
        first = (rate+UNIT-1)//UNIT
        all_gains = (rate*cap[b]+UNIT-1)//UNIT
        print("Layer", b, "checked windows", sizes[b], "first possible gain needs",
              first, "full layer gain needs", all_gains)
    print("Total tested", sum(sizes.values()), "among", 4**16)
    print("Upper bound with 193 changed entries in layer 2 and 259 in layer 3",
          ceiling({2:193, 3:259}))
    assert ceiling({2:193, 3:259}) == 0
    assert ceiling({2:12005, 3:188186}) == 788
    assert ceiling({2:12004, 3:188186}) == 787
    assert ceiling({2:12005, 3:188185}) == 787
    # Check two actual forward rules.
    if "--demo" in sys.argv:
        import runpy
        select = runpy.run_path(str(here.parent/"binary-optimum"/"verify.py"))["select"]
        alternate = runpy.run_path(str(here.parent/"stability"/"picker.py"))["alternate"]
        for f in (select, alternate):
            report = test(f)
            print(f.__name__, report)
            assert report["windows"] == sizes
            if f is select:
                assert report["differences"] == {2:0, 3:0}

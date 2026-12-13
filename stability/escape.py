"""Check the exact one-window change and both screening tests."""
from pathlib import Path
import runpy
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from picker import EXCEPTION, LETTERS, alternate, choose
from model import targets


def base(x):
    return choose(x, 16, "offset")


def lost(rule, u, v):
    return int(rule(u) != rule(v))


def main():
    if not __debug__:
        raise ValueError("enable assertions")
    u = EXCEPTION
    assert min(u) == "C" and len(u) == 16 and set(u) == set("CGT")
    assert (base(u), alternate(u)) == (1, 13)
    low, high = targets(16)
    x = int("".join("0" if c == "C" else "1" for c in u), 2)
    assert x == 36872 and low[x] == 1 and high[x] == 13
    delta = 0
    for a in LETTERS:
        pred, succ = a + u[:-1], u[1:] + a
        assert pred != u != succ
        charges = []
        for f in (base, alternate):
            steps = (1 + f(u) - f(pred), 1 + f(succ) - f(u))
            assert min(steps) >= 0
            charges.append(sum(t > 0 for t in steps))
        delta += charges[1] - charges[0]
    assert delta == 0
    print("Sliding-window charges unchanged on the eight affected comparisons in total.")
    change = same_mask = 0
    for j, c in enumerate(u):
        for a in LETTERS:
            if a == c:
                continue
            v = u[:j] + a + u[j+1:]
            add = lost(alternate, u, v) - lost(base, u, v)
            change += add
            if a in "GT" and c in "GT":
                assert add == 1
                same_mask += add
    assert change == same_mask == 3
    print("Additional unordered disagreements", change, "directed", 2 * change)
    tests = root.parent / "support-16"
    for d in (tests, tests/"five-copies"):
        screen = runpy.run_path(str(d/"screen.py"))["screen"]
        for a in "CGT":
            example = screen(alternate, "CGT", a)
            assert example and example["thresholds"]
            # Each witness has at most six non-anchor positions. Both tests
            # include every filling in this range, in any letter order.
            assert 3 <= example["mask"].count("1") <= 6
            print(d.name, a, example, flush=True)


if __name__ == "__main__":
    main()

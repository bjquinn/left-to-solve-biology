"""Exact upper bounds on what a single-window price proof can certify."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import runpy

proof = runpy.run_path(str(Path(__file__).with_name("verify.py")))
TABLE = proof["TABLE"]
load = proof["load"]
values = proof["values"]


def check(b):
    U, R, table = load(b)
    path = Path(__file__).with_name(f"mixture-{b}.json")
    rows = json.loads(path.read_bytes())
    assert len(rows) == 84
    zero, one = Counter(), Counter()
    gains = Counter()
    for x, p, num, den in rows:
        assert type(x) == int and 0 < x < 131071
        assert type(num) == type(den) == int and num > 0 and den > 0
        assert len(p) == 17 and all(type(t) == int and 0 <= t < 16 for t in p)
        weight = Fraction(num, den)
        s = format(x, "017b")
        ring = [s[i:] + s[:i] for i in range(17)]
        assert min(ring) == s
        steps = [1 + j - i for i, j in zip(p, p[1:] + p[:1])]
        assert min(steps) >= 0 and sum(steps) == 17
        gain = 2 + int(s == "00100100100100101") - sum(a > 0 for a in steps)
        gains[gain] += weight
        amount = 0
        for w, j in zip(ring, p):
            u = int(w[1:], 2)
            h = int(w[0])
            if j == TABLE[u]:
                continue
            assert 0 < u < 65535
            (one if h else zero)[u, j] += weight
            amount += values(u, h, b, U, table)[j]
        assert amount == b * R * gain
    assert set(zero) == set(one)
    assert all(one[k] == b * zero[k] for k in zero)
    gain = sum(k * count for k, count in gains.items())
    total = sum(zero.values())
    assert gain == 1
    assert total == Fraction(R, U) == {2: Fraction(827, 2), 3: Fraction(3871, 6)}[b]
    print("Layer", b, "walks", len(rows), "balanced pairs", len(zero),
          "repair weight", gains[1], "loss weight", gains[-1],
          "net saving", gain, "optimal rate", total)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for b in (2, 3):
        check(b)

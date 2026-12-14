"""Exact width-16 priority optimum with one distinguished first letter.

Python 3.10+, standard library. Weights on all pairs within the remaining
alphabet and on the distinguished loop are 1. The outgoing and incoming
weights at the distinguished letter are b and c. Use fractions or strings.
"""
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
FILES = dict(zip("APQVG", (
    "six-exceptions/21141.bin", "six-exceptions/18725.bin",
    "threshold-16/offsets.bin", "high-change-16/cross.bin",
    "high-change-16/stair.bin")))


class Result(NamedTuple):
    probability: F
    winners: str
    mass: F
    baseline: F
    excess: F
    by_rule: dict


def optimum(m, b, c):
    """m = number of letters after the distinguished one, either 2 or 3."""
    b, c = F(b), F(c)
    if type(m) is not int or m not in (2, 3) or min(b, c) <= 0:
        raise ValueError("expected m=2 or 3 and positive weights")
    x = m*b*c
    prev, mass = F(2), F(1+m)
    for _ in range(2, 18):
        prev, mass = mass, (1+m)*mass - (m-x)*prev
    base = m+1 + 2*(mass-m-1)/17
    uniform = 1 if m == 2 else 65
    fixed = 15*((m**17-m)//17)
    v = 3*x**5 + (6+m+m**2)*x**4 + (4+m**4+m**5)*x**3
    costs = {"A": x**7 + uniform,
             "P": x**6 + uniform,
             "Q": 4*x**5 + 5*x**4 + 3*x**3 + uniform,
             "V": v + fixed,
             "G": v + (m**3+m**4-x)*x**4 + fixed}
    best = min(costs.values())
    return Result((base+best)/mass, "".join(r for r in costs if costs[r] == best),
                  mass, base, best, costs)


def selector(order, b, c):
    """Return a function on sequences of 16 symbols. First symbol has priority."""
    order = tuple(order)
    m = len(order)-1
    r = optimum(m,b,c).winners[0]
    letters = set(order)
    if len(letters) != m+1:
        raise ValueError("priority order must have distinct hashable letters")

    def load(name):
        data = (HERE.parent / FILES[name]).read_bytes()
        if len(data) != 65536 or max(data) >= 16:
            raise ValueError("invalid offset table")
        return data
    table = load(r)
    inner = ([load("P"), load("A")] if m == 3 else [load("A")]) if r in "APQ" else []

    def choose(window):
        w = tuple(window)
        if len(w) != 16 or not set(w) <= letters:
            raise ValueError("expected a window of 16 letters from the priority order")
        for a,t in zip(order,[table]+inner):
            u = 0
            for ch in w:
                u = 2*u + (ch != a)
            if u != 65535:
                return t[u]
        return (inner[-1] if inner else table)[65535]
    return choose


if __name__ == "__main__":
    for m in (2,3):
        for x in ((1,2,6,12,13,14,24,25) if m == 2 else (1,3,6,26,40,45,46,108,109)):
            r = optimum(m,F(x,m),1)
            print(f"m={m} x={x} {r.winners} excess={r.excess} probability={r.probability}")

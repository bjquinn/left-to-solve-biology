"""Rebuild a 17-step feasibility test and check a RUP trace.

Requires the python-sat package with MiniSat22. No solve call is used.
Run without arguments to check everything in one process.
"""
from pathlib import Path
from time import monotonic
import argparse
import gzip

N = 1 << 16
A = 16 * N
TOTAL = 505109
ROOT = Path(__file__).resolve().parent


def counters(x, t):
    """Sinz sequential counter for <= 2. x[0] is a dummy entry."""
    # a[i] records >= 1 in positions 1..i, b[i] records >= 2.
    # Number variables in first-use order of the sequential encoding.
    a = [None, t + 1, t + 2] + [t + 2*i - 1 for i in range(3, 16)]
    b = [None, None, t + 3] + [t + 2*i - 2 for i in range(3, 17)]
    for i in range(1, 16):
        yield [-x[i], a[i]]
        if i < 15:
            yield [-a[i], a[i+1]]
        yield [-x[i+1], -a[i], b[i+1]]
        if i < 15:
            yield [-b[i+1], b[i+2]]
        yield [-x[i+2], -b[i+1]]


def base():
    for u in range(N):
        for i in range(2, 17):
            yield [-16*u-i, 16*u+i-1]
    seen = bytearray(2*N)
    top = A + 2*N
    for least in range(1, 2*N - 1):
        if seen[least]:
            continue
        word = least
        charges = [None]
        for _ in range(17):
            if seen[word]:
                raise ValueError("short period")
            seen[word] = 1
            fee = A + word
            charges.append(fee)
            u = 16 * (word >> 1)
            v = 16 * (word % N)
            yield [fee, u + 1]
            yield [fee, -v - 16]
            for j in range(2, 17):
                yield [-u - j, v + j - 1]
                yield [fee, u + j, -v - j + 1]
            word = (word % N) * 2 + word // N
        if word != least:
            raise ValueError("rotation mismatch")
        yield from counters(charges, top)
        top += 30
    if top != 1410948:
        raise ValueError("variable count")


def verify(lo, hi):
    from pysat.solvers import Solver
    if not 1 <= lo <= hi <= TOTAL:
        raise ValueError("bad range")
    start = monotonic()
    with Solver(name="minisat22") as s:
        for count, rule in enumerate(base(), 1):
            s.add_clause(rule)
        if count != 5740110 or s.nof_vars() != 1410948:
            raise ValueError("base size")
        print("base", count, "range", lo, hi, flush=True)
        done = False
        with gzip.open(ROOT / "coarse.rup.gz", "rb") as lines:
            for n, text in enumerate(lines, 1):
                row = list(map(int, text.split()))
                if row.pop() != 0 or any(not 0 < abs(l) <= 1410948 for l in row):
                    raise ValueError(f"bad clause {n}")
                if not done:
                    if n >= lo:
                        possible, _ = s.propagate(assumptions=[-l for l in row])
                        if possible:
                            raise ValueError(f"failed RUP at {n}")
                    if s.add_clause(row, no_return=False) is False:
                        done = True
                        print("contradiction at", n, flush=True)
                if n % 10000 == 0 and n >= lo:
                    print(n, round(monotonic() - start, 1), flush=True)
                if n == hi and hi < TOTAL:
                    break
        if n != hi or (hi == TOTAL and (row or not done)):
            raise ValueError("incomplete proof")
        print("checked", lo, hi, "seconds", round(monotonic() - start, 1), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--first", type=int, default=1)
    p.add_argument("--last", type=int, default=TOTAL)
    args = p.parse_args()
    verify(args.first, args.last)

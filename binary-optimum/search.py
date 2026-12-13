"""Optional discovery aid. A fresh table can differ across solver versions.

Install python-sat to run the search. Verifying the shipped result needs
only verify.py and obstruction.py, both Python standard library.
"""
from pathlib import Path
import sys

from pysat.card import CardEnc
from pysat.solvers import Solver

N = 1 << 16
BASE = 15 * N
LAST = BASE + 2 * N - 2
EXCEPTION = 18725


def rotations(x):
    for _ in range(17):
        yield x
        x = 2 * (x % N) + (x // N)


def solve():
    # One flag per nonconstant rotation class, in increasing order.
    guards = {}
    canonical = [0] * (2 * N)
    for x in range(1, 2 * N - 1):
        if canonical[x]:
            continue
        guards[x] = LAST + 1 + len(guards)
        for y in rotations(x):
            canonical[y] = x
    flags = CardEnc.atmost(list(guards.values()), bound=1,
                           top_id=LAST + len(guards), encoding=1)
    # Load the original encoding without executing its certificate replay.
    # The neighboring counterexample directory is part of the archive.
    import runpy
    old = Path(__file__).resolve().parents[1] / "counterexample-16-1" / "run.py"
    rows = runpy.run_path(str(old))["base_rows"]
    with Solver(name="glucose3", with_proof=False) as solver:
        solver.append_formula(flags.clauses)
        for row in rows():
            if row[0] < -BASE:
                row.append(guards[canonical[-row[0] - BASE]])
            solver.add_clause(row)
        # Make both charges next to a missing unique minimum unconditional.
        solver.add_clause([-15 * 32767 - 1])
        solver.add_clause([15 * 65534 + 15])
        solver.add_clause([guards[EXCEPTION]])
        targets = CardEnc.atmost([BASE + t for t in rotations(EXCEPTION)],
                                 bound=3, top_id=flags.nv, encoding=1)
        solver.append_formula(targets.clauses)
        if not solver.solve():
            raise RuntimeError("unexpected infeasibility")
        model = solver.get_model()
    data = bytes(sum(x > 0 for x in model[15*u:15*u+15]) for u in range(N))
    assert max(data) <= 15 and data[32767] == 0 and data[65534] == 15
    for x in guards:
        jumps = [1 + data[t % N] - data[t >> 1] for t in rotations(x)]
        assert min(jumps) >= 0 and sum(j > 0 for j in jumps) == 2 + int(x == EXCEPTION)
    return data


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    result = solve()
    reference = Path(__file__).with_name("offsets.bin").read_bytes()
    print("Optimal counts reproduced. Same table bytes", result == reference)

"""Alternative replay via string rotations and MiniSat. Optional python-sat."""
from gzip import decompress
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parent
START = 15 * 65536
LAST = START + 131070
SIZE = 364


def necklaces():
    for i in range(1, 131071):
        s = f"{i:017b}"
        ring = [s[j:]+s[:j] for j in range(17)]
        if s == min(ring):
            yield ring


def rows():
    small = [r for r in necklaces() if r[0].count("1") == 5]
    assert len(small) == SIZE
    flags = {r[0]: LAST+i+1 for i, r in enumerate(small)}
    last = LAST + 3*SIZE
    # At most three of the class thresholds may be attained in total.
    for f in range(LAST+1, LAST+3*SIZE+1):
        yield [-f, last+1]
        if f > LAST+1:
            yield [-last+2, last+1]
            yield [-last+2, -f, last+2]
            yield [-last+1, last+2]
            yield [-last+1, -f, last+3]
            yield [-last, last+3]
            yield [-last, -f]
        last += 3

    for r in small:
        for i, rot in enumerate(r):
            selected = START+int(rot, 2)
            if i == 16:
                g = flags[r[0]]
                dest = [0, 0, g, g+SIZE, g+2*SIZE]
            else:
                dest = list(range(last+1, last+6))
                yield [-selected, dest[0]]
            if i:
                for j in range(5):
                    hit = last-4+j
                    if dest[j]:
                        yield [-hit, dest[j]]
                    if j == 4:
                        yield [-hit, -selected]
                    elif dest[j+1]:
                        yield [-hit, -selected, dest[j+1]]
            if i < 16:
                last += 5
    assert last == 1147598

    for w in range(65536):
        for t in range(15*w+2, 15*w+16):
            yield [-t, t-1]

    for r in necklaces():
        selected = [START+int(z, 2) for z in r]
        scores = [15*int(z[1:], 2) for z in r]
        escape = [flags[r[0]]] if r[0] in flags else []
        for i, base in enumerate(scores):
            for j in range(1, 15):
                yield [-base-j-1, scores[(i+1)%17]+j]
            if r[0].count("1") < 5:
                continue
            for a in range(17):
                if a == i:
                    continue
                rank = (a-i-1) % 17
                choice = []
                if rank:
                    choice.append(base+rank)
                if rank < 15:
                    choice.append(-(base+rank+1))
                yield [selected[a]] + [-t for t in choice]
                for t in choice:
                    yield [-selected[i], -selected[a], t] + escape


def audit():
    keep = decompress((ROOT / "used.gz").read_bytes())
    proof = decompress((ROOT / "proof.gz").read_bytes()).splitlines()
    assert len(keep) == 8704516 and max(keep) == 1
    assert proof[-1] == b"0"
    with Minisat22() as engine:
        for index, row in enumerate(rows()):
            if keep[index]:
                engine.add_clause(row)
        assert index+1 == len(keep)
        for n, line in enumerate(proof, 1):
            clause = [int(t) for t in line.split()]
            assert clause.pop() == 0 and all(clause)
            ok, _ = engine.propagate(assumptions=[-v for v in clause])
            assert not ok, n
            if not engine.add_clause(clause, no_return=False):
                print("MiniSat contradiction at deduction", n, "of", len(proof))
                return
    raise AssertionError("proof did not reach contradiction")


if __name__ == "__main__":
    audit()

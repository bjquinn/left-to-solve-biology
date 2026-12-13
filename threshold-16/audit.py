"""Alternative replay via string rotations and MiniSat. Optional python-sat."""
from gzip import decompress
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parent
START = 15 * 65536
LAST = START + 131070


def necklaces():
    for i in range(1, 131071):
        s = f"{i:017b}"
        ring = [s[j:]+s[:j] for j in range(17)]
        if s == min(ring):
            yield ring


def rows(caps):
    last = LAST
    flags = {}
    for idx, cap in enumerate(caps):
        if not cap:
            continue
        weight = 5 - idx
        size = (364, 140, 40, 8, 1)[idx]
        small = [r for r in necklaces() if r[0].count("1") == weight]
        assert len(small) == size
        initial = last
        for i, circle in enumerate(small):
            flags[circle[0]] = last + i + 1
        last += cap*size
        # The previous row occupies the preceding cap variables.
        for f in range(initial+1, last+1):
            yield [-f, last+1]
            if f > initial+1:
                for j in range(cap):
                    prev = last-cap+1+j
                    yield [-prev, last+1+j]
                    clause = [-prev, -f]
                    if j < cap-1:
                        clause.append(last+2+j)
                    yield clause
            last += cap

        for r in small:
            for i, rot in enumerate(r):
                selected = START + int(rot, 2)
                if i == 16:
                    g = flags[r[0]]
                    dest = [0, 0] + list(range(g, g+cap*size, size))
                else:
                    dest = list(range(last+1, last+cap+3))
                    yield [-selected, dest[0]]
                if i:
                    for j in range(cap+2):
                        hit = last-cap-1+j
                        if dest[j]:
                            yield [-hit, dest[j]]
                        if j == cap+1:
                            yield [-hit, -selected]
                        elif dest[j+1]:
                            yield [-hit, -selected, dest[j+1]]
                if i < 16:
                    last += cap+2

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
            if r[0].count("1") < 6-len(caps):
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


def audit(label, caps):
    folder = ROOT.parent / "skew-16" if label == "3" else ROOT
    prefix = "" if label == "3" else label + "-"
    keep = decompress((folder / (prefix + "used.gz")).read_bytes())
    proof = decompress((folder / (prefix + "proof.gz")).read_bytes()).splitlines()
    assert len(keep) > 0 and max(keep) == 1
    assert proof[-1] == b"0"
    with Minisat22() as engine:
        for index, row in enumerate(rows(caps)):
            if keep[index]:
                engine.add_clause(row)
        assert index+1 == len(keep)
        for n, line in enumerate(proof, 1):
            clause = [int(t) for t in line.split()]
            assert clause.pop() == 0 and all(clause)
            ok, _ = engine.propagate(assumptions=[-v for v in clause])
            assert not ok, n
            if not engine.add_clause(clause, no_return=False):
                print(label, "MiniSat contradiction at deduction", n, "of", len(proof))
                return
    raise AssertionError("proof did not reach contradiction")


if __name__ == "__main__":
    audit("3", (3,))
    audit("44", (4, 4))
    audit("51", (5, 1))
    audit("452", (4, 5, 2))

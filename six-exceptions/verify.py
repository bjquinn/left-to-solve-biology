"""Check the possible locations of one exceptional binary circle at width 16."""
import argparse
from gzip import decompress
from pathlib import Path

N = 65536
BASE = 15*N
LAST = BASE+2*N-2
ROOT = Path(__file__).resolve().parent
EXAMPLES = (18725, 19093, 21141)


def rotations(x):
    for _ in range(17):
        yield x
        x = (x % N)*2 + x//N


def copies(x):
    y = int(f"{x:017b}"[::-1], 2)
    return {min(rotations(z)) for z in (x, y, 2*N-1-x, 2*N-1-y)}


def representatives():
    seen = bytearray(2*N)
    for x in range(1,2*N-1):
        if not seen[x]:
            yield x
            for v in rotations(x):
                seen[v] = 1


REPS = list(representatives())
def configure(alternating):
    global GUARDS, RELAXED, M, ROWS
    if alternating:
        GUARDS = {}
        RELAXED = {x for x in REPS if sum(v % 4 == 1 for v in rotations(x)) == 8}
        assert RELAXED == {21845,43691}
        ROWS = 8781704 - 2*17*30
    else:
        GUARDS = {x: LAST+1+i for i,x in enumerate(
            x for x in REPS if x == min(copies(x)) and x not in EXAMPLES)}
        RELAXED = set()
        assert len(GUARDS) == 2052
        ROWS = 8781704 + 3*len(GUARDS)-2
    M = LAST + 2*len(GUARDS)



def base_rows():
    # Each allowed guard sets a flag on its prefix. Forbid a guard
    # when a previous prefix flag is true.
    for i,g in enumerate(GUARDS.values()):
        t = g + len(GUARDS)
        yield [-g,t]
        if i:
            yield [-t+1,t]
            yield [-g,-t+1]
    for u in range(N):
        a = u*15
        for j in range(1,15):
            yield [-a-j-1,a+j]
    for x in REPS:
        ring = list(rotations(x))
        pos = [BASE+y for y in ring]
        escape = [GUARDS[x]] if x in GUARDS else []
        for h in range(17):
            a = (ring[h] % N)*15
            b = (ring[(h+1) % 17] % N)*15
            for j in range(2,16):
                yield [-a-j,b+j-1]
            for p in range(17):
                if p == h:
                    continue
                j = (p-h-1) % 17
                row = [pos[p]]
                if j:
                    row.append(-a-j)
                if j < 15:
                    row.append(a+j+1)
                yield row
                if x in RELAXED:
                    continue
                if j:
                    yield [-pos[h],-pos[p],a+j] + escape
                if j < 15:
                    yield [-pos[h],-pos[p],-a-j-1] + escape


def test(T):
    assert len(T) == N and max(T) < 16
    assert sum(T[t//2] <= T[t%N] for t in range(2*N)) == 15423
    bad = []
    for x in REPS:
        seq = [T[v%N] for v in rotations(x)]
        jumps = [1+b-a for a,b in zip(seq,seq[1:]+seq[:1])]
        assert min(jumps) >= 0 and sum(jumps) == 17
        cost = sum(y>0 for y in jumps)
        assert 2 <= cost <= 3
        if cost == 3:
            bad.append(x)
    assert len(bad) == 1
    return bad[0]


def examples():
    assert len(REPS) == 7710
    seen = set()
    for k in EXAMPLES:
        T = (ROOT/f"{k}.bin").read_bytes()
        assert test(T) == k
        ids = set()
        for reflect in (False, True):
            for invert in (False, True):
                def entry(i):
                    if invert:
                        i = N-1-i
                    if reflect:
                        return 15-T[int(f"{i:016b}"[::-1],2)]
                    return T[i]
                ids.add(test(bytes(map(entry,range(N)))))
        assert ids == copies(k) and not seen & ids
        print(k, f"{k:017b}", k.bit_count(), sorted(ids))
        seen.update(ids)
    print("Distinct exceptions verified", len(seen))
    print("Guards", len(GUARDS), "Variables", M, "Clauses", ROWS)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def verify(keep, proof):
    # Signed literals are used directly as Python list indices. Negative
    # indices occupy the last M entries, disjoint from indices 1 through M.
    truth = bytearray(2*M+1)
    trail = []
    watches = [None]*(2*M+1)

    def store(row):
        for lit in row[:2]:
            if watches[lit] is None:
                watches[lit] = []
            watches[lit].append(row)

    def conflict(start):
        # Check the consequences of assigning trail[start:] to true.
        # The first two entries of each row are its watched literals.
        while start < len(trail):
            false = -trail[start]
            start += 1
            bucket = watches[false]
            if not bucket:
                continue
            j = 0
            while j < len(bucket):
                row = bucket[j]
                if row[0] == false:
                    row[0], row[1] = row[1], row[0]
                if row[1] != false:
                    raise ValueError("watch mismatch")
                other = row[0]
                if truth[other]:
                    j += 1
                    continue
                for t in range(2, len(row)):
                    candidate = row[t]
                    if not truth[-candidate]:
                        row[t], row[1] = false, candidate
                        bucket[j] = bucket[-1]
                        bucket.pop()
                        if watches[candidate] is None:
                            watches[candidate] = []
                        watches[candidate].append(row)
                        break
                else:
                    if truth[-other]:
                        return True
                    truth[other] = 1
                    trail.append(other)
                    j += 1
        return False

    require(len(keep) == ROWS and max(keep) <= 1, "mask")
    for i, row in enumerate(base_rows()):
        if keep[i]:
            require(2 <= len(row) and all(0 < abs(t) <= M for t in row), "base clause")
            store(row)
    require(i+1 == len(keep), "base count")
    steps = proof.splitlines()
    require(steps and steps[-1] == b'0', "empty clause missing")
    for line, raw in enumerate(steps, 1):
        row = list(map(int, raw.split()))
        require(row and row.pop() == 0, "terminator")
        require(all(0 < abs(lit) <= M for lit in row), "literal range")
        require(len(set(map(abs, row))) == len(row), "repeated variable")
        # Remove literals fixed at the permanent level. Skip a row if
        # it is already known true. The remaining literals are unassigned.
        if any(truth[x] for x in row):
            continue
        row = [x for x in row if not truth[-x]]
        fixed = len(trail)
        for lit in row:
            truth[-lit] = 1
            trail.append(-lit)
        require(conflict(fixed), f"unsupported deduction {line}")
        while len(trail) > fixed:
            truth[trail.pop()] = 0
        if not row:
            return line
        if len(row) == 1:
            truth[row[0]] = 1
            trail.append(row[0])
            if conflict(fixed):
                return line
        else:
            store(row)
    raise ValueError("no contradiction")


def native(keep, proof):
    # Optional faster check. Use the MiniSat propagation API only.
    from pysat.solvers import Solver
    require(len(keep) == ROWS and max(keep) <= 1, "mask")
    steps = proof.splitlines()
    require(steps and steps[-1] == b'0', "empty clause missing")
    with Solver(name="minisat22") as solver:
        for i,row in enumerate(base_rows()):
            if keep[i]:
                require(len(row)>=2 and all(0 < abs(t) <= M for t in row), "base clause")
                solver.add_clause(row)
        require(i+1 == ROWS, "base count")
        for line,raw in enumerate(steps,1):
            row = list(map(int,raw.split()))
            require(row and row.pop() == 0, "terminator")
            require(all(0 < abs(t) <= M for t in row), "literal range")
            require(len(set(map(abs,row))) == len(row), "repeated variable")
            if row:
                ok, _ = solver.propagate(assumptions=[-t for t in row])
                require(not ok, f"unsupported deduction {line}")
            else:
                raise ValueError("no contradiction before the empty clause")
            if not solver.add_clause(row,no_return=False):
                return line
    raise ValueError("no contradiction")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--alternating", action="store_true", help="check the two freely allowed circles")
    parser.add_argument("--native", action="store_true", help="use optional python-sat propagation")
    args = parser.parse_args()
    configure(args.alternating)
    prefix = "alternating-" if args.alternating else ""
    examples()
    mask = decompress((ROOT/(prefix+"used.gz")).read_bytes())
    proof = decompress((ROOT/(prefix+"proof.gz")).read_bytes())
    check = native if args.native else verify
    contradiction = check(mask, proof)
    print("Base clauses retained", sum(mask))
    print("Contradiction at step", contradiction)

"""Check the two-weight lower bounds. Python 3.10+ or optional python-sat."""
import argparse
from pathlib import Path
from gzip import decompress

N = 65536
BASE = 15 * N
LAST = BASE + 2 * N - 2


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def runs(x):
    return (x & ~(2*(x%N)+x//N)).bit_count()


CASES = {"two": (2,), "three": (3,), "edge": (3,2),
         "four": (4,5,2), "five": (5,1), "border": (3,8,2)}
SIZES = {"two": (66,), "three": (66,), "edge": (66,300),
         "four": (66,55,1456), "five": (66,2860), "border": (66,520,1456)}


def group(x):
    # -1 means no extras, None means no move-count restriction.
    j = runs(x)
    ell = x.bit_count()-j
    if j>=6 or (j==5 and ell>0):
        return -1
    if j==5:
        return 0
    if case in ("four","five","border"):
        if j==4 and ell>{"four":0,"five":9,"border":2}[case]:
            return -1
        return 5-j if j>5-len(CASES[case]) else None
    if case=="edge":
        if j>=3 and 2*j+ell>10:
            return -1
        if j==4 and ell==2:
            return 1
    elif j==4 and ell >= (4 if case=="two" else 2):
        return -1
    return None


def labels(idx, first):
    seen = bytearray(2 * N)
    out = {}
    for u in range(1, 2 * N - 1):
        if seen[u]:
            continue
        x = u
        for _ in range(17):
            seen[x] = 1
            x = 2 * (x % N) + x // N
        if group(u) == idx:
            out[u] = first + len(out) + 1
    return out


def build(caps):
    blocks = []
    flags = {}
    start = LAST
    for idx, cap in enumerate(caps):
        if cap == 0:
            continue
        group = labels(idx, start)
        require(len(group) == SIZES[case][idx], "wrong class count")
        blocks.append((start, group, cap))
        flags.update(group)
        start += len(group) * (cap + cap**2 + 16 * (cap + 2))
    return blocks, flags, start


def counters(base, group, cap):
    # One bank of flags per circle and one global count per run count.
    start = base + cap * len(group)
    top = start + cap**2 * len(group)
    for i in range(cap * len(group)):
        x = base + 1 + i
        end = start + cap * i
        yield [-x, end + 1]
        if i:
            for j in range(1, cap + 1):
                previous = end - cap + j
                yield [-previous, end + j]
                extra = [end + j + 1] if j < cap else []
                yield [-previous, -x] + extra

    # On one circle count distinct selected positions. The last row sends
    # thresholds 3 through cap+2 directly into this group's global count.
    for word, flag in group.items():
        old = None
        for step in range(17):
            x = BASE + word
            word = 2 * (word % N) + word // N
            if step == 16:
                row = [None, None] + [flag + i * len(group) for i in range(cap)]
            else:
                row = list(range(top + 1, top + 1 + cap + 2))
                top += cap + 2
                yield [-x, row[0]]
            if old:
                for j in range(cap + 2):
                    if row[j]:
                        yield [-old[j], row[j]]
                    if j + 1 == cap + 2:
                        yield [-old[j], -x]
                    elif row[j+1]:
                        yield [-old[j], -x, row[j+1]]
            old = row
    require(top == base + len(group) * (cap + cap**2 + 16*(cap+2)), "wrong local count")


def base_rows(blocks, flags):
    for block in blocks:
        yield from counters(*block)
    for word in range(N):
        first = word * 15
        for i in range(1, 15):
            yield [-first-i-1, first+i]
    seen = bytearray(2*N)
    for least in range(1, 2*N-1):
        if seen[least]:
            continue
        ring = []
        x = least
        for _ in range(17):
            require(not seen[x], "short period")
            seen[x] = 1
            ring.append(x)
            x = (x % N)*2 + (x // N)
        require(x == least, "rotation")
        # R is indexed by the rotation starting at the selected position.
        chosen = [BASE + y for y in ring]
        escape = [flags[least]] if least in flags else []
        for h in range(17):
            a = (ring[h] % N)*15
            b = (ring[(h+1) % 17] % N)*15
            for j in range(2, 16):
                yield [-a-j, b+j-1]
            if group(least) is None:
                continue
            for p in range(17):
                if p == h:
                    continue
                j = (p-h-1) % 17
                row = [chosen[p]]
                if j:
                    row.append(-a-j)
                if j < 15:
                    row.append(a+j+1)
                yield row
                if j:
                    yield [-chosen[h], -chosen[p], a+j] + escape
                if j < 15:
                    yield [-chosen[h], -chosen[p], -a-j-1] + escape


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

    require(len(keep) > 0 and max(keep) <= 1, "mask")
    for i, row in enumerate(base_rows(blocks, flags)):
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
    require(len(keep) > 0 and max(keep) <= 1, "mask")
    steps = proof.splitlines()
    require(steps and steps[-1] == b'0', "empty clause missing")
    with Solver(name="minisat22") as solver:
        for i,row in enumerate(base_rows(blocks, flags)):
            if keep[i]:
                require(len(row)>=2 and all(0 < abs(t) <= M for t in row), "base clause")
                solver.add_clause(row)
        require(i+1 == len(keep), "base count")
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
        raise SystemExit("Enable assertions.")
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--native", action="store_true", help="optional MiniSat propagation")
    args = parser.parse_args()
    case = args.case
    caps = CASES[case]
    blocks, flags, M = build(caps)
    root = Path(__file__).resolve().parent
    prefix = case
    mask = decompress((root / (prefix+"-used.gz")).read_bytes())
    proof = decompress((root / (prefix+"-proof.gz")).read_bytes())
    check = native if args.native else verify
    step = check(mask, proof)
    print(prefix, "variables", M, "clauses", len(mask), "used", sum(mask),
          "proof lines", len(proof.splitlines()))
    print("Contradiction at step", step)

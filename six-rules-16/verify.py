"""Check the cubic lower bounds. Python 3.10+ or optional python-sat."""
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


CASES = {"linear":[3,3,2],
         "constant":[3,3,3,3],
         "fourth":[3,1,2,1],
         "threeones":[3,1,3,5,1],
         "onetwo":[3,3,1,4,1],
         "minusone":[3,3,3,4,0],
         "minustwo":[3,3,3,4,2,0],
         "zeros":[3,3,3,3],
         "bottom":[3,3,3,4,1,1,2],
         "minusthree":[3,3,3,4,2,2,5]}
SIZES = {"linear":[66,524,374],
         "constant":[66,524,374,234],
         "fourth":[66,300,165,196],
         "threeones":[66,300,165,55,196],
         "onetwo":[66,300,165,55,180],
         "minusone":[66,524,374,234,138],
         "minustwo":[66,524,374,234,138,92],
         "zeros":[66,300,165,55],
         "bottom":[66,300,165,55,110,66,26],
         "minusthree":[66,524,374,234,138,92,49]}


def copies(word):
    # Each unit of cost contributes one copy, read consecutively.
    if case in ["fourth","threeones","onetwo","zeros","bottom"]:
        return 1
    j=runs(word)
    return 1 << max(0,4-j)


def group(x):
    # -1 forbids extras, None leaves only the forward inequalities.
    j=runs(x)
    ell=x.bit_count()-j
    if j>5 or (j==5 and ell):
        return -1
    if j==5:
        return 0
    if case=="fourth":
        if j==4:
            return -1 if ell>=3 else 3-ell if ell else None
        if j==3:
            return 3 if ell==5 else -1 if ell>=4 else None
        return -1 if 4*j+ell>=17 else None
    if case=="threeones":
        if j==4:
            return 3-ell if ell<=2 else -1
        if j==3:
            return 4 if ell==5 else -1 if ell>=4 else None
        return -1 if 3*j+ell>=13 else None
    if case=="onetwo":
        if j==4:
            return 3-ell if ell<=2 else -1
        if j==3:
            return 4 if ell==4 else -1 if ell>4 else None
        return -1 if 3*j+ell>=12 else None
    if case=="zeros":
        if j==4:
            return 3-ell if ell<=2 else -1
        return -1 if 3*j+ell>12 else None
    if case=="bottom":
        if j==4:
            return 3-ell if ell<=2 else -1
        if j==3:
            return 6-ell if ell<=2 else -1
        return -1 if 3*j+ell>9 else None
    degree=3*j+ell
    if degree>=15:
        return -1
    k=15-degree
    return k if k<len(CASES[case]) else None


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
        start += len(group)*(cap+16*(cap+2)) + cap**2*sum(copies(u) for u in group)
    return blocks, flags, start


def counters(base, group, cap):
    # One bank of flags per circle and one global count per group.
    start = base + cap * len(group)
    inputs = []
    for threshold in range(cap):
        for word,flag in group.items():
            inputs.extend([flag+threshold*len(group)]*copies(word))
    top = start + cap*len(inputs)
    for i,x in enumerate(inputs):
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
    require(top == base + len(group)*(cap+16*(cap+2)) + cap*len(inputs), "wrong local count")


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

"""Binary obstruction with a budget on the number of exceptional circles."""
from gzip import decompress
from pathlib import Path

N = 65536
BASE = 15 * N
LAST = BASE + 2 * N - 2


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def labels():
    seen = bytearray(2 * N)
    out = {}
    for u in range(1, 2 * N - 1):
        if seen[u]:
            continue
        x = u
        for _ in range(17):
            seen[x] = 1
            x = 2 * (x % N) + x // N
        if 3 <= u.bit_count() <= 5:
            out[u] = LAST + len(out) + 1
    return out


G = labels()
assert len(G) == 40 + 140 + 364
CAP = 63
M = LAST + len(G) * (1 + CAP)


def counters():
    start = LAST + len(G)
    for i, (u, x) in enumerate(G.items()):
        # A true flag adds its weight to the previous prefix sum.
        weight = 4**(u.bit_count() - 3)
        end = start + CAP * i
        for j in range(1, weight+1):
            yield [-x, end + j]
        if i:
            for j in range(1, CAP + 1):
                yield [-(end - CAP + j), end + j]
                extra = [end + j + weight] if j + weight <= CAP else []
                yield [-(end - CAP + j), -x] + extra


def base_rows():
    yield from counters()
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
        chosen = [BASE + y for y in ring]
        escape = [G[least]] if least in G else []
        for h in range(17):
            a = (ring[h] % N)*15
            b = (ring[(h+1) % 17] % N)*15
            for j in range(2, 16):
                yield [-a-j, b+j-1]
            if least.bit_count() < 3:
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

    require(len(keep) == 8849508 and max(keep) <= 1, "mask")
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


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    mask = decompress((root / "used.gz").read_bytes())
    proof = decompress((root / "proof.gz").read_bytes())
    n = verify(mask, proof)
    print("base clauses used", sum(mask), "contradiction at deduction", n)
    print("At least one exceptional class has six or more ones, or the")
    print("sum over exceptional classes with 3, 4 and 5 ones, using")
    print("weights 1, 4 and 16 respectively, is at least 64.")

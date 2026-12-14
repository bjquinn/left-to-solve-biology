"""Replay a width-16 exclusion. Python 3.10+, optional python-sat."""
from pathlib import Path
from gzip import decompress
import argparse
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
        if 3 <= u.bit_count() <= 6:
            out[u] = LAST + len(out) + 1
    return out


CASES = {
    "a": (0,1,6,4,10,25,0,15),
    "b": (1,3,6,0,4,24,15,30),
    "c": (1,3,6,0,25,30,0,30),
}
parser = argparse.ArgumentParser()
parser.add_argument("case",choices=CASES)
parser.add_argument("--native",action="store_true",help="use optional python-sat propagation")
args = parser.parse_args()
LOW,SECOND,TOP,FIVE,BRIDGE,HIGH,SIX,PAIR = CASES[args.case]
EXTRA = args.case=="b"
NUM = {"a":9475642, "b":9607662, "c":9488382}[args.case]
G = labels()
assert len(G) == 40+140+364+728
H = {u:LAST+len(G)+1+i for i,u in enumerate(x for x in G if 4<=x.bit_count()<=6)}
P = {u:LAST+len(G)+len(H)+1+i for i,u in enumerate(x for x in G if 4<=x.bit_count()<=5)}
Q = {u:max(P.values())+1+i for i,u in enumerate(P)}
if not EXTRA:
    Q = {}
CAP = 89
AFTER = LAST + (len(G)+len(P)+len(H)+len(Q)) * (1 + CAP)
M = AFTER + (728+504)*47 + len(Q)*15


def counters():
    start = LAST + len(G) + len(P) + len(H) + len(Q)
    assert start == max((Q or P).values())
    items=[]
    for u,x in G.items():
        w=u.bit_count()
        items.append((x,{3:1,4:LOW,5:FIVE,6:SIX}[w]))
        if u in H:
            yield [-H[u],x]
            items.append((H[u],{4:SECOND-LOW,5:BRIDGE-FIVE,6:PAIR-SIX}[w]))
        if u in P:
            yield [-P[u],H.get(u,x)]
            items.append((P[u],{4:TOP-SECOND,5:HIGH-BRIDGE}[w]))
            if u in Q:
                yield [-Q[u],P[u]]
                items.append((Q[u],TOP if w==4 else HIGH))
    assert start + len(items)*CAP == AFTER
    for i,(x,weight) in enumerate(items):
        end = start + CAP * i
        for j in range(1, weight+1):
            yield [-x, end + j]
        if i:
            for j in range(1, CAP+1):
                yield [-(end - CAP + j), end + j]
                extra = [end + j + weight] if j + weight <= CAP else []
                yield [-(end - CAP + j), -x] + extra


def protect():
    # Flags on positions chosen by a window that omits a zero.
    top=AFTER
    for x in G:
        if x.bit_count()<4:continue
        pos=[top+i+1 for i in range(17)]
        top+=17
        for j in range(15):
            a=top+2*j+1
            b=a+1
            yield [-pos[j],a]
            yield [-a,-pos[j+1],b]
            if x in H:
                yield [-b,-G[x],H[x]]
            if x in Q:
                d=top+31+j
                yield [-b,-pos[j+2],P[x]]
                yield [-b,-pos[j+2],d]
                if j:yield [-d+1,d]
                if j<14:yield [-d,-pos[j+3]]
            else:
                yield [-b,-pos[j+2]]
            if j:
                yield [-a+2,a]
                yield [-b+2,b]
        top+=45 if x in Q else 30
        if x in H:
            yield [-pos[15],-pos[16],-G[x],H[x]]
            yield [-a,-pos[16],-G[x],H[x]]
        u=x
        for h in range(17):
            if u<N:
                for j in range(16):
                    row=[pos[(h+1+j)%17]]
                    if j:row.append(-15*u-j)
                    if j<15:row.append(15*u+j+1)
                    if x in P:row.append((Q or P)[x])
                    yield row
            u=2*(u%N)+u//N
    assert top==M


def base_rows():
    yield from counters()
    yield from protect()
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
        if not 3<=least.bit_count()<=12:continue
        chosen = [BASE + y for y in ring]
        escape = [G[least]] if least in G else []
        for h in range(17):
            a = (ring[h] % N)*15
            b = (ring[(h+1) % 17] % N)*15
            for j in range(2, 16):
                yield [-a-j, b+j-1]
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

    require(len(keep) == NUM and max(keep) <= 1, "mask")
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
    require(len(keep) == NUM and max(keep) <= 1, "mask")
    steps = proof.splitlines()
    require(steps and steps[-1] == b'0', "empty clause missing")
    with Solver(name="minisat22") as solver:
        for i,row in enumerate(base_rows()):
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


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    root = Path(__file__).resolve().parent
    mask = decompress((root/(args.case+"-used.gz")).read_bytes())
    proof = decompress((root/(args.case+"-proof.gz")).read_bytes())
    print(args.case,"variables",M,"clauses",len(mask),"used",sum(mask),"lines",len(proof.splitlines()))
    n = (native if args.native else verify)(mask,proof)
    print("Contradiction at step",n)

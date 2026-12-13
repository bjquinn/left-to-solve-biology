"""Python 3.12, standard library. A size proof, three published sets and their waiting times."""
from collections import Counter, deque
from itertools import permutations, product
from pathlib import Path

BASES = "ACGT"
MIXED = """00001 00011 00012 00013 00101 00102 00103 00112
00121 00131 01012 012213 001332 010233 012132""".split()
PURE = ["0", "00003"]


def rc(x):
    return tuple(3-d for d in x[::-1])


def groups(seed):
    # Use all relabelings respecting complementary pairs. Cyclically
    # rotating a period does not change the walk it represents.
    cycles = set()
    for p in permutations(range(4)):
        if any(p[i] + p[3-i] != 3 for i in range(4)):
            continue
        t = tuple(p[int(c)] for c in seed)
        for a in (t,rc(t)):
            cycles.add(min(a[j:]+a[:j] for j in range(len(a))))
    return cycles


def lower():
    edges = set(product(range(4),repeat=5))
    fixed = {x for x in product(range(4),repeat=4) if x == rc(x)}
    assert len(fixed) == 16
    counts = Counter()
    for seed in PURE+MIXED:
        cycles = groups(seed)
        counts[len(seed)] += len(cycles)
        for t in cycles:
            for i in range(len(t)):
                x = (t*5)[i:i+5]
                assert x[:4] not in fixed and x[1:] not in fixed
                assert (len({min(d,3-d) for d in x}) == 2) == (seed in MIXED)
                edges.remove(x)  # Fails on any repeated edge.
    assert counts == {1:4,5:124,6:36} and len(edges) == 184
    mixed={e for e in edges if len({min(d,3-d) for d in e})==2}
    assert len(mixed)==144
    assert sum(x[:4] in fixed for x in mixed)==48
    assert sum(len(groups(s)) for s in MIXED)==156
    print("mixed lower bound",156+48)
    print("closed walks by length",dict(sorted(counts.items())))
    # Pair incoming and outgoing edges of each nonfixed vertex.
    successor = {}
    for v in product(range(4),repeat=4):
        ins = sorted(e for e in edges if e[1:] == v)
        outs = sorted(e for e in edges if e[:4] == v)
        assert len(ins) == len(outs)
        if v not in fixed:
            successor.update(zip(ins,outs,strict=True))
    lengths = []
    for e in sorted(x for x in edges if x[:4] in fixed):
        n = 0
        while True:
            edges.remove(e)
            n += 1
            if e[1:] in fixed:
                break
            e = successor[e]
        lengths.append(n)
    assert len(lengths) == 64 and not edges
    print("fixed-to-fixed paths",len(lengths),"covering",sum(lengths),"edges")
    print("size lower bound",sum(counts.values())+len(lengths))


def index(word):
    if len(word) != 5:
        raise ValueError("expected a five-letter word")
    i = 0
    for a in word:
        i = 4*i + BASES.index(a)
    return i


def read(size):
    data = Path(__file__).with_name(f"set{size}.bin").read_bytes()
    assert len(data) == 128
    return int.from_bytes(data, "little")


def hit(word,bitmap):
    return bool(bitmap & (1 << index(word)))


def verify(size,width):
    bits = read(size)
    marks = {word for word in product(range(4),repeat=5)
             if hit("".join(BASES[x] for x in word),bits)}
    assert len(marks) == size
    assert {rc(x) for x in marks} == marks
    graph = {v:[] for v in product(range(4),repeat=4)}
    indeg = Counter()
    for word in product(range(4),repeat=5):
        if word not in marks:
            graph[word[:-1]].append(word[1:])
            indeg[word[1:]] += 1
    queue = deque(x for x in graph if indeg[x] == 0)
    paths = {x:x for x in graph}
    total = 0
    while queue:
        v = queue.popleft()
        total += 1
        for u in graph[v]:
            if len(paths[u]) <= len(paths[v]):
                paths[u] = paths[v]+(u[-1],)
            indeg[u] -= 1
            if indeg[u] == 0:
                queue.append(u)
    assert total == 256
    miss = max(paths.values(),key=len)
    assert len(miss) == width+3
    assert all(miss[i:i+5] not in marks for i in range(width-1))
    print("set",size,"maximum unmarked starts",width-1,"first guaranteed length",width+4)
    print("one longest miss","".join(BASES[x] for x in miss))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    lower()
    verify(228,33)
    verify(230,29)

    verify(232,27)

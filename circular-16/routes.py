"""Verify the six-change routing argument. Python 3.10+."""
from collections import Counter, defaultdict, deque
from itertools import product
from math import comb


def rotations(w):
    return {w[i:]+w[:i] for i in range(len(w))}


def seed(w):
    # A spelling beginning at a run boundary.
    assert w[0]!=w[-1]
    return "".join(x for i,x in enumerate(w) if x!=w[i-1])


def roles(w):
    # Each role is the spelling of the run letters starting at that run.
    return {seed(v) for v in rotations(w) if v[-1]!=v[0]==v[1]}


def maxflow(source, outgoing, good):
    # One unit per augmentation is enough here. Use reverse arcs so that
    # a previously chosen path can be rerouted.
    left = defaultdict(Counter)
    for u,row in outgoing.items():
        for v,c in row.items():
            left[u][v]=c
    for v in good:
        left[v]["end"]=6
    value = 0
    while True:
        prev = {source:None}
        q = deque([source])
        while q and "end" not in prev:
            u = q.popleft()
            for v,c in left[u].items():
                if c and v not in prev:
                    prev[v]=u
                    q.append(v)
        if "end" not in prev:
            return value
        v = "end"
        while v!=source:
            u = prev[v]
            left[u][v]-=1
            left[v][u]+=1
            v = u
        value+=1


def check(start):
    types = sorted(rotations(start))
    d = len(types)
    assert d in (2,3,6)
    bits = {w:1<<i for i,w in enumerate(types)}
    marked = {start:0}
    outgoing = {}
    layer = {start}
    counts = []
    for k in range(7,13):
        incoming = defaultdict(Counter)
        for u in layer:
            outgoing[u]=Counter()
            for v in rotations(u):
                w = min(rotations(v[:1]+v))
                outgoing[u][w]+=1
                incoming[w][u]+=1
        layer = set(incoming)
        # Every class has 6 choices of starting run boundary, with
        # periodicity taken into account by counting the spellings.
        assert sum(len(rotations(w)) for w in layer)*6==k*d*comb(k-1,5)
        for w in layer:
            marked[w]=sum(bits[v] for v in roles(w))
            assert marked[w]
            # Directly count all longer spellings with the pair at 0,1.
            pairs = Counter(min(rotations(v[1:])) for v in rotations(w) if v[0]==v[1])
            assert pairs==incoming[w]
            for unmarked in range(1,1<<d):
                m = (marked[w]&unmarked).bit_count()
                if m:
                    cap = sum(c for u,c in incoming[w].items()
                              if k==7 or marked[u]&unmarked)
                    assert cap>=m
        sizes = {sum(bool(marked[w]&bit) for w in layer) for bit in bits.values()}
        assert len(sizes)==1
        counts.append(sizes.pop())

    assert counts[-1]=={2:146,3:192,6:252}[d]
    endpoints = {w for w in layer if marked[w]&1}
    assert len(endpoints)==counts[-1]
    # Blocking every endpoint for the first role loses one unit.
    # Restore a single such endpoint and check that full flow is possible.
    assert maxflow(start,outgoing,layer-endpoints)==d-1
    assert maxflow(start,outgoing,(layer-endpoints)|{min(endpoints)})==d
    return d,len(layer),tuple(counts)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for b in (2,3):
        starts = Counter()
        for a in product("012"[:b],repeat=6):
            w = "".join(a)
            if len(set(w))!=b or w!=min(rotations(w)):
                continue
            if any(x==y for x,y in zip(w,w[1:]+w[:1])):
                continue
            starts[check(w)]+=1
        for (d,size,counts),n in sorted(starts.items()):
            print(b,"other letters,",n,"run orders with",d,"roles,",size,"endpoints")
            print("Per role, lengths 7 through 12",*counts)
    print("All six-change cut checks and boundary routing examples passed.")

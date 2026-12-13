"""Checks for odd lengths and constructions over an alphabet with paired letters.
Use integers 0,...,q-1 paired by XOR 1. In the DNA example use A,T,C,G.
"""
from collections import Counter, deque
from itertools import product, combinations
from math import gcd


def rc(x):
    return tuple(i ^ 1 for i in reversed(x))


def rotations(x):
    return [x[j:] + x[:j] for j in range(len(x))]


def ordinary(q,n):
    return sum(q**gcd(n,i) for i in range(n))//n


def fixed_extra(q,n,w=None):
    m = (n-1)//2
    return sum(q**((1+gcd(n,d))//2) for d in range(1,m+1)
               if w is None or d % w in (0,1))


def mixed_extra(q,n):
    return (q//2)*(q//2-1)*sum(q**((g-1)//2) for g in range(1,n) if not n % g)


def lower(q,n):
    return ordinary(q,n)+fixed_extra(q,n)+mixed_extra(q,n)


def direct(q,n):
    # Exhaust all n-words with one distinguished fixed state. Group by rotation.
    counts = Counter()
    for u in product(range(q),repeat=(n-1)//2):
        for a in range(q):
            t = u+rc(u)+(a,)
            orb = rotations(t)
            assert orb.index(t) == 0
            ds = [i for i,x in enumerate(orb) if x[:-1] == rc(x[:-1])]
            assert len(ds) <= 2 and all(x != t for x in orb[1:])
            if len(ds) > 1:
                counts[min(ds[1],n-ds[1])] += 1
    assert sum(counts.values()) == 2*fixed_extra(q,n)
    assert all(counts[d] == 2*q**((1+gcd(n,d))//2) for d in range(1,(n+1)//2))


def bridge(m,a,b):
    A,B = (a^1,),(b^1,)
    a,b = (a,),(b,)
    # Each entry is a word, first shift and last shift. The states at
    # successive shifts form a chain along the interior of one anchored arc.
    for i in range(m):
        if i:
            yield A*(m-i)+B*i+b*i+a*(m-i+1),m-i+1,m+i+1
        yield b*i+a*(m-i)+A*(m-i)+B*i+b,max(1,i),2*m-i


def obstruction(n):
    m = n//2
    start = last = None
    a,b = 0,2
    for _ in range(4):
        for x,j,k in bridge(m,a,b):
            orb = rotations(x)
            assert len(x) == n and 1 <= j < k < n
            assert [i for i,z in enumerate(orb) if z[:-1] == rc(z[:-1])] == [0]
            assert last is None or last == orb[j][:-1]
            if start is None:
                start = orb[j][:-1]
            last = orb[k][:-1]
        a,b = b ^ 1,a
    assert last == start


def disjoint(q,n):
    # Try every filler and data pair for small parameters. A single group
    # of words is used for the two reverse-complement partner cycles.
    groups = {}
    for g in range(1,n):
        if n % g:
            continue
        for h in product(range(q), repeat=g//2):
            filler = h+rc(h)
            for pair in combinations(range(0,q,2),2):
                group = g,filler,pair
                a,b = pair
                for _ in range(4):
                    for x,_,_ in bridge(n//g//2,a,b):
                        full = tuple(t for y in x for t in filler+(y,))
                        for word in (full,rc(full)):
                            anchors = [v for v in rotations(word) if v[:-1] == rc(v[:-1])]
                            assert len(anchors) == 1
                            assert groups.setdefault(anchors[0],group) == group
                    a,b = b^1,a
    assert 2*len(set(groups.values())) == mixed_extra(q,n)


def rank(q,a,b):
    i,j = a//2,b//2
    m = 3*(q//2-min(i,j))-1
    if i == j:
        return (m if a%2 == 0 else -m) if a == b else 0
    if i < j:
        return (m if a%2 == 0 else -m)+1
    return (m if b%2 == 0 else -m)-1


def selected(q,x):
    a,b,c = x
    return rank(q,a,b) >= rank(q,b,c)


def longest(q,n,marked):
    assert all(rc(x) in marked for x in marked)
    adj = {u:[] for u in product(range(q),repeat=n-1)}
    indeg = Counter()
    for u in adj:
        for b in range(q):
            x = u+(b,)
            if x not in marked:
                adj[u].append(x[1:])
                indeg[x[1:]] += 1
    todo = deque(u for u in adj if not indeg[u])
    steps = Counter()
    seen = 0
    while todo:
        u = todo.popleft()
        seen += 1
        for v in adj[u]:
            steps[v] = max(steps[v],1+steps[u])
            indeg[v] -= 1
            if not indeg[v]:
                todo.append(v)
    assert seen == q**(n-1)
    return max(steps.values())


def binary():
    # Length seven has a forced extra pair beyond the two-anchor bound.
    cycle = (1,0,0,1,1,1,0,0)
    for i in range(8):
        edge = (cycle+cycle)[i:i+7]
        ring = rotations(edge)
        assert any(r[:-1] == rc(r[:-1]) for r in ring)
        assert edge[:-1] != rc(edge[:-1]) and edge[1:] != rc(edge[1:])
    witnesses = {
        5:[0,9,10,12,13,14,16,17,21,25,30,31],
        7:[0,7,8,10,11,14,15,19,23,24,25,26,27,36,37,42,45,50,51,71,83,85,87,89,109,115,119,127]
    }
    for n,words in witnesses.items():
        marks = {tuple(map(int,format(x,f"0{n}b"))) for x in words}
        assert len(marks) == lower(2,n)+2*(n==7)
        print("binary exact",n,len(marks),"longest unmarked",longest(2,n,marks))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    for q,stop in [(2,21),(4,13),(6,9),(8,7)]:
        for n in range(3,stop+1,2):
            direct(q,n)
    for n in range(3,52,2):
        obstruction(n)
    for q,stop in [(4,27),(6,15),(8,9)]:
        for n in range(3,stop+1,2):
            disjoint(q,n)
    print("fixed states, four chains and disjoint families checked")
    for q in range(2,19,2):
        marked = {x for x in product(range(q),repeat=3) if selected(q,x)}
        length = longest(q,3,marked)
        assert len(marked) == lower(q,3) and length == 3*q-4
        print("triples",q,len(marked),"longest unmarked",length)
    binary()
    print("DNA length, ordinary, fixed extra, mixed extra, lower bound")
    for n in [3,5,7,9,11,15,17,21,25,27,31]:
        print(n,ordinary(4,n),fixed_extra(4,n),mixed_extra(4,n),lower(4,n))
    print("extra for width 8,16 at length 17",fixed_extra(4,17,8),fixed_extra(4,17,16))

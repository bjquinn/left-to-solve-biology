"""Minimum size of a reverse-complement-invariant set of DNA triples for each width."""
from itertools import product

# Alphabet A,T,C,G represented by 0,1,2,3. Complement toggles bit zero.
def rc(v):
    return (v % 4 ^ 1)*4 + (v//4 ^ 1)


def cost(h, edges):
    return sum(h[b]-h[a] < 2 for a,b in edges)


def solve(w):
    h = [0]*16
    diagonal = [[4*i+i for i in (j, j+1)] for j in (0, 2)]
    pairs = [(v,rc(v)) for v in range(16) if v < rc(v) and v//4 != v % 4]
    assert len(pairs) == 4
    parts = [[], [], []]
    for i in range(64):
        a,b = i//4,i%16
        key = [j for j,D in enumerate(diagonal) if a in D or b in D]
        assert len(key) <= 1
        parts[key[0] if key else 2].append((a,b))
    assert list(map(len,parts)) == [14,14,36]
    best = 65
    chosen = None
    domain = range(1-w,w)
    for ranks in product(domain,repeat=4):
        for (a,b),v in zip(pairs,ranks):
            h[a],h[b] = v,-v
        value = cost(h,parts[2])
        if value+4 >= best:  # four mandatory constant triples
            continue
        for (a,b),edges in zip(diagonal,parts):
            low = 15
            for u in domain:
                h[a],h[b] = u,-u
                t = cost(h,edges)
                if t < low:
                    low,x = t,u
            h[a],h[b] = x,-x
            value += low
        if value < best:
            best,chosen = value,h[:]
    return best,chosen


def verify(w, size, h):
    assert all(h[v] == -h[rc(v)] and abs(h[v]) < w for v in range(16))
    marked = {i for i in range(64) if h[i%16] < h[i//4]+2}
    assert len(marked) == size
    assert {16*(i%4 ^ 1)+4*(i//4%4 ^ 1)+(i//16 ^ 1) for i in marked} == marked
    ends = set(range(16))
    for _ in range(w):
        ends = {(4*a+b)%16 for a in ends for b in range(4) if 4*a+b not in marked}
    assert not ends
    return sum(1 << i for i in marked)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    print("width size bitmap ranks in base-four order")
    for width in range(1,10):
        size,h = solve(width)
        bitmap = verify(width,size,h)
        print(width,size,format(bitmap,"016x"),*h)
    assert size == 30

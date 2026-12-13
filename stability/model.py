"""Finite model for the uniform single-substitution objective."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 65536
SOURCE, SINK = N, N + 1
INF = 10**15
METHODS = [(16, "offset"), (8, "offset"), (8, "fragment")]


def seed(w):
    path = "binary-optimum/offsets.bin" if w == 16 else "seed-8-9.bin"
    raw = (HERE.parent / path).read_bytes()
    assert w in (8, 16) and len(raw) == N and max(raw) < w
    return raw


def targets(w):
    """Intersect the original absolute choices for both completions."""
    f = seed(w)
    d = [set(range(w)) for _ in range(N)]
    seen = bytearray(2*N)
    for first in range(1, 2*N-1):
        if seen[first]:
            continue
        x = first
        windows = []
        for _ in range(17):
            assert not seen[x]
            seen[x] = 1
            windows.append(x >> 1)
            x = 2*(x % N) + x//N
        assert x == first
        if first.bit_count() == 16:
            continue
        used = {(i + f[u]) % 17 for i, u in enumerate(windows)}
        for i, u in enumerate(windows):
            d[u].intersection_update((p-i) % 17 for p in used)
    for u in range(N):
        if u == 0 or u.bit_count() >= 15:
            d[u] = {f[u]}
        assert f[u] in d[u]
    # A missing full-window minimum always gives a charged transition.
    # Singleton-minimum windows have pinned choices.
    for j in range(16):
        assert f[N-1-(32768 >> j)] == j % w
    while True:
        changed = False
        for x in range(1, 2*N-1):
            if x.bit_count() == 16:
                continue
            u, v = x >> 1, x % N
            i, j = max(d[u]), min(d[v])
            if i > 1 + max(d[v]):
                d[u].remove(i)
                changed = True
            if min(d[u]) > 1 + j:
                d[v].remove(j)
                changed = True
        if not changed:
            break
    assert max(map(len, d)) == 2
    return bytes(map(min, d)), bytes(map(max, d))


def graph(w, metric, b, low, high):
    """Return the constant and the directed arcs in reproducible order."""
    assert (w, metric) in METHODS and 1 <= b <= 3
    k = 17 - w if metric == "fragment" else 0
    unary = [0]*N
    edges = []
    constant = 0
    for x in range(N-1):
        p = b**x.bit_count()
        l, h = low[x], high[x]
        if k:
            # Both orientations of the change between two non-minimum
            # letters are accounted for at their respective endpoints.
            cover = (1 << k)-1
            left = (x & (cover << (16-l-k))).bit_count()
            right = (x & (cover << (16-h-k))).bit_count()
            constant += (b-1)*p*left
            unary[x] += (b-1)*p*(right-left)
        # Introducing a lower letter puts the new offset at j mod w.
        # Every starting offset occurs exactly 16/w times.
        constant += 2*(3-b)*p*(16 if k else 16-16//w)
        for j in range(16):
            y = x | (32768 >> j)
            if x == y or y == N-1:
                continue
            def loss(i, t):
                return int(i != t or i <= j < i+k)
            a, c = loss(l, low[y]), loss(l, high[y])
            d, e = loss(h, low[y]), loss(h, high[y])
            wt = 2*b*p
            penalty = (c+d-a-e)*wt
            assert penalty >= 0
            constant += a*wt
            unary[x] += (e-c)*wt
            unary[y] += (c-a)*wt
            if penalty:
                edges.append((x, y, penalty))
    for u, t in enumerate(unary):
        if t > 0:
            edges.append((u, SINK, t))
        if t < 0:
            edges.append((SOURCE, u, -t))
            constant += t
    for x in range(1, 2*N-1):
        if x.bit_count() == 16:
            continue
        u, v = x >> 1, x % N
        assert low[u] <= low[v]+1 and high[u] <= high[v]+1
        if high[u] > low[v]+1:
            edges.append((u, v, INF))
    return constant, edges

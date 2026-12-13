"""Compare the hand-written proof generator with the search encoding."""
import gzip
from hashlib import sha256
from itertools import zip_longest
import struct

from pysat.card import CardEnc
from replay import base, TOTAL, ROOT


def expected():
    # The original Glucose search used PySAT's sequential encoding.
    # Rotate strings explicitly here to check bit indexing and order.
    n = 65536
    for u in range(n):
        for j in range(2, 17):
            yield [-16*u-j, 16*u+j-1]
    top = 18*n
    for x in range(1, 2*n-1):
        s = format(x, "017b")
        t = s + s
        if any(t[i:i+17] < s for i in range(1, 17)):
            continue
        fees = []
        for i in range(17):
            u = int(t[i:i+16], 2)
            v = int(t[i+1:i+17], 2)
            h = int(t[i:i+17], 2) + 16*n
            fees.append(h)
            yield [h, 16*u+1]
            yield [h, -16*v-16]
            for j in range(2, 17):
                yield [-16*u-j, 16*v+j-1]
                yield [h, 16*u+j, -16*v-j+1]
        c = CardEnc.atmost(fees, bound=2, top_id=top, encoding=1)
        yield from c.clauses
        top = c.nv


def main():
    digest = sha256()
    for i, (a, b) in enumerate(zip_longest(base(), expected()), 1):
        if a != b:
            raise ValueError((i, a, b))
        digest.update(struct.pack("<" + "i"*(len(a)+1), *a, 0))
    if i != 5740110:
        raise ValueError("base length")
    print("All", i, "clauses identical. SHA-256 over little-endian signed 32-bit words")
    print(digest.hexdigest())
    data = ROOT / "coarse.rup.gz"
    print("SHA-256 compressed proof", sha256(data.read_bytes()).hexdigest())
    with gzip.open(data, "rb") as lines:
        for n, raw in enumerate(lines, 1):
            a = [int(k) for k in raw.split()]
            if a.pop() != 0 or any(not 1 <= abs(literal) <= 1410948 for literal in a):
                raise ValueError(n)
            if len(set(map(abs, a))) != len(a):
                raise ValueError(f"repeated variable at {n}")
        if n != TOTAL or a:
            raise ValueError("expected empty final clause")
    print("Checked proof syntax", n, "lines")


if __name__ == "__main__":
    main()

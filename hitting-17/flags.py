"""Construct and check an optimal (16,17) universal hitting set. Standard library."""
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).resolve().parent
N = 1 << 16
SOURCE = (HERE.parent / "binary-optimum" / "offsets.bin").read_bytes()
DELETE = (37522, 75042, 37520, 75043)
INSERT = (42148, 9380, 103057)


def construct():
    assert len(SOURCE) == N and max(SOURCE) < 16
    marks = bytearray(2 * N)
    for x in range(2 * N):
        jump = 1 + SOURCE[x % N] - SOURCE[x // 2]
        assert jump >= 0
        marks[x] = jump > 0
    assert sum(marks) == 15423
    for x in DELETE:
        assert marks[x]
        marks[x] = 0
    for x in INSERT:
        assert not marks[x]
        marks[x] = 1
    return bytes(marks)


MARKS = construct()


def hit(word):
    """True for a flagged 17-letter word over a totally ordered alphabet."""
    if len(word) != 17:
        raise ValueError("expected 17 letters")
    a = min(word)
    mask = 0
    for c in word:
        mask = 2 * mask + int(c != a)
    return bool(MARKS[mask])


def pack():
    return bytes(sum(MARKS[i+j] << j for j in range(8)) for i in range(0, 2*N, 8))


def longest():
    # Round k gives the longest unflagged path of at most k steps starting here.
    h = bytes(N)
    alive = []
    for length in range(1, 17):
        h = bytes(max(0 if MARKS[x] else 1+h[x % N],
                      0 if MARKS[x+1] else 1+h[(x+1) % N])
                  for x in range(0, 2*N, 2))
        alive.append(h.count(length))
    assert alive[-1] == 0 and alive[-2] > 0 and max(h) == 15
    assert all(h[N-1-(1 << (15-j))] == j for j in range(16))
    assert all(MARKS[x] == (h[x // 2] <= h[x % N]) for x in range(2*N))
    return alive


def check():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    data = pack()
    assert (HERE / "flags.bin").read_bytes() == data
    print("flags SHA-256", sha256(data).hexdigest())
    print("surviving starts at lengths 1 through 16", *longest())
    assert MARKS[N-1] == MARKS[2*N-2] == 1
    seen = set()
    for x in range(2*N):
        if x in seen:
            continue
        y, count, size = x, 0, 0
        while y not in seen:
            seen.add(y)
            count += MARKS[y]
            size += 1
            y = (2*y) % (2*N) + (y // N)
        assert y == x and (size, count) in ((1, 1), (17, 2))
    assert len(seen) == 2*N and sum(MARKS) == 15422
    print("binary words", len(seen), "binary hits", sum(MARKS))
    for q in (2, 3, 4, 5, 8):
        weight = [sum(r**j for r in range(q)) for j in range(17)] + [0]
        total = sum(weight[x.bit_count()] for x in range(2*N))
        selected = sum(weight[x.bit_count()] for x in range(2*N) if MARKS[x])
        removed = sum(weight[x.bit_count()] for x in DELETE)
        added = sum(weight[x.bit_count()] for x in INSERT)
        assert total == q**17 and selected == q + 2*((q**17-q)//17)
        assert removed - added == weight[6]
        print("alphabet", q, "hits", selected, "total", total, "removed", removed, "added", added)
    test = "T"*15 + "A" + "T"*16
    assert [i for i in range(16) if hit(test[i:i+17])] == [15]
    print("T^15 A T^16 has its only hit at offset 15")


if __name__ == "__main__":
    check()

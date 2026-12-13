"""Check a width-16 table and compute its lifted density using integer weights."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

TABLE = Path(__file__).resolve().with_name("offsets.bin").read_bytes()


def select(window):
    """Return a zero-based offset into 16 totally ordered letters."""
    if len(window) != 16:
        raise ValueError("expected exactly 16 letters")
    low = min(window)
    mask = 0
    for symbol in window:
        mask = 2 * mask + int(symbol != low)
    return TABLE[mask]


def census(q):
    # A one bit denotes any letter strictly greater than the minimum.
    # With no zero bit, the mask has no realizations. For the constant
    # zero mask each choice of minimum gives one word (including 0**0).
    weights = [sum(b**r for b in range(q)) for r in range(17)] + [0]
    total = charged = 0
    for word in range(1 << 17):
        weight = weights[word.bit_count()]
        step = 1 + TABLE[word & 65535] - TABLE[word >> 1]
        if step < 0:
            raise ValueError(f"backwards at {word:017b}")
        total += weight
        if step > 0:
            charged += weight
    assert total == q**17
    return charged


def check():
    assert len(TABLE) == 65536 and max(TABLE) <= 15
    assert TABLE[32767] == 0 and TABLE[65534] == 15
    print("SHA-256", sha256(TABLE).hexdigest())
    # For binary circles cover every rotation, including the two constant
    # words. Use the actual selector on the windows, including all ones.
    cost = Counter()
    exceptions = []
    seen = set()
    for i in range(131072):
        if i in seen:
            continue
        s = format(i, "017b")
        rotations = []
        while int(s, 2) not in seen:
            seen.add(int(s, 2))
            rotations.append(select(s[:16]))
            s = s[1:] + s[0]
        assert int(s, 2) == i
        steps = [1 + b - a for a, b in zip(rotations, rotations[1:] + rotations[:1])]
        assert min(steps) >= 0 and sum(steps) == len(steps)
        k = sum(d > 0 for d in steps)
        cost[k] += 1
        if k > 2:
            exceptions.append((s, k))
    assert len(seen) == 131072
    print("binary classes by changes", dict(cost), "exceptions", exceptions)
    assert cost == {1: 2, 2: 7709, 3: 1}
    assert exceptions == [("00100100100100101", 3)]
    for q in (2, 3, 4, 5):
        base = q + 2 * ((q**17 - q) // 17)
        achieved = census(q)
        assert achieved == base + sum(b**6 for b in range(q))
        print("q", q, "base", base, "achieved", achieved, "out of", q**17)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()

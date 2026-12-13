"""Check the standalone 16 KiB file without the source rank table or edit list."""
from collections import Counter
from math import comb
from pathlib import Path


def membership(word):
    if len(word) != 17:
        raise ValueError("expected a 17-letter word")
    minimum = min(word)
    i = sum(1 << j for j, c in enumerate(reversed(word)) if c > minimum)
    return (DATA[i // 8] >> (i % 8)) & 1


DATA = Path(__file__).with_name("flags.bin").read_bytes()


def check():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    assert len(DATA) == 16384
    flags = {format(i*8 + j, "017b") for i, b in enumerate(DATA)
             for j in range(8) if (b >> j) & 1}
    assert {"1"*17, "0"*17, "1"*16+"0", "0"+"1"*16} <= flags
    # Reverse check. Reachable 16-bit endings after extending by unmarked edges.
    nodes = {format(i, "016b") for i in range(65536)}
    remaining = []
    for _ in range(16):
        nodes = {u[1:] + b for u in nodes for b in "01" if u + b not in flags}
        remaining.append(len(nodes))
    assert not nodes and remaining[-2] > 0
    print("surviving ends at lengths 1 through 16", *remaining)
    # Coverage forces at least two hits per nonconstant rotation class.
    # This size check therefore also proves each such class has exactly two.
    assert len(flags) == 2 + 2*((2**17-2)//17)
    counts = Counter(x.count("1") for x in flags)
    assert all(counts[j] * 17 == 2 * comb(17, j) for j in range(1, 17))
    print("flag counts by weight", *(counts[j] for j in range(18)))
    # Fix the minimum among the 15 interior positions. For each set of
    # positions above it, all larger interior letters have the same effect.
    # Test each pair of actual flanking letters, allowing a new minimum.
    total = hits = 0
    for bits in range(2**15 - 1):
        pattern = format(bits, "015b")
        for a in range(4):
            mult = (3-a)**bits.bit_count()
            if not mult:
                continue
            mid = tuple(a+int(b) for b in pattern)
            for left in range(4):
                for right in range(4):
                    hits += mult * membership((left,) + mid + (right,))
                    total += mult
    assert hits == 2021161084 and total == 4**17
    print("four letters", hits, "of", total)


if __name__ == "__main__":
    check()

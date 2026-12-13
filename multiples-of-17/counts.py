"""Integer counts for the scaled-width theorem. This is not the RUP checker."""
from math import comb, isqrt
from functools import cache


@cache
def divisors(n):
    small = [d for d in range(1, isqrt(n)+1) if n % d == 0]
    return small + [n//d for d in reversed(small) if n//d != d]


@cache
def primitive(q, n):
    words = q**n - sum(d * primitive(q, d) for d in divisors(n) if d < n)
    answer, remainder = divmod(words, n)
    assert remainder == 0 and answer >= 0
    return answer


def counts(q, scale, width=None):
    n = scale * 17
    w = n - 1 if width is None else width
    if not (q >= 2 and scale >= 1 and n <= 2*w and w < n):
        raise ValueError("requires q >= 2, scale >= 1, n/2 <= w < n")
    mass = sum(d * primitive(q, d) for d in divisors(n))
    assert mass == q**n
    necklace = sum(((d + w - 1)//w) * primitive(q, d) for d in divisors(n))
    excess = q**(scale-1) * comb(q, 2)
    return necklace, excess, necklace + excess, mass


def test_circle_geometry(q, scale):
    # Exhaust all nonconstant binary rotation classes, gaps and pairs for
    # selected small parameters. Orient each expanded circle at its sole
    # nonconstant residue, then check every possible shift by its columns.
    from itertools import combinations, product
    seen = set()
    rows = 0
    for i in range(1, 131071):
        if i in seen:
            continue
        bits = format(i, "017b")
        for j in range(17):
            seen.add(int(bits[j:] + bits[:j], 2))
        for gap in product(range(q), repeat=scale-1):
            for pair in combinations(range(q), 2):
                letters = tuple(pair[int(x)] for x in bits)
                circle = tuple(c for x in letters for c in (x,) + gap)
                assert len(circle) == 17 * scale
                packed = bytes(circle)
                assert (packed+packed).find(packed, 1) == len(packed)
                varying = [j for j in range(scale) if len(set(circle[j::scale])) > 1]
                assert varying == [0] and circle[1:scale] == gap
                assert tuple(sorted(set(circle[::scale]))) == pair
                assert circle[::scale] == letters
                rows += 1
    assert rows == 7710 * q**(scale-1) * comb(q, 2)
    print("expanded classes", q, scale, rows)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    for g in (1, 2, 3, 4, 5):
        ans = counts(4, g)
        assert ans == counts(4, g, (17*g + 1)//2)
        print("width", 17*g-1, "base, extra, bound, denominator", *ans)
    for g in (1, 2, 3):
        test_circle_geometry(4, g)

"""Verify both tables, count by weight, and evaluate exact model examples."""
from pathlib import Path
from itertools import combinations, permutations, product

HERE = Path(__file__).resolve().parent
OLD = (HERE.parent / "binary-optimum" / "offsets.bin").read_bytes()
NEW = (HERE / "offsets.bin").read_bytes()
COEFF = (0, 0, 0, 3, 5, 4)


def census(table):
    """Use the least cyclic rotation of each nonconstant word, once."""
    assert len(table) == 65536 and max(table) < 16
    assert table[32767] == 0 and table[65534] == 15
    visited = bytearray(1 << 17)
    classes = [0] * 18
    extra = [0] * 18
    high = {}
    for least in range(1, 131071):
        if visited[least]:
            continue
        x = least
        picks = []
        for hole in range(17):
            assert x >= least and not visited[x]
            visited[x] = 1
            picks.append(table[x & 65535])
            x = 2 * (x & 65535) + (x >> 16)
        assert x == least
        moves = [1+b-a for a, b in zip(picks, picks[1:]+picks[:1])]
        assert min(moves) >= 0 and sum(moves) == 17
        count = sum(bool(v) for v in moves)
        selected = {(j+1+p) % 17 for j, p in enumerate(picks)}
        assert count == len(selected) >= 2
        r = least.bit_count()
        classes[r] += 1
        extra[r] += count - 2
        if count > 2 and r >= 5:
            high[least] = count
    assert sum(visited) == 131070 and sum(classes) == 7710
    assert classes[5] == 364
    print("excess by weight 1 to 6", extra[1:7], "high classes", high)
    return tuple(extra)


def costs(rare, rest):
    """Excess mass for the two pinned binary tables, with zero the rarer bit."""
    assert 0 < rare <= rest
    return rare**11 * rest**6, (
        4 * rare**12 * rest**5 + 5 * rare**13 * rest**4 + 3 * rare**14 * rest**3
    )


def floor(a, b):
    """Binary minimum excess, with arbitrary orientation."""
    if not a or not b:
        return 0
    return min(costs(min(a, b), max(a, b)))


def lower_for_order(order):
    """Lower bound for one priority order. Equality for ascending order."""
    return sum(floor(a, sum(order[i+1:])) for i, a in enumerate(order))


def selector(masses):
    """Return a zero-based selector on words of 16 integer labels.
    masses[j] is the positive integer weight of label j. Ties favor low labels.
    """
    if len(masses) < 2 or any(not isinstance(x, int) or x <= 0 for x in masses):
        raise ValueError("expected at least two positive integer weights")
    order = sorted(range(len(masses)), key=lambda x: (masses[x], x))
    ranks = {letter: i for i, letter in enumerate(order)}
    rules = {}
    suffix = sum(masses)
    for letter in order[:-1]:
        a = masses[letter]
        suffix -= a
        old, new = costs(a, suffix)
        rules[letter] = OLD if old <= new else NEW
    rules[order[-1]] = OLD

    def choose(word):
        if len(word) != 16 or any(x not in ranks for x in word):
            raise ValueError("expected 16 known integer labels")
        first = min(word, key=ranks.get)
        mask = 0
        for x in word:
            mask = 2*mask + int(x != first)
        return rules[first][mask]

    return choose


def report(weights):
    a = sorted(weights)
    denominator = sum(a)**17
    pure = sum(x**17 for x in a)
    assert (denominator-pure) % 17 == 0
    base = pure + 2*((denominator-pure)//17)
    pair = sum(floor(x, y) for x, y in combinations(a, 2))
    opt = lower_for_order(a)
    old = sum(x**11 * sum(a[i+1:])**6 for i, x in enumerate(a))
    assert pair <= opt <= old
    print("weights", weights, "denominator", denominator, "base", base,
          "pair floor", pair, "priority excess", opt, "old excess", old)
    return base, opt, denominator


def order_checks():
    trials = 0
    for n in range(2, 7):
        for w in product((1, 2, 5, 6, 23), repeat=n):
            assert lower_for_order(w) >= lower_for_order(sorted(w))
            trials += 1
    for weights in ((1, 7, 11, 18, 96, 501), (1, 2, 7, 32, 165, 852),
                    (997, 1000, 4096, 1), (1, 1, 1, 97)):
        target = lower_for_order(sorted(weights))
        for v in permutations(weights):
            assert lower_for_order(v) >= target
            trials += 1
    print("priority orders tested", trials)

    # Exact check for each adjacent exchange, including equality at c = 0.
    points = 0
    for a in range(1, 51):
        for b in range(a, 61):
            for c in range(0, 321):
                assert floor(a, b+c)+floor(b, c) <= floor(b, a+c)+floor(a, c)
                points += 1
    print("adjacent swaps tested", points)


def test_binary():
    # Check both bit orientations and both tables using the public selector.
    for weights in ((1, 5), (6, 1), (1, 1), (1, 20)):
        pick = selector(weights)
        table = [pick([(x >> j) & 1 for j in range(15, -1, -1)]) for x in range(65536)]
        moves = 0
        for x in range(131072):
            step = 1 + table[x & 65535] - table[x >> 1]
            assert step >= 0
            if step:
                r = x.bit_count()
                moves += weights[0]**(17-r) * weights[1]**r
        base, opt, _ = report(weights)
        assert base + opt == moves


if __name__ == "__main__":
    assert census(OLD) == (0,)*6 + (1,) + (0,)*11
    assert census(NEW) == COEFF + (0,)*12
    for x in (5096551836360, 5096551836361):
        p, q = costs(10**12, x)
        assert (p < q) == (x == 5096551836360)
    print("cutoff strictly between 5.096551836360 and 5.096551836361")
    test_binary()
    order_checks()
    for w in ([1, 9], [1, 1, 1, 7], [1, 1, 1, 97], [1, 2, 2, 7]):
        report(w)
    for q in (4, 5, 6, 7, 8, 20, 256):
        x = sorted([1]*q)
        base = q + 2*((q**17 - q)//17)
        opt = lower_for_order(x)
        print("q", q, "priority excess", opt, "moves", base+opt, "out of", q**17)

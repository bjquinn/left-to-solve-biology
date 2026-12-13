"""Check all numerical steps of the support-by-support counting argument.

The finite obstruction and the construction have separate proof checkers.
"""
from itertools import product, combinations
from math import comb


def onto(b, r):
    return sum((-1)**j * comb(b, j) * (b-j)**r for j in range(b+1))


def check_fillings(b, r):
    # A filling spells the r nonzero letters in the unique orientation
    # specified by its binary rotation class.
    fillings = [s for s in product(range(b), repeat=r) if len(set(s)) == b]
    assert len(fillings) == onto(b, r)
    double = sum(all(s.count(j) >= 2 for j in range(b)) for s in fillings)
    # The three witnesses include at most two hidden ones. For any choice
    # of those two indices, require the corresponding letters to recur.
    possible = {sum(s.count(s[i]) >= 2 and s.count(s[j]) >= 2 for s in fillings)
                for i, j in combinations(range(r), 2)}
    assert len(possible) == 1
    return len(fillings), possible.pop(), double


def verify():
    budget = 90
    for b in (2, 3):
        target = onto(b, 6)
        print("Other letters", b, "target", target)
        for r in range(3, 8):
            total, preserved, doubled = check_fillings(b, r)
            print("r", r, "all", total, "witnesses preserved", preserved,
                  "all repeated", doubled)
            if r == 3:
                assert total * budget >= target
            if r in (4, 5, 6):
                cheap = {4: 1, 5: 9, 6: 55}[r]
                full = {4: 6, 5: 25, 6: budget}[r]
                assert preserved * budget >= cheap * target
                assert total * budget >= full * target
            if r == 7:
                assert doubled >= target
        # For larger r, append copies of a fixed symbol to the double
        # fillings counted at r=7. The map is injective.
    for q in (2, 3, 4):
        one_class = {k: onto(k-1, 6) for k in range(2, q+1)}
        extra = sum(comb(q, k)*one_class[k] for k in one_class)
        assert extra == sum(j**6 for j in range(1, q))
        baseline = q + 2*((q**17 - q)//17)
        print("alphabet", q, "extra", extra, "charged", baseline + extra, "inputs", q**17)
        assert baseline + extra == {2:15423, 3:15193028, 4:2021161878}[q]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    verify()

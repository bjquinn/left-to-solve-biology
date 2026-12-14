"""Exact choice of edits to the width-16 table on symmetric Markov input."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
from runpy import run_path


base = run_path(str(Path(__file__).with_name("switches.py")))
T = base["T"]
N = 65536


def linear_terms():
    flips = base["options"](3)
    assert flips == base["options"](1) == base["options"](2)
    base["interactions"](flips)
    terms = {}
    for u, new in flips.items():
        if u == 0:
            continue
        old = T[u]
        assert 2 <= u.bit_count() <= 14
        inc, out = [], []
        for bit in (0, 1):
            left = T[u//2+bit*(N//2)]
            right = T[(2*u+bit) % N]
            inc.append((new >= left)-(old >= left))
            out.append((right >= new)-(right >= old))
        assert inc == [-y for y in out]
        # Sign of the single-edit change divided by p-h.
        d = inc[u>>15] - inc[u & 1]
        if d:
            assert abs(d) == 1 and u < N//2 and u % 2 == 1
            terms[u] = d
    assert len(terms) == 9
    return flips, terms


def shift_cost(A, x):
    a, d = A[x//2], A[x % N]
    assert a <= d+1
    return int(a <= d)


def direct(A):
    # Coefficient i multiplies p^i h^(16-i). Divide the polynomial by four.
    # A run of one-bits can start in b ways. Subsequent ones can repeat
    # the last letter or change it to one of b-1 others.
    result = [0]*17
    for t in range(2*N-1):
        if not shift_cost(A, t):
            continue
        s = f"{t:017b}"
        same0 = sum(a == d == '0' for a, d in zip(s, s[1:]))
        same1 = sum(a == d == '1' for a, d in zip(s, s[1:]))
        runs = s.count('01') + int(s[0] == '1')
        for b in range(4):
            if b == 0 and t:
                continue
            for i in range(same1+1):
                result[same0+i] += b**runs * comb(same1, i) * (b-1)**(same1-i)
    return result


def gain(masks, side):
    # Expand |p-h| times the total probability of a selected 16-bit mask.
    ans = [0]*17
    for u in masks:
        ones = u.bit_count()
        r = (u & ~(u>>1)).bit_count()
        zero_pairs = 16 - ones - r
        high_pairs = ones - r
        for b in (1, 2, 3):
            for i in range(high_pairs+1):
                a = side*b**r * comb(high_pairs, i) * (b-1)**(high_pairs-i)
                ans[zero_pairs+i+1] += a
                ans[zero_pairs+i] -= a
    return ans


def rate(P, p):
    h = (1-p)/3
    return sum(z*p**i*h**(16-i) for i, z in enumerate(P))/4


def check():
    flips, terms = linear_terms()
    original = direct(T)
    assert sum(original) == 2021161878
    for side in (-1, 1):
        chosen = sorted(u for u, v in terms.items() if side*v < 0)
        print("Below" if side == -1 else "Above", "1/4 change", [(u, T[u], flips[u]) for u in chosen])
        assert not any((2*u+bit) % N in chosen for u in chosen for bit in (0, 1))
        A = bytearray(T)
        for u in chosen:
            A[u] = flips[u]
        changed = direct(A)
        assert sum(changed) == sum(original)
        delta = [a-b for a,b in zip(original,changed)]
        assert delta == gain(chosen, side)
        print("All coefficients verified", delta)
        for i in ([0, 2, 4, 5] if side < 0 else [5, 6, 8, 10, 14, 18, 20]):
            p = F(i,20)
            before, after = rate(original,p), rate(changed,p)
            assert 0 <= after <= before <= 1
            print(str(p), f"{float(before):.12f}", f"{float(after):.12f}",
                  f"{float((before-after)*10**6):.9f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()

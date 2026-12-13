"""Exact rates and certificates for selecting one of w overlapping (w+1)-mers.

Python 3.12, standard library. An ordered word is a sequence of comparable symbols.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from runpy import run_path


def check(ok):
    if not ok:
        raise ValueError("verification failed")


def width(word):
    w, r = divmod(len(word), 2)
    check(r == 0 and w >= 2)
    return w


def ordered(word):
    """Offset of the first descent modulo w. Fall back to the last change."""
    w = width(word)
    last = 0
    for i in range(1, 2*w):
        if word[i-1] > word[i]:
            return i % w
        if word[i-1] != word[i]:
            last = i
    return last % w


def by_positions(w, changes):
    """Switch-only rule S. changes is a sorted list inside the window."""
    if not changes:
        return 0
    i = changes[0]
    if i >= w or len(changes) == 1:
        return i % w
    if changes[1] - i >= w:
        return changes[1] - w
    if len(changes) >= 3 and changes[2] - i <= w:
        return i
    return i - 1


def switches(word):
    w = width(word)
    return by_positions(w, [i for i in range(1, 2*w) if word[i-1] != word[i]])


def run_coeff(w,k):
    if k == 0:
        return 1
    return comb(2*w-1,k-1) + comb(w-1,k-1)


def switch_coeff(w,k):
    if k <= 2:
        return run_coeff(w,k)
    return run_coeff(w,k) - comb(w-1,k-1) - (w-1)*comb(w-2,k-3)


def positions_paid(w,k,j,r):
    """Placement count for a fixed list of the k+1 run labels, k>=2."""
    if j == 1:
        return (comb(w,k-1) + comb(2*w-1,k-1)
                - comb(w-1,r-2)*comb(w-1,k-r))
    return comb(w-1,j-1)*comb(w,k-j) + int(j == k)*comb(2*w-1,k-1)


def ordered_coeffs(w,q):
    """Aggregate run-label lists by last symbol and the first two descents."""
    check(w >= 2 and q >= 2)
    coeff = [Q(1), Q(2)]
    states = {(v,0,0):1 for v in range(q)}
    for k in range(1,2*w+1):
        new = {}
        for (a,j,r), n in states.items():
            for b in range(q):
                if a == b:
                    continue
                key = (b, k if a>b and not j else j, k if a>b and j==1 and not r else r)
                new[key] = new.get(key,0)+n
        states = new
        count = q*(q-1)**k
        check(sum(states.values()) == count)
        if k >= 2:
            value = sum(n*positions_paid(w,k,j or k,r or k)
                        for (_,j,r),n in states.items())
            coeff.append(Q(value,count))
    check(coeff[2] == 3*w-2)
    rho = Q(2*q-1,6*(q-1))
    check(coeff[3] == run_coeff(w,3) - rho*Q((w-1)*(3*w-4),2))
    return coeff


def rate(coeff, p):
    p = Q(p)
    check(0 <= p <= 1)
    return sum(v*(1-p)**i*p**(len(coeff)-1-i) for i,v in enumerate(coeff))


def minimum_switch_counts(w):
    """Three exhaustive cases for the lower bound, each a coefficient list."""
    L = 2*w
    for leading in [[1,3],[1,2,3*w-1],[1,2,3*w-2,2*(w-1)**2]]:
        m = len(leading)
        yield leading + [(comb(L,i)+w-1)//w for i in range(m,L+1)]


def separation(w,q,p0):
    """Each lower polynomial beats the ordered rule on p0 <= p < 1."""
    coeff = ordered_coeffs(w,q)
    check(3*w > 8*q-4)
    for k in range(3,2*w+1):
        check(coeff[k] < switch_coeff(w,k))
    z = (1-p0)/p0
    for i,low in enumerate(minimum_switch_counts(w),1):
        gap = [a-b for a,b in zip(low,coeff)]
        check(all(v==0 for v in gap[:i]) and gap[i] > 0)
        bound = gap[i] + sum(min(v,0)*z**(j-i) for j,v in enumerate(gap) if j>i)
        check(bound > 0)
        print("Positive margin after division by z^"+str(i),fmt(bound))


def crossover(coeff):
    """Compare with the length-31 uniform-optimal witness."""
    m = Path(__file__).resolve().parent.parent / 'optimal-31' / 'markov.py'
    h = run_path(str(m))['histogram']()
    baseline = [Q(h[30-k],4*3**k) for k in range(31)]
    diff = [a-b for a,b in zip(coeff,baseline)]
    check(diff[:4] == [0,Q(-1,2),Q(7,18),Q(-94,9)])
    check(all(x>0 for x in diff[4:]))
    check(Q(7,9)**2 < 4*Q(3,2)*Q(94,9))
    scale = 10**15
    def sign(n):
        return sum(a*(scale-n)**k*n**(30-k) for k,a in enumerate(diff))
    lo,hi = 0,scale
    while hi-lo > 1:
        mid = (lo+hi)//2
        if sign(mid) > 0:
            lo = mid
        else:
            hi = mid
    check(sign(lo)>0>sign(hi))
    print("Crossing strictly between",f"0.{lo:015d}","and",f"0.{hi:015d}")
    return baseline


def fmt(x):
    with localcontext() as c:
        c.prec = 48
        return format(Decimal(x.numerator)/Decimal(x.denominator),'.12f')


if __name__ == '__main__':
    w,q = 15,4
    coeff = ordered_coeffs(w,q)
    print("Ordered coefficients, 0 through 30 changes")
    print(*coeff)
    print("Unnormalized charged counts, ordered rule")
    print(*(v*(4*3**k) for k,v in enumerate(coeff)))
    old = crossover(coeff)
    separation(w,q,Q(994,1000))
    S = [switch_coeff(w,i) for i in range(31)]
    R = [run_coeff(w,i) for i in range(31)]
    print("p | old certificate | first run | switches S | ordered | lower bound for switch-only rules")
    for p in map(Q,['1/4','9/10','19/20','49/50','99/100','497/500','199/200','999/1000']):
        floor = min(rate(b,p) for b in minimum_switch_counts(w))
        print(p,*(fmt(rate(a,p)) for a in [old,R,S,coeff]),fmt(floor),sep=" | ")

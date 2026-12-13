"""Exact comparisons for repeated letters. Requires only Python 3.12."""
from fractions import Fraction as Q
from decimal import Decimal, localcontext
from itertools import product
from math import comb
from pathlib import Path
from runpy import run_path


def require(ok):
    if not ok:
        raise ValueError("check failed")


def first_run(word, w):
    """A zero-based offset for windows of any positive multiple of w letters."""
    require(w >= 2 and len(word) and len(word) % w == 0)
    for i in range(1,len(word)):
        if word[i] != word[0]:
            return i % w
    return 0


def rate(w,m,p):
    """Exact first-run move probability, p the probability of repeating."""
    p = Q(p)
    require(w >= 2 and m >= 1 and 0 <= p <= 1)
    L = w*m
    return p**L + (1-p)*(1 + sum(p**(j*w) for j in range(1,m)))


def renewal_bounds(w,m,p):
    p = Q(p)
    g = p**(w*m-1)
    require(g >= Q(1,2))
    u = rate(w,m,p)
    x = 1-g
    # Unconditional masses of short runs with each nonzero residue.
    residue = {a:sum((1-p)*p**(s-1) for s in range(a,w*m,w)) for a in range(1,w)}
    H = sum(residue[a]*residue[b] for a in residue for b in residue if a+b<=w)
    # Count the loss exactly for two intervening short runs and bound the tail.
    gap = (1-p)*(g*g*H + x**3*(1+g))
    require(0 <= gap <= (1-p)*x*x)
    return u-gap, u


def brute(q,w,m):
    """Compare the formula with a full census on small alphabets."""
    L = w*m
    moves = [0]*(L+1)
    for s in product(range(q), repeat=L+1):
        x,y = first_run(s[:-1],w), first_run(s[1:],w)
        require(0 <= x < w and 0 <= y < w and x <= y+1)
        moves[sum(a == b for a,b in zip(s,s[1:]))] += int(x != y+1)
    # Check at L+1 distinct points, enough to identify polynomials of degree L.
    for a in range(L+1):
        p = Q(a,L)
        b = (1-p)/(q-1)
        value = sum(c*p**r*b**(L-r) for r,c in enumerate(moves))/q
        require(value == rate(w,m,p))
    return q**(L+1)


def paths(w,m):
    """Every path of up to two short runs, plus selected longer paths."""
    L = w*m
    done = 0
    for runs in [(), *((s,) for s in range(1,L)), *product(range(1,L),repeat=2),
                 (1,1,1), (L-1,1,L-1), (1,)*L]:
        word = 'A'*L + ''.join(('B' if i%2==0 else 'A')*t for i,t in enumerate(runs))
        word += ('A' if len(runs)%2 else 'B')*L
        vals = [first_run(word[i:i+L],w) for i in range(len(word)-L+1)]
        advances = [1+b-a for a,b in zip(vals,vals[1:])]
        paid = sum(k>0 for k in advances)
        lower = (L+sum(runs)+w-1)//w
        expected = m + sum((s+w-1)//w for s in runs)
        require(min(advances)>=0 and sum(advances)==L+sum(runs) and paid==expected)
        require(0 <= paid-lower <= max(0,len(runs)-1))
        if len(runs)==2:
            a,b = (s%w for s in runs)
            require(paid-lower == int(a>0 and b>0 and a+b<=w))
        done += 1
    return done


def crossing(hist):
    # x = 3p/(1-p). Multiply both move probabilities by 4*(x+3)^30.
    delta = list(hist)
    delta[30] -= 4
    for i in range(30):
        delta[i] -= 4*comb(29,i)*3**(30-i)
        if i >= 15:
            delta[i] -= 4*comb(14,i-15)*3**(30-i)
    require(delta[30]==0 and delta[29]==6 and all(x<0 for x in delta[:29]))
    # Divide the polynomial by x^29. It is strictly increasing for x>0.
    scale = 10**15
    def evaluate(k):
        return sum(delta[i]*(3*k)**i*(scale-k)**(29-i) for i in range(30))
    lo,hi = 0,scale
    while hi-lo>1:
        mid = (lo+hi)//2
        if evaluate(mid)<0:
            lo=mid
        else:
            hi=mid
    require(evaluate(lo)<0<evaluate(hi))
    print("Crossing strictly between",f"0.{lo:015d}","and",f"0.{hi:015d}")


def fmt(x):
    with localcontext() as c:
        c.prec=45
        return format(Decimal(x.numerator)/Decimal(x.denominator),'.12f')


if __name__ == '__main__':
    histlib = run_path(str(Path(__file__).with_name('markov.py')))
    hist = histlib['histogram']()
    require(hist[29:] == [30,4])
    crossing(hist)
    print('Small contexts',sum(brute(q,w,m) for q in [2,3,4] for w in range(2,9)
                               for m in range(1,5) if w*m <= 8))
    print('Paths',sum(paths(w,m) for w,m in [(2,1),(3,2),(4,3),(5,4),(15,2),(16,1)]))
    print('p | lower | first run | uniform-optimal sampler | first run minus lower')
    for p in [Q(49,50), Q(99,100), Q(999,1000), Q(9999,10000), Q(1)]:
        lower, upper = renewal_bounds(15,2,p)
        other_lo, other = histlib['bounds'](hist,p)
        lower = max(lower,other_lo)
        require(lower <= min(upper,other))
        if p in [Q(99,100), Q(999,1000), Q(9999,10000)]:
            require(upper < other)
        print(p,*(fmt(x) for x in [lower,upper,other,upper-lower]),sep=' | ')

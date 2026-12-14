"""Exact polynomial comparisons for the small-ratio proof. Standard library."""
from collections import Counter
from functools import lru_cache
from math import comb

# A price is a multiset of (j, ell). Multiply all scaled prices by x^3,
# giving one x^(j-1) z^ell for each pair, including multiplicities.
def cost(five=(), four=(), three=(), two=(), one=(), six=()):
    return Counter((j, ell) for j, entries in enumerate(
        (one, two, three, four, five, six), 1) for ell in entries)


def zeros(n):
    return (0,)*n


P = cost(six=(0,))
Q = cost(zeros(4), zeros(5), zeros(3))
V = cost(zeros(3), (2,1)+zeros(6), (5,4)+zeros(4))
G = cost(zeros(2), (4,3,2,1)+zeros(6), (5,4)+zeros(4))


def floors():
    # E5 = 5 with a positive repeat count.
    yield "five", cost((1,0,0,0,0))

    # E5 = 2. Ten four-run extras and six three-run extras are the
    # accounting baseline. For E4 > 10 we use it only where justified.
    tail = (4,3,2,1)+zeros(6)
    two = zeros(2)
    yield "two-shift", cost((1,0), (4,3,2)+zeros(7), zeros(6))
    yield "two-rise", cost(two, (4,3,3,2)+zeros(6), zeros(6))
    # D plus (z-1)(2z+1), from top 4322 and another 2.
    yield "spare", cost(two, (4,3,2,2,2)+zeros(5), zeros(6))
    yield "ten", cost(two, (4,3,2,2)+zeros(6), (5,)+zeros(5))
    yield "eleven-plus", cost(two, tail+(1,), (5,0))
    yield "eleven-flat", cost(two, tail+(0,), (5,0,0))
    yield "twelve", cost(two, tail+(0,0), (5,))

    # E5 = 3. Each row gives a lower bound for the eight most expensive
    # four-run terms and selected terms at fewer runs. At E4=8, fill
    # the three-run list to length six. At E4>=9 add another four-run term.
    cases = [
        ("three-shift", (2,), (), (), ()),
        ("high", (4,), (), (), ()),
        ("mixed", (3,2), (), (), ()),
        ("triple", (2,2,2), (), (), ()),
        ("double", (2,2), (5,), (), ()),
        ("alone-eight", (2,), (8,), (), ()),
        ("alone-three", (2,), (5,5,5), (), ()),
        ("high-one", (3,1), (5,), (), ()),
        ("seven", (2,1), (7,), (), ()),
        ("paired", (2,1), (5,4), (), ()),
        ("nine", (2,1), (5,), (9,), ()),
        ("fifteen", (2,1), (5,), (), (15,)),
        ("four-ones", (2,1,1,1,1), (5,), (), ()),
        ("six", (2,1,1), (6,), (), ()),
        ("thirteen", (2,1,1), (5,), (), (13,)),
        ("low-seven", (2,1,1,1), (5,), (7,), ()),
        ("low-ten", (2,1,1,1), (5,), (), (10,)),
    ]
    for name, a, b, c, d in cases:
        five = (1,0,0) if name=="three-shift" else zeros(3)
        four = a + zeros(8-len(a))
        yield name+"-8", cost(five, four, b+zeros(6-len(b)), c, d)
        yield name+"-9", cost(five, four+(0,), b, c, d)
    yield "three-ones", cost(zeros(3), (2,1,1,1)+zeros(6), (5,))


@lru_cache(None)
def basis(lo, hi, den, degree, i):
    """Coefficients of (lo+hi*t)^i (den+den*t)^(degree-i)."""
    a = [0]*(degree+1)
    for j in range(i+1):
        v = comb(i,j)*lo**(i-j)*hi**j*den**(degree-i)
        for k in range(degree-i+1):
            a[j+k] += v*comb(degree-i,k)
    return tuple(a)


def difference(left, right):
    diff = left.copy()
    diff.subtract(right)
    return [(j-1,ell,n) for (j,ell),n in diff.items() if n]


def proves(poly, X, Z):
    if not poly:
        return True
    m = max(i for i,j,n in poly)
    k = max(j for i,j,n in poly)
    a = [[0]*(k+1) for _ in range(m+1)]
    for i,j,n in poly:
        xs = basis(*X,m,i)
        zs = basis(*Z,k,j)
        for u,x in enumerate(xs):
            v = n*x
            row = a[u]
            for w,h in enumerate(zs):
                row[w] += v*h
    return all(min(row)>=0 for row in a)


def halves(interval):
    a,b,d = interval
    return (2*a,a+b,2*d), (a+b,2*b,2*d)


def cover(polys, X=(9,228,2), Z=(1,3,1), level=0):
    # Closed rectangle [9/2,114] x [1,3]. A different comparison may
    # certify each piece. Never accept a piece based on sampling.
    if any(proves(d,X,Z) for d in polys):
        return 1, level
    if level>=52:
        raise ArithmeticError((X,Z))
    if level%2==0:
        parts = [(x,Z) for x in halves(X)]
    else:
        parts = [(X,z) for z in halves(Z)]
    a,b = (cover(polys,x,z,level+1) for x,z in parts)
    return a[0]+b[0], max(a[1],b[1])


def check():
    answers = {}
    for name, lower in floors():
        if name in answers:
            raise ValueError("duplicate name")
        try:
            answers[name] = cover([difference(lower,t) for t in (G,V,Q,P)])
        except ArithmeticError as ex:
            X,Z = ex.args[0]
            print("Failed",name, X,Z,X[0]/X[2],Z[0]/Z[2])
            raise
        print(name, *answers[name])
    print("Proved",len(answers),"bounds on",sum(v[0] for v in answers.values()),
          "closed rectangles. Largest subdivision depth",max(v[1] for v in answers.values()))


if __name__=="__main__":
    check()

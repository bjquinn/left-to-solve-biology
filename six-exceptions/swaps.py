"""Exact examples for the swap inequalities and priority totals."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path


def phi(x):
    return min(x**7,x**6,4*x**5+5*x**4+3*x**3)


def term(a,c,L):
    return (a*L)**17*phi(F(c,a*L**2))


def case(t,c,L):
    X, Y, u = (t+c)/L**2, c/L**2, 1+c/L
    wanted = phi(X)-phi(Y)
    assert wanted>=0
    if t<=u:
        assert t**17*(phi((1+c)/(t*L**2))-phi(c/(t*L**2))) >= wanted
        return 'first'
    if X<=F(1,2):
        assert all(X**j-Y**j>=wanted for j in range(1,8))
        return 'small'
    R = t*(1+c)/(t+c)
    left = u**17*phi(R*X/u**2)/(1+c)
    right = (u*R)**3*phi(X)/(1+c)
    assert left >= right >= phi(X) >= wanted
    if u**3>=1+c:
        return 'large, direct'
    assert L>3 and t>L**2/4>max(2,c)
    return 'large, small tail' if c<=2 else 'large, big tail'


def grid():
    # Boundary points and rational points around each branch.
    ls = [1,F(101,100),F(5,4),F(3,2),2,3,F(31,10),4,5,7,12,40]
    cs = [0,1,F(3,2),2,3,4,5,6,10,13,21,35,80,150,300,900]
    count = Counter()
    for L,c in product(map(F,ls),map(F,cs)):
        ts = {F(1),F(11,10),F(3,2),F(2),F(8),F(25),F(60),F(1000)}
        for p in [1+c/L,L**2/2-c,L**2-c,L**2*F(5096552,1000000)-c]:
            for dt in [F(-1,1000000),F(0),F(1,1000000)]:
                if p+dt>=1:
                    ts.add(p+dt)
        for t in ts:
            count[case(t,c,L)] += 1
    assert len(count)==5
    print('Swap inequality cases', sorted(count.items()))


def defects():
    paths = ('18725.bin','19093.bin','21141.bin','../threshold-16/offsets.bin')
    keep = []
    for file in paths:
        T = (Path(__file__).resolve().parent/file).read_bytes()
        extra = []
        for u in range(1,131071):
            x = u
            cost = 0
            while x>=u:
                a,d = T[x>>1],T[x%65536]
                assert a<=d+1
                cost += a<=d
                x = 2*(x%65536)+x//65536
                if x==u:
                    assert cost>=2
                    extra += [u]*(cost-2)
                    break
        keep.append(extra)
        keep.append([131071-x for x in extra])
    return keep


@lru_cache(None)
def mass(mask,anchor,tail,L):
    # Evaluate each run over the actual remaining alphabet. A zero at
    # each end fixes the boundary. A run of ones is separated from the next.
    s = f"{mask:017b}"
    pos = s.index("0")
    s = s[pos:] + s[:pos]
    weight = anchor**s.count("0")
    last = False
    for h in range(17):
        if s[h]=='0':
            if s[h-1]=='0':
                weight *= L
            last = False
        else:
            if not last:
                v = list(tail)
            else:
                v = [a*(sum(v)+(L-1)*b) for a,b in zip(tail,v)]
            if s[(h+1)%17]=='0':
                weight *= sum(v)
            last = True
    return weight


def orders():
    # Allow each layer any of eight binary tables, even those whose boundary
    # values may prevent joining layers. The relaxation still cannot improve
    # on the sorted construction.
    choices = defects()
    for letters in [(1,2,3),(1,3,8,21),(1,9,10,31),(1,2,3,4,5)]:
        for L in [1,2,3,9]:
            expected = sum(term(a,sum(letters[i+1:]),L) for i,a in enumerate(letters))
            def value(seq):
                total = 0
                for i,p in enumerate(seq[:-1]):
                    rest = tuple(sorted(seq[i+1:]))
                    costs = [sum(mass(x,p,rest,L) for x in table) for table in choices]
                    total += min(costs)
                    if p<=min(rest):
                        assert min(costs)==term(p,sum(rest),L)
                return total
            assert min(map(value,permutations(letters))) == value(letters) == expected
        print("All orders checked with eight table choices per layer", letters)
    print("All swap and layer tests passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    grid()
    orders()

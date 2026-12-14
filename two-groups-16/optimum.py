"""Optimal priority order and width-16 forward selector on a finite alphabet.

Two groups. Edges within a group have weight 1. Across groups, use b from
left to right and c in reverse. The one-letter interface puts that letter
in a group by itself.
Use Python 3.10+ and exact inputs such as Fraction(1,3) or "1/3".
"""
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
FILES = {"A": "six-exceptions/21141.bin", "P": "six-exceptions/18725.bin",
         "Q": "threshold-16/offsets.bin", "U": "alternation-16/runs.bin"}


class GroupResult(NamedTuple):
    probability: F
    mass: F
    baseline: F
    excess: F


class Result(NamedTuple):
    probability: F
    mass: F
    baseline: F
    excess: F
    ranks: range  # Every optimal one-based rank for the special letter.


def product(b,c):
    b,c = F(b),F(c)
    if min(b,c)<=0:
        raise ValueError("both weights must be positive")
    return b*c


def qcost(x):
    return 4*x**5+5*x**4+3*x**3


def layer(x, binary=False):
    """Return the excess and one table. Use binary=True on the last pair."""
    x = F(x)
    if x<=0:
        raise ValueError("layer weight must be positive")
    if x<=1:
        return x**7, "A"
    high = (2*x**5+10*x**4+6*x**3,"U") if binary else (qcost(x),"Q")
    return min((x**6,"P"),high)


def progression(count,start,step=1):
    """Sum Phi(start+k*step), k=0,...,count-1. Here start>0 and step>=1."""
    if count<0 or start<=0 or step<1:
        raise ValueError("invalid progression")
    s = sum((layer(start+k*step)[0] for k in range(min(count,6))),F(0))
    if count<=6:
        return s
    # Remaining arguments exceed 6, so the costs are polynomial of degree five.
    row = [qcost(start+k*step) for k in range(6,12)]
    for j in range(1,7):
        s += comb(count-6,j)*row[0]
        row = [b-a for a,b in zip(row,row[1:])]
    return s


def group_optimum(left_size,right_size,b,c):
    """Minimum over all orders and forward priority rules. Sizes are positive."""
    if any(type(v) is not int or v<1 for v in (left_size,right_size)):
        raise ValueError("expected two positive integer group sizes")
    m,n = sorted((left_size,right_size))
    y = product(b,c)
    p,z = F(2),F(m+n)
    for _ in range(2,18):
        p,z = z,(m+n)*z-m*n*(1-y)*p
    baseline = m+n+2*(z-m-n)/17
    if y<=1:
        excess = progression(m,n*y)+progression(n-1,1)
    else:
        excess = (progression(n-m,m*(1+y)) + progression(m-1,1+2*y,1+y)
                  + progression(m-1,1+y,1+y) + layer(y,True)[0])
    return GroupResult((baseline+excess)/z,z,baseline,excess)


def optimum(size,b,c):
    """One distinguished letter. The result includes every optimal rank."""
    if type(size) is not int or size<2:
        raise ValueError("need at least two letters")
    y = product(b,c)
    ranks = (range(1,size+1) if y==1 or size==2 else
             range(1,2) if y<1 else range(size-1,size+1))
    return Result(*group_optimum(1,size-1,b,c),ranks)


@lru_cache(maxsize=4)
def table(name):
    t = (HERE.parent/FILES[name]).read_bytes()
    if len(t)!=65536 or max(t)>15:
        raise ValueError("invalid table")
    return t


def group_selector(left,right,b,c,order=None):
    """Return one optimal order and a choice function. Accept any optimal order."""
    groups = tuple(left),tuple(right)
    letters = groups[0]+groups[1]
    q = len(letters)
    if not all(groups) or len(set(letters))!=q:
        raise ValueError("expected two nonempty groups with distinct letters")
    y = product(b,c)
    side = {a:i for i,g in enumerate(groups) for a in g}
    if order is not None:
        order = tuple(order)
        if len(order)!=q or set(order)!=set(letters):
            raise ValueError("expected a permutation")
    counts = list(map(len,groups))
    chosen = []
    rules = []
    for i in range(q):
        permitted = [j for j in (0,1) if counts[j]>0]
        if len(permitted)==2 and counts[0]!=counts[1] and y!=1:
            smaller = int(counts[0]>counts[1])
            permitted = [smaller if y<1 else 1-smaller]
        if order is None:
            j = permitted[0]
            a = groups[j][len(groups[j])-counts[j]]
        else:
            a = order[i]
            j = side[a]
            if j not in permitted:
                raise ValueError("order is not optimal for these weights")
        chosen.append(a)
        counts[j]-=1
        if i<q-1:
            x = counts[j]+counts[1-j]*y
            rules.append(table(layer(x,i==q-2)[1]))
    index = {a:i for i,a in enumerate(chosen)}

    def choose(window):
        w = tuple(window)
        if len(w)!=16 or not all(ch in index for ch in w):
            raise ValueError("expected 16 letters of the alphabet")
        i = min(q-2,min(index[ch] for ch in w))
        mask = 0
        for ch in w:
            mask = 2*mask+int(ch!=chosen[i])
        return rules[i][mask]
    return tuple(chosen),choose


def selector(alphabet, special, b, c, rank=None):
    """Return an optimal order and a function mapping a 16-letter window to an offset.

    Optional rank is one-based. Accept every minimizing rank. Keep the given
    relative order of the remaining symbols, which must be distinct and hashable.
    """
    symbols = tuple(alphabet)
    q = len(symbols)
    if len(set(symbols))!=q or special not in symbols:
        raise ValueError("expected distinct letters including the special one")
    ranks = optimum(q,b,c).ranks
    if rank is None:
        rank = ranks.start
    if type(rank) is not int or rank not in ranks:
        raise ValueError("rank must be optimal for these weights")
    rest = tuple(a for a in symbols if a!=special)
    order = rest[:rank-1]+(special,)+rest[rank-1:]
    return group_selector((special,),rest,b,c,order)


if __name__=="__main__":
    for size in (2,3,4,8,100,10**6):
        for y in (F(1,4),F(1),F(2),F(40,3)):
            r = optimum(size,1,y)
            print(f"letters={size} bc={y} optimal ranks={r.ranks} excess={r.excess}")
    print("Two pairs",group_optimum(2,2,1,2))
    order,choose = selector("ACGT","A",1,2)
    print("Order",order,"offset",choose("ACGTACGTACGTACGT"))

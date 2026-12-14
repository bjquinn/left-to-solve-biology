"""Optimal ordering of any finite partition. Python 3.10+, standard library."""
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
binary = run_path(str(ROOT/"two-groups-16"/"optimum.py"))
layer, table = binary["layer"], binary["table"]


class Result(NamedTuple):
    probability: F
    mass: F
    baseline: F
    excess: F
    order: tuple  # group indices, one per letter in priority order
    rules: str    # binary table names, one per nontrivial stage


def mass(sizes,h):
    """Trace of the transfer matrix to the 17th power, one row at a time."""
    z = 0
    for i in range(len(sizes)):
        row = [0]*len(sizes)
        row[i] = 1
        for _ in range(17):
            total = sum(row)
            row = [n*(v+h*(total-v)) for n,v in zip(sizes,row)]
        z += row[i]
    return z


def optimum(sizes,h,order=None):
    """Minimum over all priority orders. Accept and check any minimizing order.

    sizes lists the group sizes. h is the weight of an edge between
    different groups, in either direction. Within-group edge weight is 1.
    order, if given, is a sequence of group indices starting at zero.
    """
    sizes = tuple(sizes)
    h = F(h)
    if h<=0 or not sizes or any(type(k) is not int or k<=0 for k in sizes):
        raise ValueError("positive group sizes and crossing weight required")
    q = sum(sizes)
    if q<2:
        raise ValueError("at least two letters required")
    if order is not None:
        order = tuple(order)
        if len(order)!=q:
            raise ValueError("wrong order length")
    remaining = list(sizes)
    plan = []
    names = []
    excess = F(0)
    for t in range(q):
        active = [i for i,k in enumerate(remaining) if k]
        if h!=1:
            best = (min if h<1 else max)(remaining[i] for i in active)
            active = [i for i in active if remaining[i]==best]
        g = active[0] if order is None else order[t]
        if type(g) is not int or g not in active:
            raise ValueError("order must be feasible and optimal")
        plan.append(g)
        remaining[g] -= 1
        if t==q-1:
            break
        k = remaining[g]
        x = k+(q-1-t-k)*h**2
        cost,name = layer(x,t==q-2)
        names.append(name)
        excess += cost
    z = mass(sizes,h)
    base = q+2*(z-q)/17
    return Result((base+excess)/z,z,base,excess,tuple(plan),"".join(names))


def selector(groups,h,order=None):
    """Return a minimizing order and a forward function on 16-letter windows.

    Optional order is a permutation of the symbols, not group indices.
    """
    groups = tuple(tuple(g) for g in groups)
    group_of = {a:i for i,g in enumerate(groups) for a in g}
    sizes = tuple(map(len,groups))
    q = sum(sizes)
    if q!=len(group_of):
        raise ValueError("letters must be distinct")
    if order is not None:
        order = tuple(order)
        if len(order)!=q or set(order)!=set(group_of):
            raise ValueError("expected a permutation of the letters")
    plan = optimum(sizes,h,None if order is None else [group_of[a] for a in order])
    if order is None:
        iters = list(map(iter,groups))
        order = tuple(next(iters[k]) for k in plan.order)
    lookup = {a:i for i,a in enumerate(order)}
    tables = tuple(table(s) for s in plan.rules)

    def choose(window):
        w = tuple(window)
        if len(w)!=16 or any(a not in lookup for a in w):
            raise ValueError("expected 16 letters from the alphabet")
        i = min(q-2,min(lookup[a] for a in w))
        mask = 0
        for a in w:
            mask = (mask<<1)+int(a!=order[i])
        return tables[i][mask]
    return order,choose


if __name__=="__main__":
    for h in ("1/2",1,2,5):
        r = optimum([2,1,1],h)
        order,_ = selector(["AC","G","T"],h)
        print("h",h,"order","".join(order),"tables",r.rules,"excess",r.excess,"p",r.probability)

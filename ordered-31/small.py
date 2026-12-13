"""Exact finite search on all change-position rules at width 3, sample length 4."""
from itertools import product
from math import comb
from fractions import Fraction as Q
from collections import Counter


def require(b):
    if not b:
        raise ValueError('check failed')


def extend(w):
    """Generate coefficients and all feasible tables with the leading optimal costs."""
    L=2*w
    n=1<<(L-1)
    mask=n-1
    T=[-1]*n
    T[0]=0
    for i in range(1,L):
        T[1<<(L-1-i)]=i%w
    # For k ones among the L bits, a path starts at a trailing 1 entering.
    # Group by the distances between successive ones. All unseen inner states
    # have k ones and belong to exactly one path.
    paths={k:[] for k in range(2,L+1)}
    for x in range(3,1<<L,2):
        k=x.bit_count()
        shift=L-x.bit_length()
        path=[x>>1]+[(x<<i)&mask for i in range(shift+1)]
        paths[k].append(path)
    expect=set(range(n))
    for k,P in paths.items():
        interior=[v for path in P for v in path[1:-1]]
        require(len(interior)==len(set(interior))==comb(L-1,k))
        require(set(interior)=={v for v in expect if v.bit_count()==k})
    def layer(k,costs):
        if k>L:
            yield costs,tuple(T)
            return
        P=paths[k]
        # The ceiling bound fixes the least possible contribution on this path.
        choices=[]
        for path in P:
            start,end=T[path[0]],T[path[-1]]
            D=len(path)-1+end-start
            if D<0:
                return
            options=[]
            for trial in product(range(w),repeat=len(path)-2):
                seq=(start,)+trial+(end,)
                jumps=[1+b-a for a,b in zip(seq,seq[1:])]
                if min(jumps)>=0:
                    options.append((sum(x!=0 for x in jumps),trial))
            if not options:
                return
            choices.append(options)
        if k<=3:
            target=3*w-2 if k==2 else 2*(w-1)**2
            # The first coefficients are optimal by the general theorem.
            if sum(min(v[0] for v in opts) for opts in choices)>target:
                return
        for pick in product(*choices):
            cost=sum(n for n,x in pick)
            if k<=3 and cost!=target:
                continue
            for path,(_,vals) in zip(P,pick):
                for i,v in zip(path[1:-1],vals):
                    T[i]=v
            yield from layer(k+1,costs+(cost,))
    yield from layer(2,(1,2))


def check(w,table):
    n=len(table)
    out=[0]*(2*w+1)
    for u in range(2*n):
        x=table[u>>1]
        y=table[u&(n-1)]
        require(0<=x<w and x<=1+y)
        out[u.bit_count()]+=int(x!=1+y)
    return tuple(out)


if __name__=='__main__':
    w=3
    seen=Counter()
    best=None
    for coeff,table in extend(w):
        require(check(w,table)==coeff)
        seen[coeff]+=1
        if best is None or (coeff,table)<best:
            best=coeff,table
    print('Feasible completions, oriented constant offset 0',sum(seen.values()))
    print('Coefficient vectors',len(seen))
    print('Best vector',*best[0])
    print('One table',''.join(map(str,best[1])))
    # Every earlier departure from the best vector costs at least one.
    # The universal ceiling lower bound controls all later savings.
    coeff=best[0]
    require(coeff==(1,2,7,8,7,3,1))
    z=Q(1,5)
    for i in range(1,2*w+1):
        bound=1+sum(min(0,(comb(2*w,j)+w-1)//w-coeff[j])*z**(j-i)
                    for j in range(i+1,2*w+1))
        require(bound>0)
        print('Margin for first difference at',i,bound)
    print('Minimum confirmed for 5/6 <= p <= 1')

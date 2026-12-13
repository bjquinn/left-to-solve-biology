"""Independent charge count, checks of all modes and full search on four letters."""
from collections import Counter
from itertools import product, combinations
from math import comb
from pathlib import Path
from runpy import run_path

rules=run_path(str(Path(__file__).with_name('scan.py')))
require=rules['require']


def full_cut(q):
    triples=sorted(''.join(map(str,v)) for v in rules['labels'](q,2))
    edges=[(i,j) for i,x in enumerate(triples) for j,y in enumerate(triples) if x[1:]==y[:2]]
    require(len(edges)==q*(q-1)**3)
    # Retain multiplicities when ignoring direction, including both edges on 2-cycles.
    neighbors=[[] for x in triples]
    for i,j in edges:
        neighbors[i].append(j)
        neighbors[j].append(i)
    initial=[rules['high'](tuple(map(int,x)),q) for x in triples]
    limit=sum(initial[i]==initial[j] for i,j in edges)
    color=[-1]*len(triples)
    color[0]=0  # global color complementation
    nodes=0
    def visit(misses):
        nonlocal nodes
        nodes+=1
        # misses counts edges with both ends assigned the same color.
        bound=misses
        best=-1
        for i,a in enumerate(color):
            if a!=-1:
                continue
            u=v=0
            for j in neighbors[i]:
                u+=color[j]==0
                v+=color[j]==1
            bound+=min(u,v)
            if bound>=limit:
                return
            quality=10*abs(u-v)+u+v
            if quality>best:
                best=quality
                choice=i,u,v
        if best<0:
            require(misses>=limit)
            return
        i,u,v=choice
        for c in (0,1):
            color[i]=c
            visit(misses+(u,v)[c])
        color[i]=-1
    visit(0)
    require(2*rules['turns'](q)*len(edges)==len(edges)-limit)
    print('Triples/edges/minimum uncut/search nodes',len(triples),len(edges),limit,nodes)


def offset(w,modes,P):
    # Start at the first window before the third switch enters.
    # Stay at an absolute position until the window passes it. Then jump
    # the full width, capped by the last absolute position on this path.
    def ends(flag,x,y):
        if not flag:
            return x%w-int(x<w and y<x+w)
        return (x if x>=w and y==x+1 else y)%w
    if len(P)<2:
        return P[0]%w if P else 0
    if len(P)==2:
        return ends(modes[0],*P)
    a,b,c=P[:3]
    delay=2*w-c
    first=a+delay
    start=ends(modes[0],first,b+delay)
    goal=first+ends(modes[1],b-a,c-a)
    require(start<=goal)
    pos=start
    while pos<delay:
        pos=min(pos+w,goal)
    return pos-delay


def audit(w):
    # Arbitrary modes, without assuming that a given coloring realizes them.
    L=2*w
    count=0
    for h in range(5):
        for S in combinations(range(1,L+1),h):
            for flags in product([0,1],repeat=max(h-1,0)):
                a=offset(w,flags,[i for i in S if i<L])
                b=offset(w,flags[int(1 in S):],[i-1 for i in S if i>1])
                require(0<=a<w and 0<=b<w and a<=b+1)
                require(a==rules['pick'](w,[i for i in S if i<L],flags))
                count+=1
    return count


def independent(w,q):
    # Read a binary sequence of switch indicators, storing only the first
    # three indices for each window separately. Weight by the exact number
    # of possible run labels. The height of the full tree is just 2w.
    L=2*w
    states=Counter({((),(),0):1})
    for i in range(1,L+1):
        new=Counter()
        for (P,S,k),n in states.items():
            new[P,S,k]+=n
            A=P+(i,) if i<L and len(P)<3 else P
            B=S+(i-1,) if i>1 and len(S)<3 else S
            new[A,B,k+1]+=n
        states=new
    patterns=[]
    for h in range(5):
        bins=Counter()
        for x in product(range(q),repeat=h+1):
            if any(i==j for i,j in zip(x,x[1:])):
                continue
            # Alternative description of the four-letter classifier.
            flags=[]
            for a,b,c in zip(x,x[1:],x[2:]):
                if q==2:
                    flags.append(a==0)
                else:
                    flags.append(b==0 or (a!=0 and b>=2 and c!=0 and (a,b,c)!=(3,2,3)))
            bins[tuple(flags)]+=1
        require(bins==rules['weights'](q,h))
        patterns.append(bins)
    seen=[0]*(L+1)
    cost=[0]*(L+1)
    for (P,S,k),n in states.items():
        for flags,m in patterns[min(k,4)].items():
            x=offset(w,flags,P)
            y=offset(w,flags[int(P[:1]==(1,)):],S)
            require(x<=1+y)
            weight=n*m*(q-1)**max(k-4,0)
            seen[k]+=weight
            cost[k]+=weight*(x<=y)
    require(seen==[comb(L,k)*q*(q-1)**k for k in range(L+1)])
    require(all(v==a*q*(q-1)**i for i,(v,a) in enumerate(zip(cost,rules['coefficients'](w,q)))))
    print('Counted',sum(seen),'contexts for',q,'letters')
    print(*cost)


def tiny(w,q):
    n=0
    totals=[0]*(2*w+1)
    for x in product(range(q),repeat=2*w+1):
        a=rules['scan'](x[:-1],q)
        b=rules['scan'](x[1:],q)
        require(0<=a<w and 0<=b<w and a<=1+b)
        totals[sum(i!=j for i,j in zip(x,x[1:]))]+=a<=b
        n+=1
    C=rules['coefficients'](w,q)
    require(totals==[v*q*(q-1)**i for i,v in enumerate(C)])
    return n


if __name__=='__main__':
    full_cut(4)
    print('Arbitrary mode checks',sum(audit(w) for w in range(2,17)))
    print('Direct tests',sum(tiny(w,q) for q in [2,3,4] for w in range(2,9) if q**(2*w+1)<300000))
    independent(15,2)
    independent(15,4)

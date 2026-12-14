"""Check the circular-list path masses using only Python 3.10+."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from itertools import product


def turns(w):
    for j in range(len(w)):
        yield w[j:]+w[:j]


def key(w):
    if len(w)==4:
        return tuple(sorted(w))
    if len(w)==5 and len(set(w))==3 and max(map(w.count,w))==2:
        i = next(i for i,v in enumerate(w) if w.count(v)==1)
        if w[i-1]!=w[(i+1)%5]:
            # This tuple cannot itself be a linear spelling.
            return (-1,w[i])
    return min(turns(w))


def classes(b,r):
    out = defaultdict(list)
    for w in product(range(b),repeat=r):
        if len(set(w))==b:
            out[key(w)].append(w)
    return out


def drop(w,i):
    return key(w[:i]+w[i+1:])


def distribute(W,V):
    """Integral flow. A row has at most half its mass on single deletions."""
    start,end = "start","end"
    neighbors = defaultdict(list)
    cap = Counter()
    def edge(a,b,n):
        assert (a,b) not in cap and (b,a) not in cap
        neighbors[a].append(b)
        neighbors[b].append(a)
        cap[a,b] = n
    for w,spellings in W.items():
        edge(start,w,len(spellings))
        gate = ("single",w)
        edge(w,gate,len(spellings)//2)
        seen = Counter(drop(w,i) for i,c in enumerate(w) if w.count(c)>1)
        for v,t in seen.items():
            edge(w if t>=2 else gate,v,len(spellings))
    for v,spellings in V.items():
        edge(v,end,18*len(spellings)//5)
    while True:
        pred = {start:None}
        queue = deque([start])
        while queue and end not in pred:
            x = queue.popleft()
            for y in neighbors[x]:
                if cap[x,y] and y not in pred:
                    pred[y] = x
                    queue.append(y)
        if end not in pred:
            break
        path = []
        y = end
        while y!=start:
            path.append((pred[y],y))
            y = pred[y]
        delta = min(cap[e] for e in path)
        for x,y in path:
            cap[x,y]-=delta
            cap[y,x]+=delta
    return {(w,v):n for w in W for v in V
            if (n:=cap[v,w]+cap[v,("single",w)])}


def downward(b):
    C = {r:classes(b,r) for r in range(3,7)}
    print("Other letters",b,"classes at lengths 3 to 6",*[len(C[i]) for i in C])
    total = {2:62,3:540}[b]
    flow = distribute(C[6],C[5])
    # Check the flow independently of the path finder.
    mass = Counter()
    for w,spellings in C[6].items():
        sent = singles = 0
        for v in C[5]:
            amount = flow.get((w,v),0)
            if amount:
                witnesses = sum(drop(u,0)==v for u in spellings)
                assert amount>0 and witnesses
                sent+=amount
                mass[v]+=amount
                if 6*witnesses==len(spellings):
                    singles+=amount
                else:
                    assert 3*witnesses>=len(spellings)
        assert sent==len(spellings) and 2*singles<=sent
    assert sum(mass.values())==total
    print("Mass at six",total,"positive edges to five",len(flow))
    for r in (5,4):
        nxt = Counter()
        for v,spellings in C[r].items():
            m = mass[v]
            n = len(spellings)
            assert m*{5:25,4:6}[r]<=90*n
            # Count adjacent equal deletions at a fixed pair of slots.
            pairs = Counter(drop(w,0) for w in spellings if w[0]==w[1])
            if r==5 and b==2:
                majority = max(set(v),key=v.count)
                pairs = Counter({d:t for d,t in pairs.items()
                                 if d.count(majority)==v.count(majority)-1})
            assert pairs
            for d,t in pairs.items():
                assert d in C[r-1]
                x = F(m,len(pairs))
                nxt[d]+=x
                assert x*{5:4,4:1}[r]<=90*t
                hits = sum(drop(w,0)==d for w in spellings)
                assert m*{5:9,4:1}[r]<=90*hits
        assert sum(nxt.values())==total
        print("Length",r,"max mass per spelling",max(F(mass[v],len(V)) for v,V in C[r].items()))
        mass = nxt
    for v,V in C[3].items():
        assert mass[v]<=90*len(V)
    print("Mass at three",*[str(mass[v]) for v in C[3]])


def upward(b):
    # Store the total mass of each class, keyed by its least rotation.
    # Duplicate at a uniformly chosen index and rotate uniformly.
    mass = Counter()
    for w in product(range(b),repeat=6):
        if len(set(w))==b:
            mass[min(turns(w))]+=1
    total = {2:62,3:540}[b]
    for k in range(6,12):
        nxt = Counter()
        for u,m in mass.items():
            for j in range(k):
                w = u[:j]+u[j:j+1]+u[j:]
                nxt[min(turns(w))]+=F(m,k)
        assert sum(nxt.values())==total
        # Check one fixed site. Each incoming class is realized with exactly
        # its prescribed mass by putting the duplicated pair at slots 0,1.
        fixed = Counter()
        for u,m in mass.items():
            spellings = set(turns(u))
            weight = F(m,len(spellings))
            assert weight<=1
            for v in spellings:
                out = v[:1]+v
                assert out[1:]==out[:1]+out[2:]==v
                fixed[min(turns(out))]+=weight
        assert fixed==nxt
        largest=max(F(m,len(set(turns(w)))) for w,m in nxt.items())
        assert largest<=1
        assert all(sum(a!=b for a,b in zip(w,w[1:]+w[:1]))<=6 for w in nxt)
        print(b,"letters",k+1,"slots","classes",len(nxt),"max mass per spelling",largest)
        mass = nxt


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for b in (2,3):
        downward(b)
        upward(b)
    print("All mass and fixed-site checks passed.")

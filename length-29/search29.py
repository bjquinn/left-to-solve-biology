"""Width sweep of the marked two-letter part only. Requires python-sat."""
from pathlib import Path
import sys
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc
import json
from itertools import combinations
N=25
W=12
def paths(n):
    yield ()
    for j in range(3,n+1,2):
        for rest in paths(n-j):yield (j,)+rest
def circles():
    for d in paths(N):
        if sum(d)==N and len(d)>=3 and all(d<=d[i:]+d[:i] for i in range(len(d))):
            yield d


def lists(t):
    yield [t]
    for i in range(t+3,N-1,2):
        for rest in lists(i):
            yield [t]+rest

def higher():
    # m is length of the special token, T starts at m
    for m in range(2,N-2):
        for start in range(m+1,N-1,2):
            for J in lists(start):
                Z=set(range(m,start-1,2))
                for a,b in zip(J,J[1:]):
                    Z.update(range(a,b-1,2))
                Z.add(J[-1])
                X=Z|({0} if m==2 else set())
                ends=[int((W+2) in Z)] if (W+2)<J[-1]+2 or (W+2)<m else [0,1]
                # special word longer or greater
                for end in ends:
                    for T in ([2,3] if m>2 else [2]):
                        for extra in ([0,1] if T==3 and (N-J[-1])%2 and N-J[-1]>=3 else [0]):
                            if extra and end!=int((W+2) in Z or (W+2) in range(J[-1],N-1,2)):continue
                            Y=X|({(W+2)} if end else set())
                            yield 2,[0]+[(J+([N] if h==2 and extra else []),h,Y,m) for h in range(T)]+[W-T+end]
                if m!=2:continue
                for L,prepend in [(2,False),(2,True),(3,True)]:
                    if J[-1]+2+max(L,2)>N:continue
                    for end in ends:
                        yield 2,[L]+[(([0] if prepend and h< -1 else [])+J,h,X|({N-2} if not prepend else set()),m) for h in range(-L,2)]+[W-2+end]

def same():
    for d in circles():

        pos=[sum(d[:j]) for j in range(len(d))]
        u=''.join('01'*(x//2)+'0' for x in d)
        Z=[i for i in range(N) if u[(i+1)%N]=='1']
        rows=[]
        for h in range(N):
            J=sorted((i-h-1)%N+h+1 for i in pos if (h-i)%N not in [N-1,0,1])
            rows.append((J,h,set(Z),0))
        p=(u+u).index(u,1)
        yield N//p*((p+W-1)//W),rows+[rows[0]]

def cases(gen):
    for cost,items in gen():
        if gen is same:
            yield cost,[item+(int((item[1]-2)%N in item[2]),) for item in items]
        else:
            L=items[0]
            if L==3:bits=[0,1,0,0]
            elif L==2:bits=[0,int(items[1][0][0]!=0),0]
            else:bits=[0,1][:len(items)-3]
            r=N-items[1][0][-1]-2-L
            for leading in ([1] if r==0 else [0] if r==1 else [0,1]):
                if leading and L==0 and len(items)==5 and items[-2][0][-1]==N:continue
                yield cost,[items[0]]+[it+(b,) for it,b in zip(items[1:-1],[leading]+bits)]+[items[-1]]

def go(mode):
    p=IDPool()
    one=p.id()
    with Solver(name='cadical195') as s:
        add=s.add_clause
        add([one])
        def lab(key,i):
            if i<=0:return one
            if i>=W:return -one
            if type(key)==int:return one if key>=i else -one
            return p.id((key,i))
        keys=set()
        def project(item):
            if type(item)==int:return item
            J,h,Z,m,final=item
            U=tuple(t-h-1 for t in J)
            if len(U)==1:
                return U[0]%W+int(U[0]>=W and (J[0]-(W-1))%N in Z)
            extra=[]
            if mode>=1:extra.append(sum(1<<i for i,x in enumerate(U) if x>=W and (J[i]-(W-1))%N in Z))
            if mode>=2:extra.append(max(m-h-1,0) if m and h>=0 else int((h%N) in Z or h==-3))
            key=(final,)+tuple(extra)+U
            if key not in keys:
                for i in range(1,W-1):add([-lab(key,i+1),lab(key,i)])
                keys.add(key)
            return key
        cache={}
        def edge(x,y):
            if (x,y) in cache:return cache[x,y]
            c=p.id()
            add([c,lab(x,1)])
            add([c,-lab(y,W-1)])
            for j in range(1,W):
                add([-lab(x,j+1),lab(y,j)])
                add([c,lab(x,j+1),-lab(y,j)])
            cache[x,y]=c
            return c
        seen=set()
        for gen in [same,higher]:
            for count,items in cases(gen):
                rows=tuple(project(it) for it in items)
                if rows in seen:continue
                seen.add(rows)
                paid=[edge(x,y) for x,y in zip(rows,rows[1:])]
                if len(paid)>7:
                    for cl in CardEnc.atmost(paid,bound=count,vpool=p).clauses:add(cl)
                else:
                    for l in combinations(paid,count+1):add([-x for x in l])
            print(mode,gen.__name__,len(keys),len(seen),p.top,flush=True)
            s.conf_budget(100000)
            ok=s.solve_limited()
            if not ok:print("UNSAT" if ok is False else "budget exhausted",flush=True);return
        model=set(s.get_model())
        table={','.join(map(str,key)):sum(lab(key,i) in model for i in range(1,W)) for key in keys}
        print("sat",mode,len(table))
        for gen in [same,higher]:
            for count,items in cases(gen):
                row=[project(it) for it in items]
                vals=[x if type(x)==int else table[','.join(map(str,x))] for x in row]
                jumps=[b+1-a for a,b in zip(vals,vals[1:])]
                if min(jumps)<0 or sum(j>0 for j in jumps)!=count:raise ValueError((row,vals,count))
        print("all generated paths checked",flush=True)
        with open("direct29.json","w") as f:json.dump(table,f,sort_keys=True)
        return table
if __name__=='__main__':
    for W in range(14,15):
        N=2*W+1
        print("W",W,flush=True)
        go(2)

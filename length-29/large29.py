"""Width sweep of the marked two-letter part only. Requires python-sat."""
from pathlib import Path
import sys
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc
import json
from itertools import combinations
N=29
W=14
def runs(rem):
    yield ()
    for i in (2,3,4):
        if i<=rem:
            for a in runs(rem-i):yield (i,)+a
def same():
    for d in runs(N):
        if sum(d)!=N or d.count(4)<2 or d[0]!=4:continue
        if any(d[i:]+d[:i]>d for i in range(len(d))):continue
        t=0;Z=set();J=[]
        for a in d:
            t+=a;Z.add(t-2)
            if a==4:J.append(t-2)
        rows=[]
        for h in range(N):
            I=sorted((j-h-1)%N+h+1 for j in J if (h-j)%N not in [N-2,N-1,0,1])
            rows.append((I,h,Z,0,int((h-2)%N in Z)))
        yield 3,rows+[rows[0]]
def higher():
    for m in range(2,N-3):
        for d in runs(N-m):
            r=N-m-sum(d)
            if 4 not in d or (m==2 and r<3) or (d.count(4)==1 and r<2):continue
            t=m;Z=set();J=[]
            if m==2:Z.add(0)
            for a in d:
                t+=a;Z.add(t-2)
                if a==4:J.append(t-2)
            end=int((W+2) in Z)
            if m==2:
                rows=[3]
                for h in range(-3,2):
                    I=[0]+J if h==-3 else J
                    rows.append((I,h,Z,m,int((h-2)%N in Z)))
                rows.append(W-2+end)
            else:
                rows=[0,(J,0,Z,m,int(N-2 in Z)),(J,1,Z,m,0)]
                if r<=2:
                    I=J+[N] if r==2 else J
                    rows.append((I,2,Z,m,1))
                    rows.append(W-3+end)
                else:rows.append(W-2+end)
            yield 2,rows
def cases(gen):yield from gen()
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
            if mode>=2:extra.append(max(m-h-1,0) if m and h>=0 else int((h%N) in Z ))
            if mode>=3:extra.append(([0,0,0,0b111,0b11111,0xfffffff][mode]) & (sum(1<<((t-h-1)%N) for t in Z if (t-h-1)%N<N-2) + ((1<<(N-3)) if m>2 and h==2 else 0)))
            key=((final,) if mode else ())+tuple(extra)+U
            if key not in keys:
                for i in range(1,W-1):add([-lab(key,i+1),lab(key,i)])
                keys.add(key)
            return key
        cache={};tags={}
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
        for gen in [higher,same]:
            for count,items in cases(gen):
                rows=tuple(project(it) for it in items)
                if rows in seen:continue
                seen.add(rows)
                paid=[edge(x,y) for x,y in zip(rows,rows[1:])]
                tag=p.id()

                if len(paid)>7:
                    for cl in CardEnc.atmost(paid,bound=count,vpool=p).clauses:add(cl)
                else:
                    for l in combinations(paid,count+1):add([-x for x in l])
            print(mode,gen.__name__,len(keys),len(seen),p.top,flush=True)
            s.conf_budget(180000)
            ok=s.solve_limited()
            if not ok:
                core=s.get_core() or []
                for k in core[:6]:print(tags[k][2])
                print('core',len(core),flush=True)
                return
        model=set(s.get_model())
        table={','.join(map(str,key)):sum(lab(key,i) in model for i in range(1,W)) for key in keys}
        print("sat",mode,len(table))
        for gen in [higher,same]:
            for count,items in cases(gen):
                row=[project(it) for it in items]
                vals=[x if type(x)==int else table[','.join(map(str,x))] for x in row]
                jumps=[b+1-a for a,b in zip(vals,vals[1:])]
                if min(jumps)<0 or sum(j>0 for j in jumps)!=count:raise ValueError((row,vals,count))
        print("all generated paths checked",flush=True)
        with open("large29.json","w") as f:json.dump(table,f,sort_keys=True)
        return table

for i in [5]:
    if go(i):break

"""Try a height-free winner on tied length-five supports."""
from pathlib import Path
import sys,json,itertools
base=Path(__file__).resolve().parent
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
pool=IDPool()
solver=Solver(name='cadical195')
add=solver.add_clause
w=int(sys.argv[1]);n=2*w+1
def gaps(rem):
    if not rem:yield ()
    for d in range(5,rem+1):
        for tail in gaps(rem-d):yield (d,)+tail
def patterns():
    for d in gaps(n):
        if len(d)<2 or d!=min(d[i:]+d[:i] for i in range(len(d))):continue
        J=tuple(sum(d[:i]) for i in range(len(d)))
        yield d,J
def flags(J,spec):
    if spec=='broad':
        yield from itertools.product(*[(1,) if (x-(w-1))%n in J else (0,1) for x in J]);return
    seen=set()
    # types are positions of the two-letter token before a tied start if any
    for C in [None,-3,-2]:
        long=set(J)
        if C:long.update((x+C)%n for x in J)
        blocks={(x+i)%n for i in [-3,-2,-1,0,1] for x in J}
        F=[]
        for j in J:
            b=(j-(w-1))%n
            if b in long:F.append([1])
            elif b in blocks or (b+1)%n in blocks:F.append([0])
            else:F.append([0,1])
        for a in itertools.product(*F):
            if a not in seen:yield a;seen.add(a)
keys={}
def options(J,F,h,mode):
    visible=sorted(((a-h-1)%n,f) for a,f in zip(J,F) if 3<=(a-h-1)%n<=n-3)
    I=tuple(i for i,f in visible)
    G=tuple(y-x for x,y in zip(I,I[1:]))
    values=tuple(i%w+int(i>=w and f) for i,f in visible)
    key=G
    if mode=='absolute':key=I
    if mode=='mask':key=I+(sum(int(i>=w and f)<<j for j,(i,f) in enumerate(visible)),)
    if key not in keys:
        L=[pool.id(('key',key,i)) for i in range(len(I))]
        keys[key]=L
        add(L)
        for a,b in itertools.combinations(L,2):add([-a,-b])
    return key,values
def test(spec,mode,stable=True):
    reach=set()
    def check(J,F):
        tr=[options(J,F,h,mode) for h in range(n)]
        if tuple(tr) in reach:return
        reach.add(tuple(tr))
        paid=[]
        for (k,x),(l,y) in zip(tr,tr[1:]+tr[:1]):
            if k==l:
                bad=[i for i in range(len(x)) if x[i]!=1+y[i]]
                if not bad:continue
            fee=pool.id()
            paid.append(fee)
            for i,a in enumerate(keys[k]):
                for j,b in enumerate(keys[l]):
                    if k==l and i!=j:continue
                    if x[i]>1+y[j]:add([-a,-b])
                    elif x[i]<1+y[j]:add([-a,-b,fee])
        if len(paid)>3:
            for c in CardEnc.atmost(paid,bound=3,vpool=pool).clauses:add(c)
    for D,J in sorted(patterns(),key=lambda x: -len(x[0])):
        for F in flags(J,spec):check(J,F)
        if not solver.solve():
            print('UNSAT before stability',D,len(keys),len(reach));return
    print('before stability',len(keys),len(reach),'solved')
    def save(tag):
        model=set(solver.get_model())
        table={','.join(map(str,key)):next(j for j,l in enumerate(L) if l in model) for key,L in keys.items()}
        (base/f'tie{n}-{mode}-{tag}.json').write_text(json.dumps(table,sort_keys=True))
    save("raw")
    if stable and mode=='relative':
        for G,L in keys.items():
            if not G:continue
            assert G[:-1] in keys
            for x,y in zip(L[:-1],keys[G[:-1]]):add([-x,y])
        print('prefix',solver.solve())
        if solver.solve():save('prefix')
        for G,L in keys.items():
            if not G:continue
            for x,y in zip(L[1:],keys[G[1:]]):add([-x,y])
        print('both',solver.solve())
        if solver.solve():save('both')
if __name__=='__main__':test(*sys.argv[2:])

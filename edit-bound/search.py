"""Optional discovery of the two integer certificates. Run with a fresh output path."""
import json,sys,time,lzma
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
import highspy
T=(base.parent/'binary-optimum'/'offsets.bin').read_bytes()
S=18725
N=65536
def rotations(x):
    for _ in range(17):
        yield x
        x=2*(x%N)+x//N
def adjacency():
    which={}
    edges={}
    for x in range(1,2*N-1):
        if x in which:continue
        ring=list(rotations(x))
        for t in ring:which[t]=x
        edges[x]=[t%N for t in ring]
    return edges,which
edges,which=adjacency()
def twos():
    for a in range(17):
        for b in range(a+1,17):
            for i in range(a+1,b+1):
                for j in range(b+1,a+18):
                    yield [((a if i<=(h-a)%17+a<j else b)-h-1)%17 for h in range(17)]
sets=np.array(list(twos()),dtype='i')
assert sets.shape==(6936,17) and sets.max()==15
I=np.arange(17)
def graph(depth):
    d={S:0}
    q=[S]
    for x in q:
        if d[x]>=depth:continue
        for y in rotations(x):
            k=which[y^N]
            if 2<=k.bit_count()<=15 and k not in d:
                d[k]=d[x]+1
                q.append(k)
    return q,d

def lp(b,depth,iters=320):
    q,d=graph(depth)
    src=highspy.Highs()
    src.setOptionValue('output_flag',False)
    src.setOptionValue('threads',2)
    src.setOptionValue('solver','simplex')
    idx={}
    ps={}
    by={}
    weights={x:b**x.bit_count() for x in q}
    # Each edge connects successive distance levels.
    for x in q:
        for y in rotations(x):
            k=which[y^N]
            u=y%N
            if k in d and d[x]+1==d[k]:
                idx[u]=len(idx)
                ps[u]=(x,k)
    nv=1+15*len(idx)
    hi=2e6
    ub=np.full(nv,hi)
    lb=np.zeros(nv)
    src.addVars(nv,lb,ub)
    ids=np.arange(nv,dtype='i')
    cc=np.full(nv,0.25)
    cc[0]=-1e7
    for u,i in idx.items():cc[15*i+1:15*i+16]=min(1.,b**(6-u.bit_count()))
    src.changeColsCost(nv,ids,cc)
    src.changeColBounds(0,0,1500.)
    for x in q:
        a=np.zeros((17,16))
        l=np.zeros((17,16),dtype='i')
        for j,u in enumerate(edges[x]):
            a[j,:]=b**u.bit_count()
            a[j,T[u]]=0
            if u not in idx:continue
            c,k=ps[u]
            f=(1 if c==x else -1)
            l[j,:]=f*(15*idx[u]+1+np.arange(16)-(np.arange(16)>T[u]))
            l[j,T[u]]=0
            if f==-1:a[j,:]=0
        by[x]=a,l,weights[x]
    add=set()
    start=time.time()
    print(b,depth,len(q),len(idx),nv,flush=True)
    def cut(x,p,bonus):
        a,l,_=by[x]
        inds=l[I,p]
        vals=inds[inds!=0].tolist()
        key=tuple(sorted(vals))+(bonus,)
        cost=a[I,p].sum()
        if key in add:return
        add.add(key)
        if bonus:vals.append(0)
        col.extend(abs(h) for h in vals)
        coef.extend((1 if h>0 else -1 if h<0 else bonus) for h in vals)
        lo.append(-cost)
        beg.append(len(col))
    for it in range(iters):
        src.run()
        assert src.getModelStatus()==highspy.HighsModelStatus.kOptimal,src.getModelStatus()
        sol=np.array(src.getSolution().col_value)
        high=sol[0]
        sol[0]=0
        allsol=np.concatenate((sol,-sol[:0:-1]))
        col=[];coef=[];lo=[];beg=[0]
        low=1e9
        detail={}
        pay=0
        for x in q:
            a,l,w=by[x]
            v=a+allsol[l]
            if x!=S and v.min()>=-1e-7:continue
            # Use separate lower bounds for the cost-three-or-higher case.
            ip=v.argmin(axis=1)
            debt=-v[I,ip].sum()
            pay=max(pay,debt/w)
            if x!=S and debt>high*w+1e-6:
                cut(x,ip,w)
            costs=v[0,sets[:,0]]
            for j in range(1,17):costs+=v[j,sets[:,j]]
            worst=costs.argmin()
            if x==S:low=costs[worst]/w
            bad=costs<((high*w if x==S else 0)-1e-6)
            if not bad.any():continue
            detail[d[x]]=detail.get(d[x],0)+1
            # Prefer a few varied cuts, one cheapest witness per active defect.
            order=np.argsort(costs)
            active=set()
            for k in order[:90]:
                if not bad[k]:break
                p=sets[k]
                neg=np.flatnonzero(v[I,p]<-1e-7)
                tags={(h,p[h]) for h in neg}
                if x!=S and tags.issubset(active):continue
                cut(x,p,-w if x==S else 0)
                active.update(tags)
                if len(active)>20:break
        if it<10 or it%5==0 or not lo:
            print('step',it,round(high,7),round(low,7),round(pay,4),len(add),len(lo),detail,round(time.time()-start,1),flush=True)
        if not lo:
            raw={str(u):[round(float(i),9) for i in sol[15*j+1:15*j+16]] for u,j in idx.items() if (abs(sol[15*j+1:15*j+16])>1e-7).any()}
            return high,raw
        src.addRows(len(lo),np.array(lo),np.full(len(lo),1e15),len(col),np.array(beg,dtype='i'),np.array(col,dtype='i'),np.array(coef,dtype='d'))
    raise RuntimeError("No converged solution within the iteration limit")

def pack(out,b,d,bound,fl):
    q,dist=graph(d)
    D=1000000
    K=D+4
    rows=[]
    for u in range(1,N-1):
        r=u.bit_count()
        z,h=which[u],which[u+N]
        if z not in dist and h not in dist:continue
        left=dist.get(z,1000)<dist.get(h,1000)
        flow=fl.get(str(u),[0]*15)
        vals=[round(t*D) for t in flow]
        wt=b**r
        if left:row=[(D+2)*wt+t for t in vals]
        else:row=[2*wt-t for t in vals]
        if any(row):rows.append([u,row])
    keep={S}
    for u,row in rows:
        if min(row)<0:keep.add(which[u])
        if max(row)>K*b**u.bit_count():keep.add(which[u+N])
    need={y%N for a in keep for y in rotations(a)}
    rows=[(u,row) for u,row in rows if u in need]
    # Drop costly window masks whenever neither of their contexts needs them.
    table=dict(rows)
    prices={}
    cache={}
    goal=round(D*bound)
    for x in keep:
        by=[]
        for j,y in enumerate(rotations(x)):
            u=y%N
            a=np.zeros(16,dtype=np.int64)
            if u in table:
                a[np.arange(16)!=T[u]]=table[u]
                if y>=N:a=np.where(np.arange(16)!=T[u],K*b**u.bit_count()-a,0)
                prices.setdefault(u,[]).append((x,j,a))
            by.append(a[sets[:,j]])
        cache[x]=sum(by)-int(x==S)*goal*b**x.bit_count()
        assert cache[x].min()>=0
    for u in sorted(prices,key=lambda u:-u.bit_count()):
        if all((cache[x]-a[sets[:,j]]).min()>=0 for x,j,a in prices[u]):
            for x,j,a in prices[u]:cache[x]-=a[sets[:,j]]
            del table[u]
    rows=sorted(table.items())
    print(b,bound,len(rows),len(keep),sum(b**u.bit_count() for u,row in rows))
    f=(out/f'layer-{b}.xz')
    f.write_bytes(lzma.compress(json.dumps([round(D*bound),rows],separators=(',',':')).encode()))
    print(f.stat().st_size)

if __name__=='__main__':
    if not __debug__:
        raise ValueError("run with assertions enabled")
    dest=Path(sys.argv[1])
    dest.mkdir()
    for b,d in [(2,6),(3,5)]:
        result,transfers=lp(b,d)
        pack(dest,b,d,result,transfers)

"""Optimize the independent choices for a four-symbol cyclic Markov source."""
from pathlib import Path
import sys
from collections import defaultdict
from functools import lru_cache
from struct import iter_unpack, unpack_from

HERE = Path(__file__).resolve().parent
OLD = Path(sys.argv[1]) if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]!='--direct' else HERE.parent/'score-optimal'


@lru_cache(None)
def tree(w, k):
    folder = HERE if w==15 else OLD
    raw = (folder / f'choice-{w}-{k}.dat').read_bytes()
    p,form,size = (4,'<II',8) if w==15 else (8,'<HH',4)
    result = []
    for j in range(w+k-1):
        n, = unpack_from('<I',raw,p)
        p += 4
        result.append(list(iter_unpack(form,raw[p:p+size*n])))
        p += size*n
    if p!=len(raw) or len(result[-1])!=1:
        raise ValueError('bad tree')
    return result


def options(w, word, *, linked=False):
    """Permitted offsets. The default restricts to fully independent choices."""
    if w not in (3,8,11,14,15) or len(word)!=w+(16 if w==3 else w+1)-1:
        raise ValueError('unsupported width or wrong word length')
    T = tree(w,len(word)+1-w)
    a = min(word)
    u=0
    v,z=T[-1][0]
    for j,c in enumerate(reversed(word[1:])):
        b = int(c!=a)
        u = T[-1-j][u][b]
        v = T[-2-j][v][b]
        z = T[-2-j][z][b]
    lo,hi = divmod(T[0][u][int(word[0]!=a)],16)
    if lo==hi or (not linked and (hi>1+z//16 or (word.count(a)!=len(word) and hi>1+v//16))):
        return (lo,)
    return lo,hi


def choose(w, word):
    """Upper envelope, optimal within the lists on the directed cycle source."""
    return options(w,word,linked=True)[-1]


def rate(w,k,den):
    """The hold probability is (den-1)/den."""
    # The first symbol is uniform. Each subsequent step can stay or advance.
    # Count each path once. Endpoints are tracked to price exits and entries.
    m=w+k-1
    T=tree(w,k)
    paths=base=save=linked=upper=0
    for a in range(4):
        # u is the prefix lookup. v,z are the two successor lookups.
        # Read the common m-1 symbols from last to first.
        layer=defaultdict(int)
        for last in range(a,4):
            b=int(last!=a)
            v,z=T[-1][0]
            layer[T[-1][0][b],T[-2][v][b],T[-2][z][b],last,last,last==a]+=1
        for j in range(2,m):
            nxt=defaultdict(int)
            U,V=T[-j],T[-1-j]
            for (u,v,z,y,last,seen),n in layer.items():
                for c in (y,(y-1)%4):
                    if c>=a:
                        b=int(c!=a)
                        nxt[U[u][b],V[v][b],V[z][b],c,last,seen or c==a]+=n*(den-1 if y==c else 1)
            layer=nxt
        # The appended one never gives a self-edge for a visible mask.
        # The two branch tests in symbolic.py justify testing z alone.
        for (u,v,z,y,last,seen),n in layer.items():
            for c in (y,(y-1)%4):
                if c<a or (not seen and c!=a):
                    continue
                multiplicity=n*(den-1 if c==y else 1)
                paths+=multiplicity
                lo,hi=divmod(T[0][u][int(c!=a)],16)
                for successor in (last,(last+1)%4):
                    h=(v if successor==a else z)
                    amount=multiplicity*(den-1 if successor==last else 1)
                    base+=amount*int(successor<a or lo<=h//16)
                    upper+=amount*int(successor<a or hi<=h%16)
                if a>0:
                    assert c==a
                if hi>lo and a>0 and last!=3:
                    linked+=multiplicity
                    if hi<=1+z//16:
                        save+=multiplicity
    assert paths==4*den**(m-1)
    assert base-linked==upper
    # Separate closed formula for the gain, using at most one increment.
    for flag,value in [(False,save),(True,linked)]:
        constant=len(options(w,(1,)*m,linked=flag))-1
        step=sum(len(options(w,(1,)*i+(2,)*(m-i),linked=flag))-1 for i in range(1,m))
        assert step==0 and constant==int(w!=8)
        assert value==2*constant*(den-1)**(m-1)+step*(den-1)**(m-2)
    return base,base-save,upper,den*paths


def direct(w,k):
    # Enumerate all source strings for the two smaller cases without
    # the change-of-cost formula. The lower offset is always available.
    m=w+k-1
    counts=[0,0,0]
    def visit(seq):
        if len(seq)==m+1:
            x,y=seq[:-1],seq[1:]
            def choices(t):
                p=options(w,t)
                return p[0],p[-1],choose(w,t)
            for i,(l,r) in enumerate(zip(choices(x),choices(y))):
                assert l<=1+r
                counts[i]+=l<=r
        else:
            for y in (seq[-1],(seq[-1]+1)%4):
                visit(seq+(y,))
    for x in range(4):visit((x,))
    return (*counts,4*2**m)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    for w,k in [(8,9),(3,16),(11,12),(14,15),(15,16)]:
        for d in [2,20]:
            b,r,t,n=rate(w,k,d)
            print(w,k,d,b,r,t,n,'saved per million',round((b-r)*1000000/n,6),
                  round((b-t)*1000000/n,6),flush=True)
            if d==2 and '--direct' in sys.argv and w in [8,3]:
                assert (b,r,t,n)==direct(w,k)
                print('direct enumeration passed',w,flush=True)

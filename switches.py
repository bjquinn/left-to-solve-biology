"""Find independent choices in optimal prime-length forward samplers. Stdlib only."""
from pathlib import Path
from hashlib import sha256
import sys, json
def require(b,witness):
    if not b:raise ValueError(witness)
def check(n,w,T):
    require(n>2 and all(n%i for i in range(2,n)),n)
    N=1<<(n-1)
    require(2<=w<n-1 and (n-1)%w==0 and len(T)==N and max(T)<w,w)
    require(T[(N-1)//2]==0 and T[N-2]==w-1,'endpoints')
    # Construct the set of marked rotations. A 0 denotes a minimum.
    target=bytearray(2*N)
    mask=2*N-1
    cost=0
    for s in range(2*N):
        x=T[s>>1]
        advance=1+T[s%N]-x
        require(advance>=0,s)
        cost+=advance>0
        target[((s<<x)&mask)|(s>>(n-x))]=1
    opt=2+(2*N-2)//n*((n+w-1)//w)
    require(cost==opt and sum(target)==opt,cost)
    low,high=bytearray(N),bytearray(N)
    for u in range(N):
        # Both possible closing bits must admit a target at the proposed offset.
        s=u*2
        L=[i for i in range(w) if target[((s<<i)&mask)|(s>>(n-i))] and
           target[(((s+1)<<i)&mask)|((s+1)>>(n-i))]]
        require(T[u] in L and len(L)<=2,(u,L))
        if u in ((N-1)//2,N-2): L=[T[u]]
        low[u],high[u]=min(L),max(L)
    # Compute exact pointwise minimum and maximum by overlap propagation.
    a,b=low[:],high[:]
    for d in range(1,w-1):
        a=bytearray(max(a[i],a[i>>1]-1,a[(i>>1)+N//2]-1) for i in range(N))
        b=bytearray(min(b[i],b[(2*i)%N]+1,b[(2*i+1)%N]+1) for i in range(N))
    hist=[0]*w
    bits=[0]*w
    for u in range(N):
        require(a[u] in (low[u],high[u]) and b[u] in (low[u],high[u]) and a[u]<=T[u]<=b[u],u)
        if a[u]!=b[u] and u!=N-1:
            hist[b[u]]+=1
            bits[b[u]]+=sum(j**u.bit_count() for j in range(4))
        for v in ((2*u)%N,(2*u+1)%N):
            require(a[u]<=a[v]+1 and b[u]<=b[v]+1,(u,v))
            if a[u]!=b[u] and a[v]!=b[v] and b[u]>a[v]+1:
                require(u==v or b[u]==b[v]+1,(u,v))
    H=bits.index(max(bits))
    # Stronger direct check. Every possible independent choice is forward.
    # Verify the maximum possible charges per circle by checking target inclusion
    # above. Supplementary check: compare total charge of two extremal settings.
    def choices(u):
        if u==N-1:return (b[u] if b[u]<H else a[u],)
        if a[u]==b[u] or b[u]>H:return (a[u],)
        if b[u]<H:return (b[u],)
        return (a[u],b[u])
    totals=[0,0]
    for s in range(2*N):
        X,Y=choices(s//2),choices(s%N)
        require(max(X)<=1+min(Y) or s in (0,mask),s)
        for i in (0,-1):
            totals[i]+=int(X[i]!=Y[i]+1)
    require(totals==[opt,opt],totals)
    print(json.dumps(dict(w=w,k=n-w,sha256=sha256(T).hexdigest(),binary=cost,flexible=sum(hist),
          by_high=hist,dna_by_high=bits,level=H,free_DNA=bits[H])),flush=True)
    encoded=bytes(16*choices(u)[0]+choices(u)[-1] for u in range(N))
    (Path(__file__).resolve().parent/f"options-{w}-{n-w}.bin").write_bytes(encoded)
    return a,b,H
if __name__=="__main__":
    root=Path(__file__).resolve().parent
    for n,w in [(17,8),(19,3),(23,11)]:
        if len(sys.argv)>1 and str(w) not in sys.argv[1:]:continue
        T=(root/f'seed-{w}-{n-w}.bin').read_bytes()
        check(n,w,T)

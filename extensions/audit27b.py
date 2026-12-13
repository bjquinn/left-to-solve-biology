"""Additional independent arithmetic checks. Does not call the JS selector."""
import itertools
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from collections import Counter
import json
def insist(test,why):
    if not test:raise ValueError(why)
def weight(d,a,b):
    if b>a:return 16
    if b<a and d!=11:return -8
    return -1 if d in (5,6) else 4
def gapcost(gaps,labels):
    # Find the winning candidate of every complete cut of the circular list
    # by running the open-chain maximization. The union gives the records.
    n=len(gaps)
    winners=set()
    starts=[sum(gaps[:i]) for i in range(n)]
    for i in range(n):
        j=i
        best=h=0
        win=j
        for _ in range(1,n):
            k=(j+1)%n
            h+=weight(gaps[j],labels[j],labels[k])
            j=k
            if h>best:best=h;win=j
        winners.add(starts[win])
    W=sorted(winners)
    return sum((y-x+12)//13 for x,y in zip(W,W[1:]+[W[0]+27]))
def gaps():
    histogram=Counter()
    for k in (3,4,5):
        for bars in itertools.combinations(range(5,23),k-1):
            D=[y-x for x,y in zip((0,)+bars,bars+(27,))]
            if min(D)<5:continue
            for labels in itertools.product((1,2),repeat=k):
                cost=gapcost(D,labels)
                bad=sorted(D)==[5,5,5,6,6] and len(set(labels))==1
                insist(cost==(5 if bad else 3),(D,labels,cost))
                histogram[cost]+=1
    insist(histogram=={3:3108,5:20},histogram)
    for a,b,c in itertools.product((1,2),repeat=3):
        insist(weight(11,a,b)>0,'direct switch')
        for x in (5,6):
            y=11-x
            insist(weight(y,b,c)<=0 or weight(x,a,b)+weight(y,b,c)>0,'intermediate switch')
    return histogram
def sample(u):
    # On the 148 previously exceptional classes there are always at
    # least four undamaged greatest supports. The short table is unused.
    z=min(u)
    P=[i for i,v in enumerate(u) if v==z]
    token={i:u[i:j] for i,j in zip(P,P[1:]+[26])}
    key=lambda s:(len(s),s)
    A=max(token.values(),key=key)
    insist(len(A)==2,'first')
    B={}
    for r,i in enumerate(P):
        if token[i]!=A:continue
        b=''
        for j in P[:r][::-1]:
            if token[j]==A or len(b+token[j])>3:break
            b+=token[j]
        B[i]=b
    def rank(b):
        return {'':0,'S':1,'SC':2,'SS':3,'SSS':4,'C':5,'CS':6}[
            ''.join('S' if len(t)==1 else 'C' for t in parts(b,z))]
    top=max(map(rank,B.values()))
    J=[x for x in B if rank(B[x])==top]
    insist(len(J)>=4 and all(len(B[x])==3 for x in J),'ties')
    heights=[0]
    for a,b in zip(J,J[1:]):heights.append(heights[-1]+weight(b-a,B[a],B[b]))
    i=J[heights.index(max(heights))]
    return i%13+int(i>=13 and i-12 in token and len(token[i-12])==2)
def parts(b,z):
    starts=[j for j,c in enumerate(b) if c==z]
    return [b[x:y] for x,y in zip(starts,starts[1:]+[len(b)])]
def former():
    seen={}
    for a,b in itertools.combinations('0123',2):
        for form in range(3):
            E=[a*3] if not form else [(a+a+c if form==1 else a+c+a) for c in '0123' if a<c<b]
            for T in itertools.product(E,repeat=5):
                for long in itertools.combinations(range(5),2):
                    s=''.join(a+b+a*(i in long)+t for i,t in enumerate(T))
                    canonical=min(s[i:]+s[:i] for i in range(27))
                    if canonical in seen:continue
                    insist((s+s).index(s,1)==27,'period')
                    X=[sample((s+s)[i:i+26]) for i in range(27)]
                    jumps=[1+y-x for x,y in zip(X,X[1:]+X[:1])]
                    cost=sum(k>0 for k in jumps)
                    insist(min(jumps)>=0 and max(X)<=12 and cost==(5 if len(set(T))==1 else 3),s)
                    seen[canonical]=cost
    insist(Counter(seen.values())=={3:120,5:28},'exceptions')
    return sorted(x for x,v in seen.items() if v==5)
if __name__=='__main__':
    f=Path(__file__).resolve().parent
    insist(sha256((f/'direct27.json').read_bytes()).hexdigest()=='d65367500954f52967e8bc31ee11939a023d799c505a0e398942b7b7df116996','tie table')
    print('ordered cases',gaps())
    exceptions=former()
    print('primitive exceptions',len(exceptions))
    if (f/'exceptions27.txt').exists():
        insist((f/'exceptions27.txt').read_text().splitlines()==exceptions,'published list')
    else:
        (f/'exceptions27.txt').write_text('\n'.join(exceptions)+'\n')
    T=4+(4**3-4)//3+(4**9-4**3)//9+3*((4**27-4**9)//27)
    print('density interval',Fraction(T,4**27),Fraction(T+2*len(exceptions),4**27))

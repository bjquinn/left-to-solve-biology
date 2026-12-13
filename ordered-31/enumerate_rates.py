"""Independent enumeration of coefficients with integer arithmetic."""
from collections import defaultdict
from itertools import combinations, product
from math import comb
from pathlib import Path
from runpy import run_path


def expect(ok):
    if not ok:
        raise ValueError("enumeration mismatch")


def tally(w,q):
    """Accumulate the prefix and suffix decisions while reading letters.

    A positive code is a permanent choice. A negative code keeps the last
    change so far. Zero denotes a constant substring.
    """
    def update(code,i,a,b):
        if code>0 or a==b:
            return code
        return i if a>b else -i
    states = {(x,0,0,0):1 for x in range(q)}
    for i in range(1,2*w+1):
        fresh = defaultdict(int)
        for (a,u,v,k),n in states.items():
            for b in range(q):
                before = u if i==2*w else update(u,i,a,b)
                after = v if i==1 else update(v,i-1,a,b)
                fresh[b,before,after,k+int(a!=b)] += n
        states = fresh
    seen = [0]*(2*w+1)
    paid = [0]*(2*w+1)
    for (_,u,v,k),n in states.items():
        advance = 1+abs(v)%w-abs(u)%w
        expect(0<=advance<=w)
        seen[k] += n
        if advance:
            paid[k] += n
    expect(seen==[comb(2*w,k)*q*(q-1)**k for k in range(2*w+1)])
    return paid


def switch_tally(w):
    """Classify each flag string by its first four ones or its entire support."""
    def pick(indices):
        if not indices:
            return 0
        i,*tail=indices
        if tail and i<w:
            if tail[0]>=i+w:
                return tail[0]-w
            if len(tail)<2 or tail[1]>i+w:
                return i-1
        return i%w
    seen = [0]*(2*w+1)
    paid = [0]*(2*w+1)
    for k in range(5):
        for changes in combinations(range(1,2*w+1),k):
            x=pick([a for a in changes if a<2*w])
            y=pick([a-1 for a in changes if a>1])
            expect(0<=x<w and 0<=y<w and y+1>=x)
            left = 0 if k<4 else 2*w-changes[-1]
            for j in range(left+1):
                seen[k+j] += comb(left,j)
                if y+1>x:
                    paid[k+j] += comb(left,j)
    expect(seen==[comb(2*w,k) for k in range(2*w+1)])
    return paid


def brute(w,q,choose):
    size=2*w
    totals=[0]*(size+1)
    for word in product(range(q),repeat=size+1):
        a=choose(word[:-1])
        b=choose(word[1:])
        expect(0 <= a < w and 0 <= b < w and a <= b+1)
        k=sum(x!=y for x,y in zip(word,word[1:]))
        totals[k] += int(a!=b+1)
    return totals


if __name__=='__main__':
    lib=run_path(str(Path(__file__).with_name('rules.py')))
    n=0
    for w in range(2,18):
        S=switch_tally(w)
        expect(S==[lib['switch_coeff'](w,i) for i in range(2*w+1)])
        expect(S[3]==2*(w-1)**2)
        for q in [2,3,4]:
            data=tally(w,q)
            coeff=lib['ordered_coeffs'](w,q)
            expect(all(a==b*q*(q-1)**k for k,(a,b) in enumerate(zip(data,coeff))))
            if q**(2*w+1)<=300000:
                expect(data==brute(w,q,lib['ordered']))
                expect(brute(w,q,lib['switches'])==[b*q*(q-1)**j for j,b in enumerate(S)])
                n+=q**(2*w+1)
            if (w,q)==(15,4):
                print("Coverage",sum(comb(30,k)*4*3**k for k in range(31)))
                print("Unnormalized charged counts, ordered rule")
                print(*data)
                print("Charged counts, switch-only rule S on flag patterns")
                print(*S)
    print("Checked 16 widths, 48 width/alphabet pairs and",n,"direct contexts per rule")

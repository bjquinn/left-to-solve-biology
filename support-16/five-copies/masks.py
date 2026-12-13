"""Collect the high-weight mask comparisons that join two circle constraints."""
from collections import Counter
from gzip import decompress
from math import comb
from pathlib import Path
import runpy

ROOT=Path(__file__).resolve().parent
N=65536
BASE=15*N


def comparison_set():
    scope=runpy.run_path(str(ROOT/'obstruction.py'))
    keep=decompress((ROOT/'used.gz').read_bytes())
    ring_rows=(131070-17*(1+8+1+8+40+140))*60
    # Omit r=1,2 and 13 through 16. Ignore the two constants.
    index=len(keep)-ring_rows
    seen=set()
    lower=Counter()
    upper=Counter()
    for first in range(1,2*N-1):
        if first in seen or not 3 <= first.bit_count() <= 12:
            continue
        ring=[]
        word=first
        for _ in range(17):
            seen.add(word)
            ring.append(word)
            word=2*(word%N)+word//N
        for h,t in enumerate(ring):
            v=ring[(h+1)%17]
            def collect(x,j):
                u=x%N
                if 7<=u.bit_count()<=15:
                    arr=lower if x<N else upper
                    arr[u]|=1<<j
            for j in range(2,16):
                if keep[index]:
                    collect(t,j)
                    collect(v,j-1)
                index+=1
            for p in range(17):
                if p==h:continue
                j=(p-h-1)%17
                if keep[index]:
                    if j:collect(t,j)
                    if j<15:collect(t,j+1)
                index+=1
                if j:
                    if keep[index]:collect(t,j)
                    index+=1
                if j<15:
                    if keep[index]:collect(t,j+1)
                    index+=1
    assert index==len(keep)
    return {x:lower[x]|upper[x] for x in lower.keys()&upper.keys()}


def onto(b,r):
    return sum((-1)**j * comb(b,j)*(b-j)**r for j in range(b+1))


def bound(masks):
    total=0
    for b,copies in ((2,4),(3,1)):
        full=sum(comb(16,r)*onto(b,r) for r in range(3,7))
        high=sum(min(2*onto(b,6),onto(b,x.bit_count())) for x in masks)
        print('other symbols',b,'copies',copies,'all short fillings',full,'high limit',high)
        total+=copies*(full+high)
    return total


if __name__=='__main__':
    M=comparison_set()
    print('high masks',len(M),sorted(Counter(x.bit_count() for x in M).items()))
    count=bound(M)
    print('windows at most',count,'out of',4**16,100*count/4**16)

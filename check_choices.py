"""Verify the proposed choice sets by a separate cyclic dynamic program.
Uses neither the targets nor the implication argument.
Input bytes: (smaller offset << 4) | larger offset, MSB first, 0 = minimum.
"""
from pathlib import Path
from fractions import Fraction
import sys
def verify(n,w,path):
    if not __debug__:raise RuntimeError("run with assertions enabled")
    C=Path(path).read_bytes()
    size=2**(n-1)
    assert len(C)==size and 2<=w<=16 and all(n%d for d in range(2,n))
    options=[(i//16,) if i//16==i%16 else (i//16,i%16) for i in range(256)]
    hist=[0]*n
    for u in range(size-1):
        x,y=divmod(C[u],16)
        assert 0<=x<=y<w
        if x!=y:hist[u.bit_count()]+=1
    # Count the real DNA windows by minimum and number of larger letters.
    free=sum(t*(0**r+1+2**r+3**r) for r,t in enumerate(hist))
    # On the constant mask the cycle has one vertex. Closing it to the
    # same first offset enforces determinism even for a flexible window.
    seen=bytearray(2*size)
    classes=0
    total=charged=0
    for s in range(2*size-1):
        if seen[s]: continue
        cycle=[]
        z=s
        while not seen[z]:
            seen[z]=1
            u=z//2
            # If the sole full minimum drops out, admit EVERY possible offset.
            cycle.append(range(w) if u==size-1 else options[C[u]])
            z=2*(z%size)+z//size
        p=len(cycle)
        assert z==s and p in (1,n)
        classes+=1
        # Maximize charged transitions with fixed first offset. Verify the
        # worst possible backward step even on paths below the maximum.
        bound=(p+w-1)//w
        for a in cycle[0]:
            states={a:0}
            for choices in cycle[1:]+[(a,)]:
                assert max(states)<=1+min(choices),(s,states,choices)
                states={y:max(score+(x!=y+1) for x,score in states.items()) for y in choices}
            assert states[a]==bound,(s,states)
        multiplicity=sum(q**s.bit_count() for q in range(4))
        total+=p*multiplicity
        charged+=bound*multiplicity
    assert total==4**n and charged==4+((4**n-4)//n)*((n+w-1)//w)
    print((w,n-w),'masks with two choices',sum(hist),'independent DNA decisions',free,
          'cycles checked',classes,'exact density',Fraction(charged,total),flush=True)
    return free
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    for w,k,F in [(8,9,321091678),(3,16,2933666758),(11,12,734406335048)]:
        if len(sys.argv)>1 and str(w) not in sys.argv[1:]:continue
        x=verify(w+k,w,root/f'options-{w}-{k}.bin')
        if x!=F:raise ValueError(x)

"""Exact exposure of sampled 9-mers to a run of at least five equal letters."""
from pathlib import Path
from hashlib import sha256
from itertools import product
ROOT=Path(__file__).resolve().parent

def safe(mask,b,positions):
    # 0 denotes minimum, 1 denotes one of b larger symbols.
    # states are counts by run length, capped at five.
    a=[1,0,0,0,0]
    last=None
    for bit,forbid in zip(mask,positions):
        k=b if bit=='1' else 1
        if bit!=last:
            a=[k*sum(a),0,0,0,0]
        else:
            a=[(k-1)*sum(a),a[0],a[1],a[2],a[3]+a[4]]
        if forbid:a[4]=0
        last=bit
    return sum(a)

def clean(mask,x,y,k=9,r=5):
    positions=[x+r-1<=i<x+k or y+r-1<=i<y+k for i in range(len(mask))]
    return sum(safe(mask,b,positions) for b in range(4))

def bad(s):
    return any(c*5 in s for c in set(s))

def pick(window,C):
    if len(window)!=16 or not set(window)<=set('ACGT'):raise ValueError('16 DNA letters required')
    low=min(window)
    mask=int(''.join('0' if c==low else '1' for c in window),2)
    x,y=divmod(C[mask],16)
    return y if bad(window[x:x+9]) and not bad(window[y:y+9]) else x

def example():
    C=(ROOT/'options-8-9.bin').read_bytes()
    T=(ROOT/'seed-8-9.bin').read_bytes()
    if sha256(T).hexdigest()!='1ff3768e0118109983cebe00604db4c2a05e540561279cd50af3aeb2b6d8a550':raise ValueError("seed hash")
    assert len(C)==len(T)==65536
    orig=left=right=opt=total=0
    for u,c in enumerate(C[:-1]):
        mask=f'{u:016b}'
        x,y=divmod(c,16)
        ca=clean(mask,x,x)
        cb=clean(mask,y,y) if x!=y else ca
        both=clean(mask,x,y) if x!=y else ca
        assert 0<=both<=min(ca,cb)
        orig+=clean(mask,T[u],T[u])
        left+=ca
        right+=cb
        opt+=ca+cb-both
        total+=sum(b**mask.count('1') for b in range(4))
    assert total==4**16
    print('windows',total,'original bad',total-orig,'left bad',total-left,
          'right bad',total-right,'optimized bad',total-opt,'gain vs original',opt-orig)

def small_check():
    # Test the same counting program directly against all shorter DNA windows.
    from collections import Counter
    brute=Counter()
    for s in map(''.join,product('ACGT',repeat=8)):
        m=min(s)
        mask=''.join('0' if c==m else '1' for c in s)
        if not bad(s[:6]) and not bad(s[2:]):brute[mask]+=1
    for u in range(255):
        mask=f'{u:08b}'
        assert brute[mask]==clean(mask,0,2,6),(mask,brute[mask],clean(mask,0,2,6))
    print("small enumeration passed",flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    small_check()
    example()

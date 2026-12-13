"""Optimal binary samplers at w=13, k=14. Python 3.12 + NumPy. No search.
Run beside binary27-adaptive.bin. See Composite.md for the argument.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np
import sys
n,w=27,13
N=1<<(n-1)
M=N//2
def insist(test,where):
    if not test:raise ValueError(where)
def root_positions(T):
    # s = U b with b unknown. Moving i bits to the end places the
    # selected position first. Store the union over offsets as a bit array.
    R=np.zeros(2*N,dtype=bool)
    for i in range(w):
        k=1<<i
        R.reshape(-1,2,k)[:]|=(T==i).reshape(k,-1).T[:,None,:]
    return R
def tally(T):
    charges=0
    for v in (0,1):
        A=T[v*M:(v+1)*M,None]
        B=T.reshape(M,2)
        for j in (0,1):
            cost=1+B[:,j]-A[:,0]
            insist(cost.min()>=0,'backwards')
            charges+=np.count_nonzero(cost)
    return int(charges)
def solve(T,R):
    lo=np.full(N,w,dtype='int8')
    hi=np.full(N,-1,dtype='int8')
    both=np.zeros(N,dtype='int8')
    for i in range(w):
        k=1<<i
        table=R.reshape(-1,2,k)
        ok=(table[:,0,:]&table[:,1,:]).T.reshape(-1)
        both+=ok
        lo[ok&(lo==w)]=i
        hi[ok]=i
    insist(both.min()>0 and both.max()<=2,'lists')
    print('two choices prior to pins',np.count_nonzero(both==2),flush=True)
    del both
    # p in {1,3} is the complete list of periods with 2p<w.
    pins=[int(f'{i:03b}'*9,2)>>1 for i in range(8)]
    print('pin offsets',T[pins].tolist(),flush=True)
    lo[pins]=hi[pins]=T[pins]
    A=lo.copy()
    B=hi.copy()
    for _ in range(w-2):
        before=np.maximum(A[:M],A[M:])-1
        np.maximum(A.reshape(M,2),before[:,None],out=A.reshape(M,2))
        after=np.minimum(B[::2],B[1::2])+1
        np.minimum(B.reshape(2,M),after[None,:],out=B.reshape(2,M))
    for Z in (A,T,B):
        insist(np.all((Z==lo)|(Z==hi)),'list membership')
    insist(np.all(A<=T) and np.all(T<=B),'extrema')
    del lo,hi
    hist=np.bincount(B[A!=B],minlength=w)
    H=int(hist.argmax())
    print('flexible by level',hist.tolist(),'total',int(hist.sum()),flush=True)
    left=np.where(B<H,B,A)
    right=np.where(B<=H,B,A)
    # Check worst-case forwardness simultaneously for every one-step context.
    insist(np.all(np.maximum(right[:M],right[M:])<=1+np.minimum(left[::2],left[1::2])),'edge')
    insist(np.all(left<=right),'order')
    for Z in (left,right):
        insist(tally(Z)==14913084,'incorrect charge count')
        insist(np.array_equal(root_positions(Z),R),'rooted targets')
    print('best level',H,'independent decisions',np.count_nonzero(left!=right),flush=True)
    encoded=((left.astype('uint8')<<4)|right.astype('uint8'))
    print('options SHA256',sha256(encoded).hexdigest(),flush=True)
    if '--save' in sys.argv:
        Path('options-13-14-binary.bin').write_bytes(encoded.tobytes())
if __name__=='__main__':
    raw=Path(__file__).with_name('binary27-adaptive.bin').read_bytes()
    insist(sha256(raw).hexdigest()=='a8c2015fca87e9e50d97e368d1ccbe3bb4856992a345a8cfb8bbb7ea56b0bc5a','seed digest')
    T=np.frombuffer(raw,dtype='int8')
    insist(T.size==N and T.min()>=0 and T.max()<w,'table')
    insist(tally(T)==14913084,'seed cost')
    R=root_positions(T)
    insist(np.count_nonzero(R)==14913084,'target size')
    solve(T,R)

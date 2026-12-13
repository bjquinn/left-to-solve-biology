"""Second reference count with NumPy. Run after prepare.py. No search code is used."""
from pathlib import Path
import numpy as np
import hashlib, json, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SEEDS=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
def insist(test,label):
    if not test: raise ValueError(label)
def mem(path,digest):
    t=np.memmap(path,'u1','r')
    insist(hashlib.sha256(t).hexdigest()==digest,'digest')
    return t

def count(z, w,k,T,P):
    m=w+k-1
    length=len(z)
    n=length-m+1
    # Every sequence has already been split at all gaps. Use explicit
    # absolute sample positions with a disjoint test of run membership.
    ans=np.zeros(14,dtype=np.int64)
    if n<1:return ans
    ans[0]=1
    ans[1]=n
    prev=[-1]*3
    for offset in range(0,n,262144):
        steps=min(262144,n-offset)
        y=z[offset:offset+steps+m-1]
        # Sliding equality test and cumulative count of runs of length five.
        same=y[1:]==y[:-1]
        run=same[:-3]&same[1:-2]&same[2:-1]&same[3:]
        q=np.zeros(len(run)+1,dtype='i4')
        np.cumsum(run,dtype='i4',out=q[1:])
        bad=q[k-4:]!=q[:len(q)-k+4]
        # Compare packed slices with the most significant bit first.
        def words(p):
            shifted=np.packbits(p)
            pad=np.zeros(len(shifted)+5,dtype='u1')
            pad[:len(shifted)]=shifted
            out=np.empty(steps,dtype='u4')
            for j in range(8):
                dest=out[j::8]
                sh=40-j-m
                # Use a separate byte plus four packed bytes in big-endian order.
                first=pad[:len(dest)].astype('u4')
                tail=np.ndarray((len(dest),),'>u4',pad,offset=1,strides=(1,))
                if sh>=32:dest[:]=first>>(sh-32)
                else:dest[:]=((first<<(32-sh))|(tail>>sh))&((1<<m)-1)
            return out
        a=words(y==0);c=words(y==1);g=words(y==2)
        allbits=(1<<m)-1
        idx=allbits^np.where(a!=0,a,np.where(c!=0,c,np.where(g!=0,g,allbits)))
        pair=P[idx];base=T[idx]
        left=pair>>4;right=pair&15
        insist(np.all((base==left)|(base==right)),'seed membership')
        t=np.arange(steps,dtype='i4')
        fl=bad[t+left];fr=bad[t+right]
        revised=np.where(fl&~fr,right,left)
        stable=np.where(fl==fr,base,revised)
        ans[2]+=np.count_nonzero(bad[t+base])
        ans[3]+=np.count_nonzero(bad[t+revised])
        ans[4]+=np.count_nonzero(base!=revised)
        ans[5]+=np.count_nonzero(base!=stable)
        ans[12]+=np.count_nonzero(idx==0)
        ans[13]+=np.count_nonzero(left!=right)
        for j,chosen in enumerate((base,revised,stable)):
            indices=t+chosen
            delta=np.diff(indices,prepend=prev[j]-offset)
            insist(np.all((delta>=0)&(delta<=w)),'order')
            prev[j]=int(indices[-1])+offset
            selected=delta!=0
            ans[6+j*2]+=np.count_nonzero(selected)
            ans[7+j*2]+=np.count_nonzero(selected&bad[indices])
    return ans
def main():
    config=json.loads((HERE/'tables.json').read_text())
    out=[]
    for name in ['ce11','dm6']:
        source=np.memmap(HERE/(name+'.codes'),'u1','r')
        stops=np.flatnonzero(source>3)
        # Include sentinels around every record and every gap.
        splits=np.r_[-1,stops,len(source)]
        starts=splits[:-1]+1
        lengths=splits[1:]-starts
        valid=np.flatnonzero(lengths>=16)
        for table in config:
            w,k=table['w'],table['k']
            seed=ROOT/'length-29/selected29.bin' if w==14 else SEEDS/f'seed-{w}-{k}.bin'
            T=mem(seed,table['seed'])
            P=mem(ROOT/'score-optimal'/f'pairs-{w}-{k}.bin',table['sha256'])
            for rev in [False,True]:
                total=np.zeros(14,dtype='i8')
                for j in valid:
                    region=source[starts[j]:splits[j+1]]
                    if rev:region=3-region[::-1]
                    total+=count(region,w,k,T,P)
                record=[name,w,k,'reverse' if rev else 'reference',*total.tolist()]
                print(*record,flush=True)
                out.append(record)
    expected=json.loads(Path('observations.json').read_text())
    fields='name w k orientation segments windows baselineFlags revisedFlags changed stableChanged baselinePositions baselineBad publishedPositions publishedBad stablePositions stableBad allEqual choices'.split()
    insist(len(expected)==16 and len(out)==16,'rows')
    for j,y in enumerate(out):
        for t,field in enumerate(fields):
            insist(expected[j][field]==y[t],(j,field,y[t],expected[j][field]))
    print('Every comparison agrees across both implementations.')
if __name__=='__main__':main()

"""Cross-check the 9-letter lookup experiment with integer histograms and NumPy."""
from pathlib import Path
import numpy as np
import json, sys
HERE=Path(__file__).resolve().parent
root=HERE.parent
seeds=Path(sys.argv[1]) if len(sys.argv)>1 else root
seed=np.fromfile(seeds/'seed-8-9.bin','u1')
buf=(root/'score-optimal/choice-8-9.dat').read_bytes()
if buf[:8]!=b'DPA1\x08\x09\x10\x00': raise ValueError("header")
layers=[]
p=8
for i in range(16):
    size=int.from_bytes(buf[p:p+4],'little')
    layers.append(np.frombuffer(buf,dtype='<u2',count=2*size,offset=p+4).reshape(-1,2))
    p+=4+4*size
codes=np.array([0])
for layer in reversed(layers):
    codes=layer[codes,:].T.reshape(-1)
K=4**9
# True for a 9-mer with some five consecutive equal letters.
idx=np.arange(K,dtype='u4')
bad=np.zeros(K,dtype=bool)
for i in range(5):
    t=(idx>>(2*i))&1023
    bad|=(t%341)==0
expected=json.loads(Path('lookups.json').read_text())
def sections(name):
    x=np.memmap(name+'.codes',mode='r',dtype='u1')
    s=np.r_[-1,np.flatnonzero(x>3),len(x)]
    labels=json.loads(Path(name+'.records.json').read_text())
    j=0
    for u,v in zip(s[:-1]+1,s[1:]):
        if v-u<9:continue
        while labels[j]['start']+labels[j]['length']<=u:j+=1
        yield labels[j]['name'], x[u:v]
def keys(x):
    words=x[:-8].astype('u4')
    for i in range(1,9):
        words<<=2
        words|=x[i:i+len(words)]
    return words
def verify(name,scope):
    counts=np.zeros(K,dtype='i8')
    queries=counts.copy()
    methods=['seed','published','stable']
    if scope=='chrX':
        methods.append('rare')
        for label,x in sections(name):
            if not label.startswith('chrX'):
                counts+=np.bincount(keys(x), minlength=K)
    lists={k:np.zeros(K,dtype='i8') for k in methods}
    flags={k:0 for k in methods}
    windows=0
    for label,x in sections(name):
        if scope=='chrX' and label!='chrX':continue
        words=keys(x)
        queries+=np.bincount(words,minlength=K)
        prev={k:-1 for k in methods}
        for pos in range(0,len(x)-15,200000):
            n=min(len(x)-15-pos,200000)
            windows+=n
            a=np.lib.stride_tricks.sliding_window_view(x[pos:pos+n+15],16)
            val=np.packbits(a!=a.min(axis=1)[:,None],axis=1).view('>u2').reshape(-1)
            i=pos+np.arange(n)
            old=i+seed[val]
            lo=i+(codes[val]>>4)
            hi=i+(codes[val]&15)
            l,r=words[lo],words[hi]
            select={'seed':old,'published':np.where(bad[l]&~bad[r],hi,lo),
                    'stable':np.where(bad[l]==bad[r],old,np.where(bad[l],hi,lo))}
            if scope=='chrX':
                select['rare']=np.where(counts[l]==counts[r],old,np.where(counts[l]>counts[r],hi,lo))
            for key,t in select.items():
                flags[key]+=int(bad[words[t]].sum())
                change=np.diff(t,prepend=prev[key])
                if change.min()<0 or change.max()>8:raise ValueError("order")
                chosen=words[t[change!=0]]
                prev[key]=int(t[-1])
                if len(chosen)>8000:
                    lists[key]+=np.bincount(chosen,minlength=K)
                else:np.add.at(lists[key],chosen,1)
    for rule,h in lists.items():
        r=dict(name=name,scope=scope,rule=rule,windows=windows,winBad=flags[rule],
               entries=int(h.sum()),bad=int(h[bad].sum()),keys=int(np.count_nonzero(h)),
               maximum=int(h.max()),squares=int(h@h),totalQ=int(queries.sum()),queryHits=int(h@queries),
               nonempty=int(queries[h>0].sum()))
        if r not in expected:raise ValueError(r)
        print(name,scope,rule,'verified',flush=True)
if len(expected)!=14:raise ValueError('rows')
for name in ['ce11','dm6']:
    for scope in ['whole','chrX']:verify(name,scope)
print('All 14 exact-match summaries agree.')

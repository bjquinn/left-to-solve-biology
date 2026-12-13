"""Cross-check the set of mask indices by direct inspection of all retained literals."""
import gzip
import runpy
from pathlib import Path
from collections import Counter

d=Path(__file__).resolve().parent
helpers=runpy.run_path(str(d/'masks.py'))
ob=runpy.run_path(str(d/'obstruction.py'))
M=helpers["comparison_set"]()
keep=gzip.decompress((d/'used.gz').read_bytes())
offset=len(keep)-60*(131070-17*(9+189))
layer=bytearray(131072)
sh=offset
for i in range(1,131071):
    if layer[i] or not 3<=i.bit_count()<=12:continue
    for j in range(17):
        layer[i]=i.bit_count()
        i=(i%65536)*2+i//65536
    sh+=17*60
assert sh==len(keep)
levels=[]
for x in range(1,131071):
    if not 3<=x.bit_count()<=12:continue
    y=(x%65536)*2+x//65536
    for k in range(16):
        if y<x:break
        y=(y%65536)*2+y//65536
    else:levels.append(x.bit_count())
a,b=Counter(),Counter()
for i,row in enumerate(ob["base_rows"]()):
    if not keep[i] or i<offset:continue
    r=levels[(i-offset)//1020]
    for lit in row:
        if abs(lit)>15*65536:continue
        x,j=divmod(abs(lit)-1,15)
        if not 7<=x.bit_count()<=15:continue
        assert x.bit_count() in (r-1,r)
        (a if x.bit_count()==r else b)[x] |= 1<<(j+1)
assert i+1==len(keep)
assert M=={x:a[x]|b[x] for x in a.keys()&b.keys()}
print('Mask and threshold sets match in all',len(M),'cases')

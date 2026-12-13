"""Compare every one of the 2^28 offsets with the standalone certificate.
Optional check, requires NumPy. Execute in length-29 beside evidence-14-15.
"""
import hashlib, runpy
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
entry=runpy.run_path(str(here.parent/'evidence-14-15'/'run.py'))
T=np.frombuffer(entry['table'](),dtype=np.uint8)
R=np.memmap('selected29.bin',dtype=np.uint8,mode='r')
assert len(T)==len(R)==2**28
# The two programs use opposite bit orders.
idx=np.array([int(format(i,'014b')[::-1],2) for i in range(2**14)],dtype=np.int32)
a=T.reshape(16384,16384).T  # swap the two 14-bit halves as well
b=R.reshape(16384,16384)
for i in range(0,len(idx),128):
    block=a[idx[i:i+128],:][:,idx]
    if not np.array_equal(block,b[i:i+128,:]):raise ValueError(i)
print(len(T),'entries identical after bit reversal')
print('high-bit first',hashlib.sha256(R).hexdigest())
print('low-bit first ',hashlib.sha256(T).hexdigest())

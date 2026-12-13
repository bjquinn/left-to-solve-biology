"""Independent reader checks and stream-level tests on synthetic inputs."""
from pathlib import Path
import random, runpy
import sys
from hashlib import sha256
if not __debug__:
    raise RuntimeError("assertions required")
root=Path(__file__).resolve().parent
P=runpy.run_path(str(root/"picker.py"))
options, choose, starts, long_run = [P[x] for x in ("options", "choose", "starts", "long_run")]
rng=random.Random(567923)
for w,k in P["DIGESTS"]:
    m=w+k-1
    path=root/f"pairs-{w}-{k}.bin"
    ref=None
    if "--compare" in sys.argv:
        ref=path.read_bytes()
        assert len(ref)==1<<m
    for u in range(2**m if m==16 else 20000):
        a=u if m==16 else rng.randrange((1<<m)-1)
        if a==(1<<m)-1:continue
        low=rng.randrange(3)
        alphabet="ACGT"
        x="".join(alphabet[low] if v=="0" else rng.choice(alphabet[low+1:]) for v in format(a,f"0{m}b"))
        I=options(x,w,k)
        assert 0<=I[0]<=I[-1]<w
        if ref is not None:assert I[0]*16+I[-1]==ref[a]
        assert choose(x,w,k)==min(I,key=lambda j:long_run(x[j:j+k]))
    for y in ["A"*80,"TTTTTTG"*12,"GCTACGT"*10]+["".join(rng.choices("ACGT",k=1500)) for i in range(6)]:
        for score in [long_run, lambda z:z, lambda z:z.count("A"), lambda z:-len(set(z))]:
            seen=list(starts(y,w,k,score))
            assert seen[0]<w and seen[-1]>=len(y)-m
            assert all(0<b-a<=w for a,b in zip(seen,seen[1:]))
    print((w,k),"reader and stream checks passed")

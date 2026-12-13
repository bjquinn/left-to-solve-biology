"""Independent inclusion-exclusion check of the 9-mer repeat counts."""
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parent
@lru_cache(None)
def joined(events):
    if not events:return 0
    t=events&-events
    return joined(events-t)|(15<<(t.bit_length()-1))
@lru_cache(None)
def avoids(ones,events):
    # A run event identifies four edges in a line graph. The rank of the
    # equalities for a set of events is the number of distinct edges.
    total=0
    s=events
    while True:
        r=ones-joined(s).bit_count()
        if r<0:raise ValueError(r)
        total+=(-1)**s.bit_count()*sum(j**r for j in range(4))
        if not s:return total
        s=(s-1)&events
def run():
    seed=(root/'seed-8-9.bin').read_bytes()
    options=(root/'options-8-9.bin').read_bytes()
    A=B=0
    for u in range(65535):
        flags=[(u>>(11-i))&31 for i in range(12)]
        certain=sum(1<<i for i,x in enumerate(flags) if x==0)
        possible=sum(1<<i for i,x in enumerate(flags) if x==31)
        def clean(d):
            return 0 if certain&d else avoids(u.bit_count(),d&possible)
        a=31<<(options[u]>>4)
        b=31<<(options[u]&15)
        A+=clean(31<<seed[u])
        B+=clean(a)+clean(b)-clean(a|b)
    out=(4**16-A,4**16-B)
    if out!=(78992294,73724118):raise ValueError(out)
    print("inclusion-exclusion",out)
if __name__=="__main__":run()

"""Verify the new bounds using exact dynamic programming. Python 3.10+."""
from pathlib import Path
from gzip import decompress
import json

HERE = Path(__file__).resolve().parent
TABLE = (HERE.parent/"binary-optimum"/"offsets.bin").read_bytes()
SPECIAL = 18725


def load(b):
    raw = decompress((HERE/f"price-{b}.json.gz").read_bytes())
    label,unit,price,rows = json.loads(raw)
    assert label==b and type(unit)==type(price)==int and price>unit>0
    assert unit=={2:18432,3:78732}[b]
    assert price=={2:7621632,3:50795262}[b]
    table = {}
    for u,a in rows:
        assert type(u)==int and 0<u<65535 and u not in table
        assert len(a)==15 and all(type(z)==int for z in a)
        a.insert(TABLE[u],0)
        table[u]=a
    return unit,price,table


def values(u,hidden,b,unit,table):
    if u not in table:
        return [0]*16
    a=table[u]
    if hidden==0:
        return [b*z for z in a]
    return [0 if j==TABLE[u] else unit-z for j,z in enumerate(a)]


def minimum(rows, rate):
    # Fix the first offset; minimize along 16 edges and close the walk.
    # If the new offset is j, predecessors 0..j cause one charge and
    # j+1 causes none. Higher predecessors are forbidden.
    result = None
    for start in range(16):
        infinity = sum(max(map(abs, r)) for r in rows)*3 + 50*rate + 1
        cost = [infinity]*16
        cost[start] = rows[0][start]
        for row in rows[1:]:
            cost.append(infinity)
            prefix = infinity
            updated = []
            for j in range(16):
                prefix = min(prefix, cost[j])
                updated.append(row[j] + min(prefix + rate, cost[j+1]))
            cost = updated
        close = min(cost[:start+1]) + rate
        if start != 15:
            close = min(close, cost[start+1])
        result = close if result is None else min(result, close)
    return result


def verify(b):
    unit,price,table=load(b)
    windows=sum(b**u.bit_count() for u in table)
    assert len(table)=={2:12891,3:8465}[b]
    assert windows=={2:2365060,3:50712633}[b]
    assert len(TABLE)==65536 and max(TABLE)<16
    assert TABLE[32767]==0 and TABLE[65534]==15
    # Check the per-window combination, counting one completion at
    # the minimum and b separate completions by a larger letter.
    for u in range(65536):
        x=values(u,0,b,unit,table)
        y=values(u,1,b,unit,table)
        assert x[TABLE[u]]==y[TABLE[u]]==0
        for j in range(16):
            assert x[j]+b*y[j]==(b*unit if u in table and j!=TABLE[u] else 0)
    negative=0
    active=0
    seen=set()
    rings=0
    root=0
    touched=set()
    total=0
    for word in range(1,131071):
        if word in seen:
            continue
        x=word
        offsets=[]
        rows=[]
        for _ in range(17):
            assert x not in seen
            seen.add(x)
            v=x%65536
            offsets.append(TABLE[v])
            rows.append(values(v,x//65536,b,unit,table))
            x=2*v+x//65536
        assert x==word
        rings+=1
        adv=[1+y-z for z,y in zip(offsets,offsets[1:]+offsets[:1])]
        assert min(adv)>=0 and sum(adv)==17
        count=sum(a>0 for a in adv)
        assert count==2+int(word==SPECIAL)
        root+=count-2
        total+=count*b**word.bit_count()
        if all(min(r)>=0 for r in rows) and count==2:
            continue
        # This class belongs to H. Audit the full inequality, allowing
        # every closed forward walk, even with repeated window masks.
        active+=1
        negative+=any(min(r)<0 for r in rows)
        assert minimum(rows,b*price)==b*price*count,word
        for i in range(17):
            touched.add(x%65536)
            x=2*(x%65536)+x//65536
    assert len(seen)==131070 and rings==7710 and root==1
    assert total==2*((b+1)**17-b**17-1)//17+b**6
    assert set(table)<=touched
    assert not {0,65535} & touched
    smallest=(price+unit-1)//unit
    full=((b**6-b)*price+unit-1)//unit
    print("Layer",b,"masks",len(table),"tested decisions",windows)
    print("Active circles",active,"negative",negative,"incident masks",len(touched))
    print("One saving needs",smallest,"full layer needs",full)
    return smallest,full


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert verify(2)==(414,25637)
    assert verify(3)==(646,468391)
    print("All closed forward walks and both bounds verified.")

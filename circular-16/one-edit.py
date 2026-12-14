"""A single edit outside all six-block schedules. Python 3.10+."""
from itertools import combinations
from pathlib import Path

root = Path(__file__).resolve().parent
T = (root.parent/"binary-optimum"/"offsets.bin").read_bytes()


def mask(w):
    a = min(w)
    return int("".join("0" if x==a else "1" for x in w),2)


def rotations(v):
    return {v[i:]+v[:i] for i in range(len(v))}


def incident(w):
    yield from ((w,w[1:]+a) for a in "ACGT")
    yield from ((a+w[:-1],w) for a in "ACGT" if a+w[:-1]!=w)


def main():
    edit = "AAAACCCCCCCCGGGG"
    def old(w):
        return T[mask(w)]
    def new(w):
        return 0 if w==edit else old(w)
    assert old(edit)==3 and new(edit)==0
    edges = list(incident(edit))
    assert len(edges)==len(set(edges))==8
    for f in (old,new):
        steps=[1+f(y)-f(x) for x,y in edges]
        assert min(steps)>=0 and max(steps)<=16
        assert sum(x>0 for x in steps)==5
        print(f.__name__,"offset",f(edit),"advances",*steps)
    for anchor in "ACG":
        v = edit.replace(anchor,"")
        k = len(v)
        assert k in (8,12)
        assert sum(x!=y for x,y in zip(v,v[1:]+v[:1]))==2
        assert 4 in [v.count(x) for x in set(v)]
        tests=0
        for cuts in combinations(range(1,k),5):
            ends=(0,)+cuts+(k,)
            lengths=[b-a for a,b in zip(ends,ends[1:])]
            assert len(lengths)==6 and min(lengths)>0
            # Verify a rotation in which every block is constant.
            assert any(all(len(set(u[a:b]))==1 for a,b in zip(ends,ends[1:]))
                       for u in rotations(v))
            tests+=1
        assert tests=={8:21,12:462}[k]
        for w in sorted(rotations(v)):
            it=iter(w)
            other="".join(x if x==anchor else next(it) for x in edit)
            if new(other)!=new(edit):
                print("Anchor",anchor,"block patterns",tests,"witness",other,new(other))
                break
        else:
            raise AssertionError("no differing rotation")
    print("Every old schedule fails on the three-letter support ACG.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()

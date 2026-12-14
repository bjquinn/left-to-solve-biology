"""Check a rule outside the earlier letter-count condition. Python 3.10+."""
from pathlib import Path
from itertools import permutations, product
from collections import Counter

root = Path(__file__).resolve().parent
T = (root.parent/"binary-optimum"/"offsets.bin").read_bytes()


def mask(w):
    a = min(w)
    return int("".join("0" if x==a else "1" for x in w),2)


def rotations(v):
    return {v[i:]+v[:i] for i in range(len(v))}


def fill(m,s):
    i = iter(s)
    return "".join("A" if c=="0" else next(i) for c in m)


def incident(w):
    yield from ((w,w[1:]+a) for a in "ACGT")
    yield from ((a+w[:-1],w) for a in "ACGT" if a+w[:-1]!=w)


def trial(m):
    if m[0]!="0" or m[-1]!="0":
        return
    patt = "CCCCGGGG"
    words = sorted(fill(m,v) for v in rotations(patt))
    changes = set(words)
    base = T[int(m,2)]
    edges = [e for w in words for e in incident(w)]
    if any(x in changes and y in changes for x,y in edges):
        return
    assert len(edges)==len(set(edges))==8*len(words)
    def costs(t):
        def g(w):
            return t if w in changes else T[mask(w)]
        adv = [1+g(y)-g(x) for x,y in edges]
        assert min(adv)>=0 or t!=base
        return sum(a>0 for a in adv) if min(adv)>=0 else None
    old = costs(base)
    for t in range(16):
        if t!=base and costs(t)==old:
            return words,t,old


def report(m):
    words,t,old = trial(m)
    base = T[int(m,2)]
    assert (base,t,old,len(words))==(6,15,32,8)
    print("Mask",m,"old",base,"new",t,"moves on affected shifts",old)
    print("Modified windows",*words)
    def mark(w):
        return t if w in words else T[mask(w)]
    for a in "ACG":
        for u in words:
            match = False
            for i,j in permutations(range(16),2):
                if a in (u[i],u[j]) or u[i]==u[j]:
                    continue
                s = list(u)
                s[i],s[j] = s[j],s[i]
                v = "".join(s)
                if mark(v)==mark(u):
                    continue
                assert Counter(u)==Counter(v)
                assert [x==a for x in u]==[x==a for x in v]
                assert 4<=u.count(a)<=13
                print("Anchor",a,u,mark(u),v,mark(v))
                match = True
                break
            if match:
                break
        else:
            raise ValueError("no witness")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    report("0000010011111110")

"""Check a rule outside the earlier circular-order condition. Python 3.10+."""
from pathlib import Path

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


# A zero denotes A. Read the other letters into the one slots.
# Edit all rotations of each short list. For the last list, edit one spelling.
EDITS = [
    ("0000000001001110","CCGG",10,15),
    ("0000010011111110","CCCCGGGG",6,15),
    ("0000000001011110","GCCTT",0,15),
    ("0011011111111110","CCCCGGGGTTTT",15,4),
]


def check():
    plan = {}
    for slots,letters,old,new in EDITS:
        assert len(slots)==16 and slots.count("1")==len(letters)
        assert T[int(slots,2)]==old!=new
        if len(letters)==12:
            # Four consecutive copies per letter never make seven.
            assert max((letters*2).count(z*7) for z in set(letters))==0
            group = {fill(slots,letters)}
        else:
            group = {fill(slots,v) for v in rotations(letters)}
        assert not set(plan).intersection(group)
        print("Mask",slots,"before",old,"after",new,"windows",len(group))
        plan.update({x:new for x in group})
    assert len(plan)==18
    shifts = {p for w in plan for p in incident(w)}
    assert len(shifts)==144
    assert all((u in plan)!=(v in plan) for u,v in shifts)

    def mark(w):
        return plan.get(w,T[mask(w)])

    def count(f):
        adv = [1+f(y)-f(x) for x,y in shifts]
        assert min(adv)>=0 and max(adv)<=16
        return sum(a>0 for a in adv)

    assert count(mark)==count(lambda w:T[mask(w)])==72
    print("144 affected shifts, 72 moves in each rule")
    for short,long,other in [(0,1,"CG"),(2,3,"CGT")]:
        m,w,_,_ = EDITS[short]
        comp = "CGCG" if short==0 else "GCTCT"
        assert sorted(w)==sorted(comp) and comp not in rotations(w)
        if short==2:
            for a in (w,comp):
                assert a[0]=="G" and a.count("G")==1 and a[-1]!=a[1]
        u,v = fill(m,w),fill(m,comp)
        assert mark(u)!=mark(v)
        print("Anchor A",u,mark(u),v,mark(v))
        m,w,_,_ = EDITS[long]
        u = fill(m,w)
        if len(w)==12:
            v = fill(m,w[1:]+w[:1])
            assert mark(u)!=mark(v)
            print("Anchor A at twelve",u,mark(u),v,mark(v))
        for a in other:
            s = u.replace(a,"")
            assert len(s)==12 and sum(b!=c for b,c in zip(s,s[1:]+s[:1]))<=6
            for t in sorted(rotations(s)):
                it = iter(t)
                v = "".join(x if x==a else next(it) for x in u)
                if mark(u)!=mark(v):
                    print("Anchor",a,u,mark(u),v,mark(v))
                    break
            else:
                raise ValueError("missing prior-model witness")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    check()

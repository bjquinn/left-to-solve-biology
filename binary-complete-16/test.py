"""Switches, ties and degeneracies. Standard library, assertions enabled."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from optimum import optimum, selector, RULES, PROFILES


def bracket(f,a,b):
    a,b=F(a),F(b)
    assert f(a)<0<f(b)
    for _ in range(80):
        c=(a+b)/2
        if f(c)<0:
            a=c
        else:
            b=c
    assert f(a)<0<=f(b)
    return a, b


def gamma(z):
    s=z*z+z
    return (s*(z**3-1)+1)/(2*(s-1))


def critical():
    al,ah=bracket(lambda x:x**3-4*x*x-5*x-3,5,6)
    def qg(x,z):
        return (2*x-1-z-z*z-z**3-z**4)*x-z**5-z**4-1
    lo,hi=F("1.28452553539"),F("1.28452553540")
    assert qg(al,lo)>0 and qg(ah,hi)<0
    assert hi**4+hi**3<al
    def middle(z):
        m=z**4+z**3
        return m*(m-z*z-2*z-1)-1
    def last(z):
        s=z*z+z
        g=gamma(z)
        return g*g-(3*s-1)*g-s
    lo2,hi2=F("1.34211659542"),F("1.34211659543")
    lo3,hi3=F("6.75007943798"),F("6.75007943799")
    assert middle(lo2)<0<middle(hi2)
    assert lo2**4+lo2**3>ah
    assert last(lo3)<0<last(hi3)
    print("All three critical ratios in brackets of width 1/10^11")
    return (al,ah),[(lo,hi),(lo2,hi2),(lo3,hi3)]


def switches(z,alpha,pairs):
    m=z**4+z**3
    s=z*z+z
    b=s*z**3+4
    find=lambda f:bracket(f,1,2*m+10)
    if z<=pairs[0][0]:
        return "APG",[(F(1),)*2,find(lambda x:x**3-2*x*x-(6+s+m)*x-b)]
    roots=[(F(1),)*2,alpha]
    if z<=pairs[1][0]:
        eta=find(lambda x:2*x*x-(1+s+m)*x-(b-3))
        assert m<eta[0]
        return "APQG",roots+[eta]
    if z<=pairs[2][0]:
        rho=find(lambda x:x*x-(s+1)*x-(b-3))
        assert rho[1]<m
        return "APQVG",roots+[rho,(m,m)]
    beta=find(lambda x:x*x-(3*s-1)*x-s)
    g=gamma(z)
    return "APQNVG",roots+[beta,(g,g),(m,m)]


def test():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    alpha,pairs=critical()
    zs={r for pair in pairs for r in pair}
    zs.update(1+F(i,128) for i in range(257))
    zs.update(3+F(i,16) for i in range(145))
    zs.update([F("1.000001"),F(13),F(100),F(10000)])
    count=0
    for z in sorted(zs):
        assert not any(a<z<b for a,b in pairs)
        seq,roots=switches(z,alpha,pairs)
        assert len(roots)+1==len(seq)
        left=F(0)
        for i,(a,b) in enumerate(roots):
            assert left<a<=b
            # One strict winner at the midpoint of each open interval.
            assert optimum(1,(left+a)/2,1,z).winners==seq[i]
            r=optimum(1,a,1,z)
            t=optimum(1,b,1,z)
            assert seq[i] in r.winners and seq[i+1] in t.winners
            if a==b:
                assert r.winners==seq[i:i+2]
            left=b
            count+=3
        assert optimum(1,left*2,1,z).winners==seq[-1]
        count+=1
    print("Exact switch comparisons",count,"ratios",len(zs))

    for x,z,name in [(F(1,2),7,'A'),(2,7,'P'),(10,7,'Q'),(168,7,'N'),
                     (200,7,'V'),(3000,7,'G')]:
        assert optimum(1,x,1,z).winners==name
        f=selector(1,x,1,z)
        g=selector(z,1,x,1)
        assert all(f(w)==g(w^65535) for w in range(65536))
        assert optimum(1,x,1,z).probability==optimum(3,3*x,3,3*z).probability
    for weights in [(1,0,1,2),(1,3,0,1),(0,4,1,7),(2,1,3,0)]:
        r=optimum(*weights)
        assert r.winners==RULES and r.probability==r.baseline/r.mass
    for weights in [(0,1,1,0),(-1,0,0,1),(1,1,-1,2)]:
        try:
            optimum(*weights)
        except ValueError:
            pass
        else:
            raise AssertionError(weights)
    assert all(17-2*j-e>0 for p in PROFILES.values() for j,e in p)
    print("Six strict winners, letter exchange and boundary cases passed")


def replay_all():
    """Replay new and inherited exclusions from a complete research checkout."""
    import subprocess
    here=Path(__file__).resolve().parent
    jobs=[
        ("six-exceptions","--alternating"),
        ("alternation-16","1 2-9 2-10-5 2-11-1 3-7 4-4"),
        ("unequal-16","two three edge four five border"),
        ("high-change-16","tail3 tail2 tail1 peak pair split carry last"),
        ("six-rules-16","linear constant minusone minustwo minusthree fourth threeones onetwo zeros bottom"),
        ("phase-16","residue"),
        (here.name,"first second third rise four six eleven ridge alone short raise2 raise3 raise4 raise5")
    ]
    count=0
    for folder,names in jobs:
        for name in names.split():
            result=subprocess.check_output(["node","replay.mjs",name],
                                           cwd=here.parent/folder,text=True)
            if not result.strip().endswith("Contradiction verified with string-based clause generation"):
                raise ValueError((folder,name))
            print("Verified",folder,name,flush=True)
            count+=1
    assert count==46
    print("All 46 finite exclusions verified")


if __name__=="__main__":
    test()
    if sys.argv[1:]==["--all"]:
        replay_all()
    elif sys.argv[1:]:
        raise SystemExit("Expected no arguments or --all")

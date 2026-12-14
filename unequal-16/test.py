"""Rational spot checks, including both sides of each asymptotic boundary."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scores import price_floor, bounds, priority, census


def verify(x,z,terms,root=None):
    x,z=F(x),F(z)
    v=price_floor(x,z)/x**5
    best=min(sum(k*x**(i-5)*z**j for (i,j),k in t) for t in terms)
    assert 0<v<=best
    if (z==1 or x<=z*z or (z>=3 and x<=2*z*z) or
        (z>=6 and x<=3*z*z) or x**3<=2*x**2+10*x+6):
        assert v==best,(x,z)
    if x>=z>=5:
        approx=min(4,3+3*z**2/x,2+z**4/x)
        assert approx-1/z<=v<=best<=approx+6/z,(x,z)
    if root is not None:
        assert x==root**4 and root>=5
        approx=min(4,3+3*z**2/x,2+z**4/x)
        assert approx-1/root<=v<=best<=approx+4/root,(x,z)
    return v==best


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    t=census()
    inputs=set()
    for z in map(F,[1,F(1001,1000),F(3,2),2,F(5,2),3,4,5,F(599,100),6,7,12,100,1000]):
        for x in [1,2,F(9,2),F(4511405,1000000),5,F(5096552,1000000),z,z*z,
                  2*z*z,3*z*z,z**4-3*z*z,z**4,2*z**4,10*z**5]:
            for a in [F(9999,10000),F(1),F(10001,10000)]:
                if x>0:
                    inputs.add((a*x,z))
    inputs.update((F(i,4),F(j,4)) for i,j in product(range(1,101),range(4,41)))
    for x,z in sorted(inputs):
        verify(x,z,t)
    print("Rational price comparisons",len(inputs))
    count=0
    for root in map(F,[5,F(501,100),6,10,30,100,1000]):
        for z in (1,2,4,root-1,root,root+1,root**2/2,3*root**2/5,
                  root**2,root**4,root**5):
            for factor in (F(9999,10000),F(1),F(10001,10000)):
                if z*factor>=1:
                    verify(root**4,z*factor,t,root)
                    count+=1
    print("Uniform approximation checks",count)
    # Reconstruct the last two layers with actual letters. In the
    # final pair every possible binary window is compared directly.
    for h in [F(1,3),1,2,F(5,2),4]:
        prob,pick=priority(4,h)
        r=bounds(1,h,h,1)
        from scores import HERE
        table=(HERE/r.table).read_bytes()
        for u in range(65536):
            word=[2+int(bit) for bit in format(u,"016b")]
            assert pick(word)==table[u]
        for tail in ([2]*16,[3]*16,[1,2,3,1]*4,[3,1]*8):
            for anchor in range(min(2,min(tail))):
                f=pick(tail)
                assert pick([anchor]+tail[:-1])==0
                assert pick(tail[1:]+[anchor])==15
                assert 0<=f<=15
    print("Last pair and boundary checks passed")

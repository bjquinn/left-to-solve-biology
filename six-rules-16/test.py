"""Boundary, exact price and branch checks. Standard library only."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from six import bounds, interval, switch, price_floor, bridge, high, ORDER, FILES


def bracket(p,lo,hi):
    lo,hi=F(lo),F(hi)
    assert p(lo)<0<p(hi)
    for _ in range(64):
        mid=(lo+hi)/2
        if p(mid)<=0:
            lo=mid
        else:
            hi=mid
    return lo,hi


def test():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    alpha=bracket(lambda x:x**3-4*x**2-5*x-3,5,6)
    grid=set()
    zs={F(12)+F(i,8) for i in range(129)}|{F(12000001,1000000),F(100),F(10000)}
    for z in sorted(zs):
        s=z*z+z
        beta=bracket(lambda x:x*x-(3*s-1)*x-s,3*z*z,3*s)
        gamma=switch(z)
        m=z**4+z**3
        assert 3*s<z**3/2<gamma<z**3<z**4+4<m
        exact=[F(1),gamma,m]
        for i,x in enumerate(exact):
            j=[0,3,4][i]
            assert interval(x,z)==ORDER[j]
            assert interval(x+F(1,10**10),z)==ORDER[j+1]
            assert interval(x-F(1,10**10),z)==ORDER[j]
        for j,(left,right) in enumerate([alpha,beta],1):
            assert interval(left,z)==ORDER[j]
            assert interval(right,z)==ORDER[j+1]
        for x in (1,*alpha,*beta,gamma,m,3*z*z,3*s,z**3/2,z**4+4,
                  z**3/(2-3/z),z**3/(2-1/z**2),z**3/(2-2/z**2),m+2*z):
            for factor in map(F,[F(99999,100000),1,F(100001,100000)]):
                grid.add((x*factor,z))
    for x,z in grid:
        s=z*z+z
        q=4*x+5+3/x
        b=bridge(x,z)
        v=high.cross(x,z)
        g=high.stair(x,z)
        costs=[x**3,x**2,q,b,v,g]
        assert costs.index(min(costs))==ORDER.index(interval(x,z))
        assert min(costs)*x**4==price_floor(x,z)>=high.price_floor(x,z)
        assert x*(b-q)==(3*s-1-x)*x+s
        assert x*(b-v)==2*(s-1)*(x-switch(z))
        assert v-g==x-z**4-z**3
        if 3*z*z<=x<=z**4+4:
            t=z**3/x
            assert (s+3)/x<1 and 2*x+6+s+z**3+z**4>=v
            assert 4*z*z>3*s+5 and z**3>3*s+5
            if t<=2:
                assert z**4/x>=F(99,100)
                assert 6+(2+t)*z*z>=v-3*x
                if 2-t>=3/z:
                    assert 3*z*z+5>=v-3*x
                else:
                    assert t>=F(7,4)
                    assert (1+t)*z*z+3*z+6>=min(b,v)-3*x
                    assert 3*z*z+(1+t)*z+5>=min(b,v)-3*x
    print("Exact price and branch comparisons",len(grid),"repeat ratios",len(zs))
    for z in map(F,[12,F(25,2),15,100]):
        for x in (1,switch(z),z**4+z**3):
            result=bounds(1,x,1,z)
            assert result.lower==result.upper
            assert result.costs.count(min(result.costs))>=2
    for z in (F(1),F(2),F(599,100),F(11999,1000)):
        for x in (1,2,5,100,3000):
            old=high.bounds(1,x,1,z)
            new=bounds(1,x,1,z)
            assert old.lower==new.lower<=new.upper<=old.upper
    print("Exact switches, ties and older intervals passed")


if __name__=="__main__":
    test()

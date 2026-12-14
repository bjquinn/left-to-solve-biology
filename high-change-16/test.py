"""Probe both sides of the proved regions with rational inputs."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import earlier, high, stair, cross, price_floor, bounds, three_floor


def test():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    points=set()
    levels={F(i,8) for i in range(8,81)}|{F(10001,10000),F(59999,10000),
             F(60001,10000),F(20),F(100),F(10000)}
    for z in levels:
        m=z**4+z**3
        for x in (F(1),F(9,2),F(4511405,1000000),F(5),z**2,2*z**2,
                  3*z**2,4*z**2,z**3,z**4,z**4+4,m-1,m,m+1,high(z),m+2*z,2*m):
            for d in (F(-1,10000),F(0),F(1,10000)):
                points.add((x+d,z))
                points.add((x*(1+d),z))
    sharp=0
    for x,z in sorted(points):
        assert x>0 and z>=1
        m=z**4+z**3
        lo=price_floor(x,z)
        old=earlier.price_floor(x,z)
        u=2*x+6+z+z**2+z**3+z**4+(4+z**6+z**7)/x
        mid=3*x+4+3*z+3*z**2+(3+2*z+z**2+2*z**3)/x
        g=stair(x,z)
        w=cross(x,z)
        best=x**4*min(x**3,x**2,4*x+5+3/x,u,mid,g,w)
        assert 0<old<=lo<=best,(x,z,old,lo,best)
        assert w-g==x-m and u-g==(z*z-1)*(z**4+z**5)/x
        if z==1 or x<=z*z or (z>=3 and x<=2*z*z) or (z>=6 and x<=3*z*z):
            assert lo==best
        if x>=high(z) or (z>=6 and x>=z**4+4):
            assert lo==best==x**4*min(g,w),(x,z,lo,best)
            sharp+=1
        if z>=6 and z**4+4<=x<=m+2*z:
            assert three_floor(x,z)>=w
    print("Rational comparisons",len(points),"in new exact regions",sharp)
    for z in [6,7,13,100]:
        m=z**4+z**3
        for shift in (-F(1,100000),F(0),F(1,100000)):
            x=m+shift
            r=bounds(1,x,1,z)
            assert r.lower==r.upper
            assert r.costs[6]-r.costs[5]==x**4*shift
    print("Switch, boundary and previous results verified")


if __name__=="__main__":
    test()

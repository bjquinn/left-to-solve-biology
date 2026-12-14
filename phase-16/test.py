"""Boundary, exact price and branch checks. Standard library only."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from phase import bounds, interval, transition, optimal_bridge, six, ORDER, FILES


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


def prices(x,z):
    return (x**3,x*x,4*x+5+3/x,six.bridge(x,z),six.high.cross(x,z),
            six.high.stair(x,z))


def inequalities(x,z):
    s=z*z+z
    m=z**4+z**3
    b=s*z**3+4
    u=4/x
    t=z**3/x
    p=z*t
    h=2-t
    _,_,q,n,v,g=prices(x,z)
    c=6+s+m
    assert m+2*z>=4+4*z+2*z*z+z**3
    assert v-g==x-m and x*(v-q)==(s+1-x)*x+s*z**3+1,(x,z,v,g,q)
    assert x*(n-q)==(3*s-1-x)*x+s
    assert x*(n-v)==2*(s-1)*(x-six.switch(z))
    if not 2*z*z<=x<=m+2*z:
        return
    assert p>F(7,10) and (s+3)/x<1
    assert min(x*x,5*x,4*x+6,(1+z)*x+10,(2+z)*x+8)>=q
    assert 2*x+c+min(z*(z-1),1+(z**5+1)/x,b/x)>=min(v,g)
    q,n,v=q-3*x,n-3*x,v-3*x
    assert z**3+7>=3*z*z+5
    if z<=4:
        assert 3*z*z+5>=min(v,q)
    else:
        assert 3*z*z+5>=n-3*z
    if t>=2:
        assert z>=4 and z**3+7>n
        assert min(4*z*z+4,3*z*z+4*z+1,3*s+5)>n
        assert 2*z*z>=2*z+6 and z>=3
        return
    assert 6+2*z*z+z*p>=v and 4*z*z+4>v
    assert 7+z*z+min(z*z*p,z*p+z*z*p**2,z*p+z*z*p**3,3*z*p)>=v
    assert z*min(p,p**2,p**3)>p+u
    assert z**3*min(p,p**2)>=4 and 3*(z-1)>=p+u
    r=(1+t)*z*z+3*z+4
    if h*z>=2+u:
        assert r>=v
    else:
        assert t>1 and r+min(2,z*t*t,z*t**3)>=min(n,v)
    if z<=4 or 3*z*z+5>=v:
        return
    assert t>2-3/z and t>F(5,4)
    assert h*z+t*t-1-t==1+h*(z-t-1)>=1
    assert 3*z*z+5+min(t*z*z,4*(z-1),2*(z-1)+t*z,
                       2*t*z,t*t*z)>=min(n,v)
    assert 3*z*z+(1+t)*z+5>=min(n,v)
    if 3*s+4<v:
        assert t>F(7,4)
        assert min(2*t,t*t,t**3)/z>=(s+3)/x
        assert min(2*t,t*t,t**3)/z**2>=(z+3)/x


def test():
    if not __debug__:
        raise SystemExit('Enable assertions.')
    alpha=bracket(lambda x:x**3-4*x**2-5*x-3,5,6)
    a,b=bracket(transition,F('6.75007943798'),F('6.75007943799'))
    print('Critical ratio bracket with denominator 10^11 passed')
    zs={F(3)+F(i,16) for i in range(161)}|{F(100),F(10000),F('6.75007943798'),
        F('6.75007943799'),F('6.750079438'),F('3.00000001'),F('4.00000001')}
    for z in (F(3),F(4)):
        assert (3-F(1,54))*(2-1/z-1/z**2)-z-1-4/z**4>0
        assert 3*(z-1)-z**2/2>=1
    grid=set()
    for z in sorted(zs):
        s=z*z+z
        m=z**4+z**3
        g=six.switch(z)
        beta=bracket(lambda x:x*x-(3*s-1)*x-s,3*s-1,3*s)
        rho=bracket(lambda x:x*x-(s+1)*x-s*z**3-1,2*z*z,m)
        assert transition(z)!=0 and (transition(z)>0)==(z>b)
        assert g<m and beta[1]<m
        assert interval(alpha[0],z)==1 and interval(alpha[1],z)==2
        if z>b:
            assert beta[1]<rho[0] and rho[1]<g
            assert interval(beta[0],z)==2 and interval(beta[1],z)==7
            assert interval(g,z)==7 and interval(g+F(1,10**13),z)==6
        else:
            assert g<rho[0] and rho[1]<beta[0]
            assert interval(rho[0],z)==2 and interval(rho[1],z)==6
        assert interval(m,z)==6 and interval(m+1,z)==5
        for x in (1,*alpha,*beta,*rho,g,m,2*z*z,3*z*z-F(1,6),3*z*z,
                  z**3/2,z**3/(2-3/z),z**3/(2-1/z**2),z**3/(2-2/s),
                  z**3/(2-2/z),z**4+4,m+2*z):
            for factor in (F(99999,100000),1,F(100001,100000)):
                grid.add((F(x)*factor,z))
    for x,z in grid:
        costs=prices(x,z)
        assert ORDER[costs.index(min(costs))]==interval(x,z)
        assert optimal_bridge(x,z)==(costs[3]==min(costs))
        assert six.price_floor(x,z)<=min(costs)*x**4
        inequalities(x,z)
    print('Exact price and branch comparisons',len(grid),'repeat ratios',len(zs))
    for z in (F(1)+F(i,64) for i in range(129)):
        assert transition(z)<0
        for x in (1,5,10,19,100,six.switch(z),z**4+z**3):
            assert not optimal_bridge(x,z)
            if z<3:
                assert bounds(1,x,1,z)==six.bounds(1,x,1,z)
    for z in (F(3),F(4),F(27,4),F(7),F(12),F(100)):
        for x in [F(1),z**4+z**3]+([six.switch(z)] if transition(z)>0 else []):
            r=bounds(1,x,1,z)
            assert r.lower==r.upper and r.costs.count(min(r.costs))>=2
    print('Exact switches, ties and older intervals passed')


if __name__=='__main__':
    test()

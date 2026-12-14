"""Exact phase diagram for z>=3. Python 3.10+ with the standard library."""
from fractions import Fraction as F
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'six-rules-16'))
import six
assert Path(six.__file__).resolve()==HERE.parent/'six-rules-16'/'six.py'

ORDER=six.ORDER
FILES=six.FILES
CASES=six.CASES+[
    (1,25,1,3),
    (1,26,1,3),
    (1,107,1,3),
    (1,108,1,3),
    (1,109,1,3),
    (3,1,26,1),
    (1,47,1,4),
    (1,48,1,4),
    (1,119,1,6),
    (1,120,1,6),
    (4,2500,1,27),
    (4,2501,1,27),
    (1,167,1,7),
    (1,168,1,7),
    (1,174,1,7),
    (1,175,1,7),
    (1,2743,1,7),
    (1,2744,1,7),
    (1,2745,1,7),
    (10000,15627570787,1,67501)]


def transition(z):
    """Sign of gamma - beta, via the quadratic for beta at gamma."""
    z=F(z)
    if z<1:
        raise ValueError('expected repeat ratio at least one')
    s=z*z+z
    g=six.switch(z)
    return g*g-(3*s-1)*g-s


def optimal_bridge(x,z):
    """Necessary and sufficient on the entire positive domain, including ties."""
    x,z=F(x),F(z)
    if x<=0 or z<1:
        raise ValueError('expected x>0 and z>=1')
    s=z*z+z
    return x*x>=(3*s-1)*x+s and x<=six.switch(z)


def interval(x,z):
    """Return table index in six.FILES, breaking ties by the diagram order."""
    x,z=F(x),F(z)
    if x<=0 or z<3:
        raise ValueError('interval requires x>0 and z>=3')
    if x<=1:
        return 0
    if x**3<=4*x*x+5*x+3:
        return 1
    s=z*z+z
    if x*x<=(3*s-1)*x+s and x*x<=(s+1)*x+s*z**3+1:
        return 2
    if optimal_bridge(x,z):
        return 7
    if x<=z**4+z**3:
        return 6
    return 5


def bounds(a,b,c,d):
    """Use the published bounds for z<3, and exact probabilities for z>=3."""
    a,b,c,d=map(F,(a,b,c,d))
    previous=six.bounds(a,b,c,d)
    x,z=b*c/min(a,d)**2,max(a,d)/min(a,d)
    if z<3:
        return previous
    i=interval(x,z)
    best=min(previous.costs)
    assert previous.costs[i]==best
    assert optimal_bridge(x,z)==(previous.costs[7]==best)
    assert previous.lower<=previous.upper
    return six.earlier.Result(previous.upper,previous.upper,FILES[i],previous.swap,
                              previous.mass,previous.baseline,previous.costs)


def selector(a,b,c,d):
    result=bounds(a,b,c,d)
    table=(six.HERE/result.table).read_bytes()
    mask=65535 if result.swap else 0

    def choose(u):
        if type(u)!=int or not 0<=u<65536:
            raise ValueError('expected a 16-bit integer')
        return table[u^mask]
    return choose


def check():
    if not __debug__:
        raise SystemExit('Enable assertions.')
    for weights in CASES:
        r=bounds(*weights)
        a,b,c,d=weights
        assert bounds(d,c,b,a)[:2]==r[:2]
        assert 0<r.lower<=r.upper<=1
        assert all(n.denominator==1 for n in (r.mass,r.baseline,*r.costs))
        print(','.join(map(str,weights)), 'mass',r.mass,'base',r.baseline,
              'extras',*r.costs,'table',r.table,'lower',r.lower,'upper',r.upper)
    for x,z,which in [(1,3,0),(5,3,1),(25,3,2),(26,3,6),(108,3,6),(109,3,5),
                      (167,7,2),(168,7,7),(174,7,7),(175,7,6),(2745,7,5)]:
        r=bounds(1,x,1,z)
        assert r.lower==r.upper and r.table==FILES[which]
        f=selector(1,x,1,z)
        g=selector(z,1,x,1)
        assert all(f(i)==g(i^65535) for i in range(65536))
    print('Both orders and letter exchange passed')


if __name__=='__main__':
    check()

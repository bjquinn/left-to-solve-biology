"""Forward sampling by run labels. Python 3.12, standard library only."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from pathlib import Path
from runpy import run_path


# Run labels are numbered starting at zero. All consecutive labels differ.
FOUR = frozenset('101 102 103 121 123 131 132 201 202 203 231 232 301 302 303 321'.split())


def require(ok):
    if not ok:
        raise ValueError('check failed')


def high(triple, q):
    a,b,c = triple
    if q == 4:
        return f'{a}{b}{c}' in FOUR
    return a < b


def two(w, mode, i, j):
    if mode:
        return i % w if j == i+1 and i >= w else j % w
    return i-1 if i < w and j-i < w else i % w


def pick(w, positions, modes):
    if not positions:
        return 0
    i = positions[0]
    if len(positions) == 1:
        return i % w
    j = positions[1]
    if len(positions) == 2:
        return two(w, modes[0], i, j)
    s = j-i
    t = positions[2]-j
    u = 2*w-s-t
    start = two(w, modes[0], u, u+s)
    end = two(w, modes[1], s, s+t)
    return min((i+start-u) % w, i+end)


def scan(word, q):
    """A window has 2w integers in 0,...,q-1. Stop at the third switch."""
    w,r = divmod(len(word),2)
    require(not r and w>=2 and q>=2)
    positions,labels = [],[word[0]]
    for i in range(1,2*w):
        if word[i] != word[i-1]:
            positions.append(i)
            labels.append(word[i])
            if len(positions) == 3:
                break
    return pick(w,positions,[high(labels[i:i+3],q) for i in range(len(labels)-2)])


def labels(q,h):
    for x in product(range(q), repeat=h+1):
        if all(a!=b for a,b in zip(x,x[1:])):
            yield x


def weights(q,h,mode=high):
    out = Counter()
    for x in labels(q,h):
        out[tuple(mode(x[i:i+3],q) for i in range(h-1))] += 1
    require(sum(out.values()) == q*(q-1)**h)
    return out


def turns(q,mode=high):
    m = weights(q,3,mode)
    require(m[False,True] == m[True,False])
    return Q(m[False,True],sum(m.values()))


def cubic(w,r):
    # R_3 minus w-1 exceptional triples and the other contributing rotations.
    return comb(2*w-1,2)+comb(w-1,2) - (w-1) - r*(3*comb(w-1,2)-(w-2))


def coefficients(w,q,mode=high):
    L = 2*w
    C = [Q(0)]*(L+1)
    for h in range(5):
        weight = weights(q,h,mode)
        denom = sum(weight.values())
        seen = [0]*(L+1)
        paid = [0]*(L+1)
        # Every extension after the first four changes has the same charge.
        for S in combinations(range(1,L+1),h):
            P = S[:-1] if S and S[-1]==L else S
            skip = int(bool(S) and S[0]==1)
            T = [i-1 for i in S[skip:]]
            count = 0
            for m,v in weight.items():
                a = pick(w,P,m)
                b = pick(w,T,m[skip:])
                require(0<=a<w and 0<=b<w and a<=1+b)
                count += v*(a!=1+b)
            free = L-S[-1] if h==4 else 0
            for k in range(free+1):
                seen[h+k] += comb(free,k)
                paid[h+k] += count*comb(free,k)
        for j in range(h,L+1 if h==4 else h+1):
            require(seen[j] == comb(L,j))
            C[j] = Q(paid[j],denom)
    require(C[:4]==[1,2,3*w-2,cubic(w,turns(q,mode))])
    return C


def rate(C,p):
    L = len(C)-1
    return sum(a*(1-p)**k*p**(L-k) for k,a in enumerate(C))


def floor_coefficients(w,q,p0):
    # Lines of Section 5 of the proof. This vector bounds the rate on the
    # specified interval. It need not bound all coefficients separately.
    L = 2*w
    theta = Q(q-2,(q-1)**2)
    lower = []
    for h in range(L+1):
        m=q*(q-1)**h
        lower.append(Q((m*comb(L,h)+w-1)//w,m))
    front = [1,2,3*w-2,theta*2*(w-1)**2 + (1-theta)*cubic(w,Q(1,2))]
    z0 = (1-p0)/p0
    require(1-2*(L-2)*z0 >= 0)
    margin = Q(1,q*(q-1)) + sum(min(0,lower[i]-front[i])*z0**(i-1) for i in [2,3])
    require(margin>0)
    print('First-departure margin for',q,'letters at',p0,margin)
    return front+lower[4:]


def main():
    w,q=15,4
    root = Path(__file__).resolve().parent.parent
    scan0 = run_path(str(root/'ordered-31'/'rules.py'))
    old = scan0['ordered_coeffs'](w,q)
    hist = list(map(int,(root/'optimal-31'/'markov.txt').read_text().splitlines()[1].split()))
    table = [Q(hist[30-i],4*3**i) for i in range(31)]
    B = coefficients(w,2)
    print('Binary width 15',*B)
    C = coefficients(w,q)
    print('Four-letter width 15',*C)
    print('Unnormalized charges',*(x*4*3**i for i,x in enumerate(C)))
    print('Third coefficients, switch-only, descent, new rule, universal floor',
          392,old[3],C[3],Q(7,9)*B[3]+Q(2,9)*392)
    require(turns(4)==Q(11,27))
    for name,D in [('table',table),('descent',old)]:
        g=[a-b for a,b in zip(C,D)]
        print('Difference signs vs',name,''.join('+' if x>0 else '-' if x<0 else '0' for x in g))
        print('Initial difference',*g[:6])
        lo,hi=0,10**15
        scale=hi
        require(g[3]<0 and all(x>0 for x in g[4:]))
        if name=='table':
            require(g[:3]==[0,Q(-1,2),Q(7,18)])
            require((2*g[2])**2<4*3*g[1]*g[3])
        else:
            require(g[:3]==[0,0,0])
        if rate(g,Q(0))>0:
            while hi-lo>1:
                mid=(lo+hi)//2
                if rate(g,Q(mid,scale))>0:
                    lo=mid
                else:
                    hi=mid
            require(rate(g,Q(lo,scale))>0>rate(g,Q(hi,scale)))
            require(lo=={'table':936132874549623,'descent':989778258311110}[name])
            print('Sign bracket',lo,hi)
    print('Repeat | uniform-optimal table | descent | three runs')
    for p in map(Q,['0','1/4','9/10','19/20','49/50','99/100','497/500','999/1000']):
        print(p,*(scan0['fmt'](rate(x,p)) for x in [table,old,C]),sep=' | ')

    for q,V in [(2,B),(4,C)]:
        lower = floor_coefficients(w,q,Q(199,200))
        print('Letters | repeat | universal lower | rule | gap')
        for p in map(Q,['199/200','999/1000','9999/10000']):
            lo,hi=rate(lower,p),rate(V,p)
            require(lo<=hi)
            print(q,p,*(scan0['fmt'](x) for x in (lo,hi,hi-lo)),sep=' | ')


if __name__=='__main__':
    main()

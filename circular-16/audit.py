"""Semantic checks of zero-hole flag clauses and the weighted budget."""
from pathlib import Path
import runpy
import sys


# The fourth column for table b includes the entire extra cost.
prices={
'a': [(1,), (0,1,6), (4,10,25), (0,15,90)],
'b': [(1,), (1,3,6,12), (0,4,24,48), (15,30,90)],
'c': [(1,), (1,3,6), (0,25,30), (0,30,90)]}


def inspect(label):
    filename=Path(__file__).with_name('obstruction.py')
    sys.argv=[str(filename),label]
    g=runpy.run_path(str(filename))
    cap=89
    flags=[g[c] for c in 'GHPQ']
    counter=g['counters']()
    # Read the actual generator. Check each item, implication and weight
    # against the printed table, then inspect the prefix-counter rows.
    wa=[]
    for x in flags[0]:
        r=x.bit_count()
        use=[d[x] for d in flags if x in d]
        t=prices[label][r-3][:len(use)]
        assert r!=6 or prices[label][r-3][-1]>cap
        assert len(use)==len(t)
        for j in range(1,len(use)):assert next(counter)==[-use[j],use[j-1]]
        for j,flag in enumerate(use):wa.append((flag,t[j]-(t[j-1] if j else 0)))
    first=g['AFTER']-len(wa)*cap
    assert sorted(y for y,cost in wa)==list(range(first-len(wa)+1,first+1))
    for row,(flag,cost) in enumerate(wa):
        end=first+row*cap
        assert 0<=cost<=cap
        for i in range(cost):assert next(counter)==[-flag,end+1+i]
        if row:
            for i in range(1,cap+1):
                assert next(counter)==[cap-end-i,end+i]
                assert next(counter)==[cap-end-i,-flag]+([end+i+cost] if i+cost<=cap else [])
    assert next(counter,None) is None
    # Each group has 17 mark bits followed by 30 prefix bits and, in
    # the extended version, another 15 prefix bits for a third mark.
    guards=g['protect']()
    after=g['AFTER']
    patterns=set()
    n=0
    for x in flags[1]:
        r=x.bit_count()
        use=[d[x] for d in flags if x in d]
        q=len(use)==4
        top=use[-1] if r<6 else None
        names={a:100+j for j,a in enumerate(use)}
        def norm(lit):
            a=abs(lit)
            return (1 if lit>0 else -1)*names.get(a,a-after)
        # There are 90 prefix clauses in the ordinary case. In table b
        # at lengths 4 and 5 add 15, 14 and 14 for the third-mark test,
        # propagation and fourth-mark exclusion respectively.
        group=tuple(tuple(norm(l) for l in next(guards)) for i in range(133 if q else 90))
        if (r,group) not in patterns:
            patterns.add((r,group))
            for mask in range(1,1<<17):
                count=mask.bit_count()
                k=min(len(use),count)
                for exc in ([True,False] if count<=2 else [True]):
                    cost=prices[label][r-3][min(count,len(prices[label][r-3]))-1] if exc else 0
                    if cost>cap:continue
                    assert cost==(prices[label][r-3][k-1] if exc else 0)
                    drop=bool(top and exc and k==len(use))
                    m=0 if drop else mask
                    state=(r,k if exc else 0,m)
                    # When the top flag suppresses the marks, all such
                    # subsets have the same auxiliary values.
                    if drop and mask!=(1<<k)-1:continue
                    tt={100+j for j in range(k) if exc}
                    tt.update(i+1 for i in range(17) if m>>i&1)
                    for j in range(15):
                        if m%(1<<(j+1)):tt.add(18+2*j)
                        if (m%(1<<(j+2))).bit_count()>=2:tt.add(19+2*j)
                        if q and (m%(1<<(j+3))).bit_count()>=3:tt.add(48+j)
                    for clause in group:
                        assert any((l>0)==(abs(l) in tt) for l in clause),(state,clause)
        # Check the individual selection clauses separately, including
        # the positions across the wrap from 16 to 0.
        s=format(x,'017b')*2
        for h in range(17):
            if s[h]=='1':continue
            index=int(s[h+1:h+17],2)*15
            for i in range(16):
                row=next(guards)
                expected={after+1+(h+i+1)%17}
                if i>0: expected.add(-index-i)
                if i<15: expected.add(index+i+1)
                if top:expected.add(top)
                assert set(row)==expected,(label,x,h,i,row,expected)
                n+=1
        after+=62 if q else 47
    assert after==g['M'] and next(guards,None)==None
    assert len(patterns)==3
    print(label,len(wa),'counter items,',n,'selection clauses,',len(patterns),'distinct local types')


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for name in prices:
        inspect(name)
    print('All local mark sets and costs checked.')

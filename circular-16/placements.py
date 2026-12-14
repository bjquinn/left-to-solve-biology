"""Shorter rotation tests. Standard Python 3.10+ with assertions enabled."""
from collections import defaultdict
from itertools import product
from math import comb

CUTS = {
    6: (0,1,2,3,4,5),
    7: (0,1,2,3,4,5,6),
    8: (0,1,3,4,6),
    9: (0,1,4,6),
    10: (0,1,4),
    11: (0,1,6),
    12: (),
}


def turn(w,i):
    return w[i:]+w[:i]


def spellings(w):
    return {turn(w,i) for i in range(len(w))}


def expand(u,k):
    return u[0]*(k-6)+u


def long_runs(w,m):
    # Count maximal runs of length at least m, allowing wraparound.
    return sum(v[0]!=v[-1] and v.startswith(v[0]*m)
               for v in (turn(w,i) for i in range(len(w))))


def profiles(r):
    # Record the one slots of each arc and any retained zero gaps.
    # A gap is indexed by the next one slot. If all three arcs have
    # ones, keep just one zero. Otherwise keep one zero in each arc
    # without ones. Restoring omitted holes cannot destroy a witness.
    for a in range(1,r+1):
        for b in range(r-a+1):
            c = r-a-b
            blocks = (range(a),range(a,a+b),range(a+b,r))
            if r==12:
                if b and c:
                    yield [(slots,[]) for slots in blocks]
            elif not b or not c:
                yield [(slots,[] if slots else [slots.start%r]) for slots in blocks]
            else:
                for i,arc in enumerate(blocks):
                    for gap in range(arc.start,arc.stop+1):
                        yield [(slots,[gap%r] if j==i else []) for j,slots in enumerate(blocks)]


def coverage():
    for r in range(7,13):
        usable = [i for i in CUTS[r-1] if i<r-5]
        tested = 0
        for profile in profiles(r):
            ok = set(range(r))
            for ones,gaps in profile:
                hit = {(slot-i)%r for slot in ones for i in usable}
                hit.update((gap-i)%r for gap in gaps for i in CUTS[r])
                ok.intersection_update(hit)
            assert ok,(r,profile)
            tested+=1
        print("Slots",r,"one offsets",*usable,"profiles covered",tested)


def check_gaps():
    # Consecutive one holes are at 0 and d. Up to five zeros lie
    # between them. A choice at hole i has lift in [i+1,i+16].
    cases = 0
    for d in range(1,7):
        for left in range(1,17):
            for right in range(d+1,d+17):
                if not 0<=right-left<=17:
                    continue
                if right-left==17:
                    assert 0<left<d
                    values = [left if i<left else (left+1 if i==left else right)
                              for i in range(d+1)]
                else:
                    last = max(0,right-17)
                    assert last<d and last<left
                    values = [left if i<=last else right for i in range(d+1)]
                    assert len({v%17 for v in values})==len({left%17,right%17})
                assert values[0]==left and values[-1]==right
                assert all(i+1<=v<=i+16 for i,v in enumerate(values))
                assert all(0<=y-x<=16 for x,y in zip(values,values[1:]))
                cases+=1
    print("Final-layer gap cases",cases)


def count(b):
    # Comparison counts are for one fixed support and a specified anchor.
    # Each row records windows involved and pair comparisons sufficient
    # to enforce equality by connecting the spellings in each group.
    letters = "012"[:b]
    seeds = ["".join(w) for w in product(letters,repeat=6) if len(set(w))==b]
    assert len(seeds)=={2:62,3:540}[b]
    totals = [0]*4
    for k in range(3,13):
        groups = defaultdict(list)
        if k<6:
            for u in product(letters,repeat=k):
                if len(set(u))==b:
                    groups[min(spellings("".join(u)))].append("".join(u))
        else:
            for seed in seeds:
                groups[min(spellings(expand(seed,k)))].append(seed)
        values = [0]*4
        for w,sources in groups.items():
            full = spellings(w)
            assert len(full)>=2
            n = len(full)
            values[0]+=n
            values[1]+=n-1
            if k==12:
                continue
            if k<=7 or long_runs(w,k-5)>=2:
                tested = full
            else:
                # The designated block lies in one maximal run. All
                # starting points in the run have overlapping cut sets.
                small = [{turn(expand(u,k),i) for i in CUTS[k]} for u in sources]
                tested = small[0].copy()
                for _ in small:
                    for part in small:
                        if part&tested:
                            tested.update(part)
                assert tested==set().union(*small)
                # The shorter choices must agree across the same sources.
                short = [{turn(expand(u,k-1),i) for i in CUTS[k-1]} for u in sources]
                shared = short[0].copy()
                for _ in short:
                    for part in short:
                        if part&shared:
                            shared.update(part)
                assert shared==set().union(*short)
            assert tested<=full and len(tested)>=2
            values[2]+=len(tested)
            values[3]+=len(tested)-1
        if k>=7:
            for j in range(k):
                output = set()
                for u in seeds:
                    v = expand(u,k)
                    physical = turn(v,(-j)%k)
                    assert physical[j:]+physical[:j]==v
                    assert physical not in output
                    output.add(physical)
                    if j==0:
                        for i in CUTS[k-1]:
                            if i<k-5:
                                assert turn(v,i+1)[:-1]==turn(expand(u,k-1),i)
        print("Other letters",b,"slots",k,"per mask",*values)
        totals = [x+y*comb(16,k) for x,y in zip(totals,values)]
    print("Per support with",b,"other letters",*totals)
    return totals


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    coverage()
    check_gaps()
    small,large = count(2),count(3)
    print("Four-letter totals",*[4*x+y for x,y in zip(small,large)])
    print("All placement and gap checks passed.")

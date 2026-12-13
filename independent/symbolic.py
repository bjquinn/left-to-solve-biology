"""Check the shift identities on a compressed table. Python 3, no external packages."""
import json
import sys
from collections import defaultdict
from pathlib import Path
from struct import unpack_from, iter_unpack

HERE = Path(__file__).resolve().parent
OLD = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'score-optimal'


def read(w, k):
    m = w+k-1
    raw = ((HERE if w==15 else OLD) / f'choice-{w}-{k}.dat').read_bytes()
    if w==15:
        assert raw[:4] == b'Q153'
        p, form, size = 4, '<II', 8
    else:
        assert raw[:8] == b'DPA1'+bytes([w,k,m,0])
        p, form, size = 8, '<HH', 4
    tree = []
    for _ in range(m):
        count, = unpack_from('<I',raw,p)
        p += 4
        layer = list(iter_unpack(form,raw[p:p+size*count]))
        assert count == len(layer)
        if tree:
            assert all(max(pair)<len(tree[-1]) for pair in layer)
        else:
            assert all(0 <= x//16 <= x%16 < w for pair in layer for x in pair)
        tree.append(layer)
        p += size*count
    assert p == len(raw) and len(tree[-1]) == 1
    return tree


def check(w,k):
    tree = read(w,k)
    m = len(tree)
    def value(bits):
        x = 0
        for i,b in enumerate(bits[::-1]):
            x = tree[-1-i][x][b]
        return x
    assert value([0]+[1]*(m-1)) == 0
    assert value([1]*(m-1)+[0]) == (w-1)*17
    assert value([1]*m)//16 == value([1]*m)%16

    # Look up aX, X0 and X1 simultaneously, reading X from right to left.
    # Coefficients in radix 2^32 count words by their number of ones.
    # An entire level has at most 2^30 strings, so no carries are possible.
    layer = {(0,*tree[-1][0]):1}
    states = 1
    for i in range(m-1,0,-1):
        nxt = defaultdict(int)
        tx,ty = tree[i], tree[i-1]
        for (u,v,z),poly in layer.items():
            for j in (0,1):
                key = tx[u][j],ty[v][j],ty[z][j]
                nxt[key] += poly << (32*j)
        layer = nxt
        states += len(layer)
    totals = ends = nodes = 0
    edges = calls = 0
    for (u,v,z),poly in layer.items():
        for bit,x in enumerate(tree[0][u]):
            a,b = divmod(x,16)
            ph = poly << (bit*32)
            totals += ph
            if a!=b:
                nodes += ph
            # The only flexible self-edge may be on the all-zero mask.
            zero = int(bool(ph & 1))
            if zero and a!=b:
                assert b<=1+z//16
                ends += 1
            branches = []
            for final_bit,y in enumerate((v,z)):
                c,d = divmod(y,16)
                assert a<=1+c and b<=1+d
                if a<=c:
                    edges += ph
                if ph == 1 and final_bit==0:
                    branches.append(False)  # constant word, same decision
                    continue
                # For every forward pair, a high choice at the head adds
                # one move and a high choice at the tail saves one.
                for old in {a,b}:
                    for new in {c,d}:
                        if old<=1+new:
                            assert int(old<=new)==int(a<=c)+(new!=c)-(old!=a)
                            calls += 1
                branches.append(b>1+c)
                if b>1+c:
                    assert a!=b and c!=d and b==1+d and a==1+c
            if branches:
                assert branches[0]==branches[1]
                if not branches[0] and a!=b:
                    ends += ph-zero

    def coeff(P):
        return [(P>>(32*i)) & (2**32-1) for i in range(m+1)]
    from math import comb
    assert coeff(totals)==[comb(m,i) for i in range(m+1)]
    # Each prefix has two completions. There are fewer than 2^32 contexts.
    assert sum(coeff(edges))==2+(2**(m+1)-2)//(m+1)*((m+w)//w)
    def weight(P):
        return sum(n*sum(b**j for b in range(4)) for j,n in enumerate(coeff(P)))
    print(json.dumps(dict(w=w,k=k,states=states,checks=calls,nodes=sum(coeff(nodes)),
          ends=sum(coeff(ends)),freeDNA=weight(ends),allDNA=weight(nodes),
          charges=sum(coeff(edges)),endsByOnes=coeff(ends)),separators=(',',':')),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for w,k in [(8,9),(3,16),(11,12),(14,15),(15,16)]:
        check(w,k)

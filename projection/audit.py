"""Separate check of the balanced splits by subset sums and interval overlaps."""
from pathlib import Path
import itertools
import json
import numpy as np

here = Path(__file__).resolve().parent
seed = (here.parent / "binary-optimum" / "offsets.bin").read_bytes()
stable = (here.parent / "stability" / "16-offset.bin").read_bytes()
exception = "GCCTCCCCCCCCTCCC"
alpha = "ACGT"
rows = json.loads((here/"counts.json").read_bytes())


def values(kind, c):
    if kind == "seed":
        return np.frombuffer(seed, np.uint8).astype(np.int64)
    offset = 65536*max(0, 2-alpha.index(c))
    return np.frombuffer(stable, np.uint8, 65536, offset).astype(np.int64)


def subset_sum(data, n):
    # Sum over all subsets of a fixed set of eligible sites.
    for i in range(n):
        z = data.reshape(-1, 2, 2**i)
        z[:, 1, :] += z[:, 0, :]
    return data


def masked(word, group):
    return int("".join('1' if c in group else '0' for c in word), 2)


def census(kind, split, n):
    groups = split.split('|')
    limit = (1<<n)-1
    index = np.arange(limit+1)
    sizes = np.array([bin(i).count("1") for i in range(limit+1)])
    result = np.zeros((limit+1, 16 if n==16 else 1), np.int64)
    for g, group in enumerate(groups):
        sites = index if g else limit-index
        for low in group:
            t = values(kind,low)
            assert t[32767]==0 and t[65534]==15
            larger = sum(c>low for c in groups[1-g])
            mass = larger**(n-sizes[sites])
            # Index K is the set where the actual minimum occurs.
            # With one occurrence lost from view, the pins force a charge.
            x = limit-index
            if n==16:
                out = t[x]
            else:
                out = (t[x & 65535] + 1 > t[x >> 1]).astype(np.int64)
            for j in range(result.shape[1]):
                data = (out==j).astype(np.int64) if n==16 else out.copy()
                data[0] = 0
                if low == min(group):
                    data = subset_sum(data, n)
                result[:,j] += data[sites]*mass
    if kind=='alternate':
        def old(word):
            m = min(word)
            return int(values(kind,m)[65535-masked(word,m)])
        def new(word):
            return 13 if word==exception else old(word)
        assert old(exception)==1
        if n==16:
            at = masked(exception,groups[1])
            result[at,1] -= 1
            result[at,13] += 1
        else:
            for letter in alpha:
                for z in (exception+letter,letter+exception):
                    def charge(rule):
                        step=1+rule(z[1:])-rule(z[:-1])
                        assert step>=0
                        return int(step>0)
                    result[masked(z,groups[1]),0]+=charge(new)-charge(old)
    return result


def check(kind, split):
    h = census(kind,split,16)
    assert h.min()>=0 and np.all(h.sum(axis=1)==65536)
    actual = census(kind,split,17)[1:-1,0]
    assert actual.min()>=0 and actual.max()<=131072
    # Each sorted window entry occupies two ranks per context.
    right = np.cumsum(2*h, axis=1)
    left = right - 2*h
    words = np.arange(1,131071)
    u,v = words >> 1, words & 65535
    assert np.all(right[u,1:]>=right[v,:15])
    overlap = np.minimum(right[u,1:],right[v,:15])-np.maximum(left[u,1:],left[v,:15])
    sorted_cost = 131072-np.maximum(0,overlap).sum(axis=1)
    paired = sorted_cost-actual
    assert paired.min()>=0 and paired.sum()>=130280
    record = next(r for r in rows if r['kind']==kind and r['split']==split)
    baseline=2*(4**17-2*2**17)//17
    assert int(paired.sum())==record['paired']
    assert int(actual.sum())==record['mixedExtra']+baseline
    assert int(sorted_cost.sum())==record['projectionExtra']+baseline
    print(kind,split,'paired',int(paired.sum()),'positive masks',int((paired>0).sum()),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise ValueError("enable assertions")
    for kind, split in itertools.product(("seed","stable","alternate"),("AC|GT","AG|CT","AT|CG")):
        check(kind,split)

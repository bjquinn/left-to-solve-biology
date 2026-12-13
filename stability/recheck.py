"""Independent NumPy scan of complete encoded assemblies. Requires observed.json."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np

HERE = Path(__file__).resolve().parent
N = 1 << 16
EXPECTED = {
    'ce11': '12c8c138977ccc09348fafde1b65582fe1d0267441cd6c369113767d923589ba',
    'dm6': '0ba1db1822d5f5224420434a2da7c8794b5747cdb3b7c4900fd1211197a03caa',
}


def table(w, kind):
    f = "seed-8-9.bin" if w == 8 else "binary-optimum/offsets.bin"
    seed = (HERE.parent / f).read_bytes()
    if kind == 'seed':
        buf = seed*4
    else:
        b = (HERE / (str(w)+'-'+kind+'.bin')).read_bytes()
        buf = b[2*N:] + b[N:2*N] + b[:N] + seed
    return np.frombuffer(buf, dtype='u1')


def bits(where):
    # Each 16-bit string is a slice of three consecutive packed bytes.
    a = np.pad(np.packbits(where).astype('u4'), (0, 2))
    words = (a[:-2] << 16) | (a[1:-1] << 8) | a[2:]
    out = np.empty(len(where)-15, dtype='u4')
    for skip in range(8):
        target = out[skip::8]
        target[:] = (words[:len(target)] >> (8-skip)) & 65535
    return out


def make_index(z):
    codes = np.full(len(z)-15, 3*N, dtype='i4')
    for a in (2,1,0):
        mask = bits(z == a)
        t = mask != 0
        codes[t] = (a+1)*N - 1 - mask[t]
    return codes


def score(masses, t, w):
    # Substitute each of the four symbols, excluding the input base.
    # For a higher input symbol distribute its mass equally over possible
    # originals. Each original has the same number of equivalent edits.
    idx = np.flatnonzero(masses)
    a, mask = idx >> 16, idx & 65535
    count = masses[idx]
    before = t[idx]
    results = np.zeros(3, dtype='i8')
    for pos in range(16):
        bit = 32768 >> pos
        inside = (before <= pos) & (pos < before + 17-w)
        higher = mask & bit != 0
        for dest in range(4):
            smaller = dest < a
            same = dest == a
            # Count only the unseen original letter group's other b-1
            # alternatives. We may skip the lowest of those b labels.
            skipped = np.where(higher, dest == a+1, dest == a)
            special = (dest > a) & (mask == 65535-bit)
            keep = ~skipped & ~special
            new = np.where(smaller, pos % w,
                           np.where(same, t[idx & ~bit], t[idx | bit]))
            moved = new != before
            for i, condition in enumerate((keep, keep & moved, keep & (moved | inside))):
                results[i] += count[condition].sum()
    return results


def scan(z, rows):
    specs = [(r['w'], table(r['w'], r['kind'])) for r in rows]
    last = [-1]*len(rows)
    amounts = np.zeros((len(rows),3), dtype='i8')
    emitted = [0]*len(rows)
    masses = np.zeros(4*N, dtype='i8')
    segments = 0
    for start in range(0, len(z)-15, 2**20):
        a = z[start:start+2**20+15]
        valid = bits(a > 3) == 0
        idx = make_index(a)
        masses += np.bincount(idx[valid], minlength=4*N)
        segments += np.count_nonzero(valid & ~np.r_[last[0] >= 0, valid[:-1]])
        for s, (w,t) in enumerate(specs):
            p = np.where(valid, t[idx].astype('i2'), -1)
            prior = np.r_[last[s], p[:-1]]
            assert np.all((p < 0) | (prior <= p+1))
            emitted[s] += np.count_nonzero(valid & (p+1 != prior))
            last[s] = int(p[-1])
        # Directly reconstruct the exceptional edited windows where the
        # only copy of the minimum disappears.
        zero = 65535 - (idx & 65535)
        where = np.flatnonzero(valid & ((zero & (zero-1)) == 0))
        if not len(where):
            continue
        windows = a[where[:,None] + np.arange(16)]
        least = windows.min(axis=1)
        site = windows.argmin(axis=1)
        for replacement in range(1,4):
            take = least < replacement
            y = windows[take].copy()
            if not len(y):
                continue
            y[np.arange(len(y)), site[take]] = replacement
            new_min = y.min(axis=1)
            pair = np.packbits(y != new_min[:,None], axis=1)
            newer = (new_min.astype('i4') << 16) + 256*pair[:,0].astype('i4') + pair[:,1]
            for s, (w,t) in enumerate(specs):
                old = t[idx[where[take]]]
                assert np.all(old == site[take] % w)
                amounts[s] += [len(y), np.count_nonzero(t[newer] != old), len(y)]
    for i, (w,t) in enumerate(specs):
        r = rows[i]
        ans = amounts[i] + score(masses, t, w)
        assert segments == r['segments'] and masses.sum() == r['windows']
        assert emitted[i] == r['positions']
        assert tuple(ans) == (r['checks'], r['offset'], r['fragment']), (r,ans)
    print(rows[0]['name'], rows[0]['orientation'], int(masses.sum()),
          'windows, all',len(rows),'rules agree', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError("enable assertions")
    data = json.loads((HERE/'observed.json').read_text())
    assert len(data) == 20
    for name, digest in EXPECTED.items():
        z = np.memmap(HERE.parent/'reference-evaluation'/(name+'.codes'), mode='r', dtype='u1')
        assert sha256(z).hexdigest() == digest
        for orientation in ('reference','reverse'):
            selected = [r for r in data if r['name']==name and r['orientation']==orientation]
            assert len(selected)==5
            material = z if orientation=='reference' else np.where(z[::-1]<4,z[::-1]^3,z[::-1])
            scan(material, selected)

"""Check the substitution optima using local tables and feasible integral flows."""
from pathlib import Path
import lzma
import struct
import sys
import json

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from model import N, SOURCE, SINK, METHODS, graph, targets, seed
from picker import tables


def evaluate(w, t, b):
    # Count both directions. A change introducing a lower letter is
    # counted together with the reverse move removing a unique minimum.
    total = offset = fragment = 0
    k = 17 - w
    for x in range(N-1):
        mult = b**x.bit_count()
        if not mult:
            continue
        p = t[x]
        for j in range(16):
            bit = 32768 >> j
            q = j % w
            total += 2*(3-b)*mult
            offset += 2*(3-b)*mult*(q != p)
            assert q <= j < q + k
            fragment += 2*(3-b)*mult
            y = x ^ bit
            if y == N-1:
                continue
            if x & bit:
                # Alternative larger letters keep this particular rule's
                # choice. A change inside its sample still changes the text.
                total += (b-1)*mult
                fragment += (b-1)*mult*(p <= j < p+k)
                moves = mult
            else:
                moves = mult*b
            total += moves
            offset += moves*(p != t[y])
            fragment += moves*(p != t[y] or p <= j < p+k)
    return total, offset, fragment


def flow_value(edges, raw, start):
    current = [0]*(N+2)
    end = start + 8*len(edges)
    assert end <= len(raw)
    for (u, v, c), (amount,) in zip(edges, struct.iter_unpack("<Q", raw[start:end]), strict=True):
        assert 0 <= amount <= c
        current[u] += amount
        current[v] -= amount
    assert not any(current[:N]) and current[SOURCE] == -current[SINK] >= 0
    return current[SOURCE], end


def density(w, t, b):
    # When a sole minimum disappears, replace the all-ones position
    # arbitrarily. The adjacent charges are unchanged by endpoint pins.
    assert t[32767] == 0 and t[65534] == w-1
    assert all(t[65535-(32768>>j)] == j % w for j in range(16))
    charged = contexts = 0
    for x in range(131071):
        diff = 1 + t[x % N] - t[x//2]
        assert diff >= 0
        wt = b**x.bit_count()
        contexts += wt
        charged += wt*(diff > 0)
    return contexts, charged


def main():
    if not __debug__:
        raise ValueError("enable assertions")
    reports = []
    for w in (8, 16):
        original = seed(w)
        low, high = targets(w)
        assert all(l <= s <= h for s,l,h in zip(original,low,high))
        for j in range(16):
            m = 65535-(32768>>j)
            assert low[m] == high[m] == j % w
        assert sum(a != z for a, z in zip(low, high)) == {8:13686, 16:11955}[w]
        if w == 16:
            assert all(not (x & (32768 >> p)) for x in range(N-1)
                       for p in (low[x], high[x]))
            bad = "00100100100100101"*2
            for j, target in ((0, 3), (2, 9), (8, 0)):
                u = int(bad[j+1:j+17], 2)
                assert low[u] == high[u] and (j+1+low[u]) % 17 == target
        for x in range(1, 2*N-1):
            if x.bit_count() == 16:
                continue
            s = format(x, "017b")*2
            if any(s[i:i+17] < s[:17] for i in range(1, 17)):
                continue
            direct = {(i + original[int(s[i:i+16], 2)]) % 17 for i in range(17)}
            assert len(direct) == (3 if w == 8 or x == 18725 else 2)
        flexible = sum(sum(b**x.bit_count() for b in range(4)) for x in range(65535)
                       if low[x] != high[x])
        if w == 8:
            import runpy
            choices = runpy.run_path(str(ROOT.parent/"score-optimal"/"picker.py"))["options"]
            for u in range(N-1):
                options = choices(format(u, "016b").translate(str.maketrans("01","AC")))
                assert options[0] == low[u] and options[-1] == high[u]
        print("width", w, "flexible windows", flexible, flush=True)
        for name in ["seed"] + [m for width, m in METHODS if width == w]:
            raw = b""
            used = 0
            if name != "seed":
                raw = lzma.decompress((ROOT / f"{w}-{name}.xz").read_bytes())
                data = tables(w, name)
            contexts = charged = total = offset = fragment = 0
            checks = []
            for b in range(4):
                t = original if name == "seed" or b == 0 else data[(b-1)*N:b*N]
                assert all(a == l or a == h for a,l,h in zip(t,low,high))
                assert t[0] == original[0]
                n, c = density(w, t, b)
                contexts += n
                charged += c
                trials, pos, seq = evaluate(w, t, b)
                total += trials
                offset += pos
                fragment += seq
                if b and name != "seed":
                    constant, edges = graph(w, name, b, low, high)
                    value, used = flow_value(edges, raw, used)
                    assert constant + value == (pos if name == "offset" else seq)
                    checks.append([b, len(edges), constant, value])
            assert used == len(raw)
            assert contexts == 4**17 and total == 48*4**16
            assert charged == {8:3031741624,16:2021161878}[w]
            obj = dict(w=w, kind=name, charged=charged, trials=total, offset=offset,
                       fragment=fragment, flexible=flexible, certificates=checks)
            print(json.dumps(obj), flush=True)
            reports.append(obj)
    if (ROOT / "uniform.json").exists():
        assert reports == json.loads((ROOT/"uniform.json").read_text(encoding="utf-8"))
    print("All tables and flow bounds agree.")


if __name__ == "__main__":
    main()

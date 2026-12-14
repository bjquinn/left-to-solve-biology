"""Check the width-16 refresh formula with exact integer transition weights."""
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

module = run_path(str(Path(__file__).with_name("repeat.py")))
T, N = module["T"], module["N"]


def classify():
    flips, signs = module["linear_terms"]()
    # No two masks affected by either sign can interact.
    assert not any((2*u+bit) % N in signs for u in signs for bit in (0, 1))
    for u, x in flips.items():
        if u == 0:
            continue
        inc = [(x >= T[u//2+g*(N//2)]) - (T[u] >= T[u//2+g*(N//2)])
               for g in (0, 1)]
        assert inc[0]-inc[1] == signs.get(u, 0)
    # Ties and forwardness are the same for additional tested alphabet sizes.
    for b in [4, 5, 7, 15]:
        assert module["base"]["options"](b) == flips
    return flips, signs


def weights(w, rho):
    # Return integer initial weights, transition weights, and their denominators.
    total = sum(w)
    v, d = rho.numerator, rho.denominator
    step = total*d
    P = [[int(x == y)*v*total + (d-v)*a for y,a in enumerate(w)]
         for x in range(len(w))]
    for x,row in enumerate(P):
        assert min(row) >= 0 and sum(row) == step
        for y,val in enumerate(row):
            assert w[x]*val == w[y]*P[y][x]
    return P, total, step


def count(w, rho, A):
    P, total, step = weights(w, rho)
    denom = total*step**16
    mass = before = after = 0
    for m in range(len(w)):
        # Sum over symbols at or above m. Below m the path is discarded.
        groups = [[m], list(range(m+1, len(w)))]
        block = []
        for group in groups:
            rows = {tuple(sum(P[x][y] for y in target) for target in groups)
                    for x in group}
            assert len(rows) <= 1
            block.append(next(iter(rows), (0, 0)))
        prefix = [sum(w[x] for x in g) for g in groups]
        for _ in range(16):
            prefix = [value*c for j,value in enumerate(prefix) for c in block[j % 2]]
        for t,value in enumerate(prefix[:-1]):
            # The all-ones path never visits m and is counted at its own minimum.
            if not value:
                continue
            mass += value
            u, z = t//2, t % N
            if N-1 in (u,z):
                before += value
                after += value
            else:
                assert T[u] <= T[z]+1 and A[u] <= A[z]+1
                before += value*(T[u] <= T[z])
                after += value*(A[u] <= A[z])
    assert mass == denom
    return F(before,denom), F(after,denom)


def gain(w, rho, edits):
    result = F(0)
    for m in range(len(w)-1):
        a, b = F(w[m],sum(w)), F(sum(w[m+1:]),sum(w))
        x, y = (1-rho)*a, (1-rho)*b
        for mask in edits:
            s = f"{mask:016b}"
            k, j = s.count("1"), s.count("01")
            assert s[0] == "0" and s[-1] == "1"
            result += a*(rho+x)**(16-k-j)*y**j*x**(j-1)*(rho+y)**(k-j)
    return abs(rho)*result


def mixture(T, flips, signs):
    # Choose one of two symmetric chains once for the entire string.
    # Four symbols, both chains uniform at the initial position.
    import itertools
    def score(s):
        return (11*4**s - 4**(15-s)) * F(1, 120*5**s*15**(15-s))
    def offset(word):
        u = int("".join("0" if a == min(word) else "1" for a in word), 2)
        s = sum(x == y for x,y in zip(word, word[1:]))
        if u not in signs:
            assert u not in flips
            return T[u]
        c = signs[u]*score(s)
        assert c
        return flips[u] if c < 0 else T[u]
    for s in range(16):
        direct = sum((p-h)*p**s*h**(15-s)/8
                     for p in [F(1,5),F(4,5)] for h in [(1-p)/3])
        assert score(s) == direct and (direct < 0) == (s <= 6)
    for x,y in itertools.combinations("ABCD", 2):
        if x == "A":
            z,t = sorted(set("BCD")-{y})
            left = "A"*4 + y*4 + z*4 + t*4
            right = "A"*4 + y*4 + (z+t)*4
            result = (3,0)
        else:
            z, = set("BCD")-{x,y}
            left = "A"*4 + z*4 + x*4 + y*4
            right = z*4 + "A"*4 + x*4 + y*4
            result = (3,4)
        assert sorted(left) == sorted(right) == sorted("ABCD"*4)
        assert all((a == k) == (b == k) for a,b in zip(left,right) for k in (x,y))
        assert (offset(left),offset(right)) == result
        print("Visible", x+y, left, right, "forced offsets", *result)

    # Count fillings by last symbol and number of repeats.
    words = 0
    full, grouped = F(0), F(0)
    for u,sign in signs.items():
        for b in (1,2,3):
            hist = {(0,0):1}
            for bit in f"{u:016b}"[1:]:
                new = {}
                for (x,s),count in hist.items():
                    for y in ([0] if bit == "0" else range(1,b+1)):
                        key = (y,s+int(x == y))
                        new[key] = new.get(key,0)+count
                hist = new
            assert sum(hist.values()) == b**u.bit_count()
            words += sum(hist.values())
            costs = [count*sign*score(s) for (_,s),count in hist.items()]
            full -= sum(min(0,c) for c in costs)
            grouped -= min(0,sum(costs))
    assert full > grouped > 0
    print("Words on the nine masks", words)
    print("Best reduction using minimum and mask", grouped, float(grouped*10**6))
    print("Best reduction using repeat count too", full, float(full*10**6))


def check():
    flips, signs = classify()
    mixture(T, flips, signs)
    print("Both sign classes are mutually nonadjacent")
    for w in ([7,3], [1,2,3,4], [1,2,1,2,1,3]):
        for rho in (F(-1,10), F(0), F(1,5)):
            edits = [u for u in signs if rho*signs[u] < 0]
            A = bytearray(T)
            for u in edits:
                A[u] = flips[u]
            before, after = count(w,rho,A)
            diff = gain(w,rho,edits)
            assert before-after == diff and (diff > 0) == (rho != 0)
            print("Weights", w, "rho", rho, "fewer moves per million",
                  f"{float(diff*10**6):.9f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()

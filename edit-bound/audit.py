"""Separate exact audit using every allowed step on a closed walk."""
import json
import lzma
from pathlib import Path

here = Path(__file__).resolve().parent
seed = list((here.parent / "binary-optimum" / "offsets.bin").read_bytes())
unit = 1000004


def minimum(rows, rate):
    # Fix the first offset; minimize along 16 edges and close the walk.
    # If the new offset is j, predecessors 0..j cause one charge and
    # j+1 causes none. Higher predecessors are forbidden.
    result = None
    for start in range(16):
        infinity = sum(max(map(abs, r)) for r in rows)*3 + 50*rate + 1
        cost = [infinity]*16
        cost[start] = rows[0][start]
        for row in rows[1:]:
            cost.append(infinity)
            prefix = infinity
            updated = []
            for j in range(16):
                prefix = min(prefix, cost[j])
                updated.append(row[j] + min(prefix + rate, cost[j+1]))
            cost = updated
        close = min(cost[:start+1]) + rate
        if start != 15:
            close = min(close, cost[start+1])
        result = close if result is None else min(result, close)
    return result


def audit(b):
    payment, items = json.loads(lzma.open(here / f"layer-{b}.xz").read())
    potentials = {}
    windows = 0
    for m, partial in items:
        binary = format(m, "016b")
        assert len(binary) == 16 and "1" in binary and "0" in binary
        assert len(partial) == 15 and type(payment) is int and payment > 0
        assert all(type(x) is int for x in partial)
        mult = b**binary.count("1")
        windows += mult
        r0 = list(partial)
        r0.insert(seed[m], 0)
        r1 = [mult*unit-x for x in r0]
        r1[seed[m]] = 0
        for symbol, line in zip("01", (r0, r1)):
            s = binary + symbol
            assert s not in potentials
            potentials[s] = line
    processed = 0
    constant = 0
    gaps = []
    empty = [0]*16
    for x in range(1, 131071):
        pattern = f"{x:017b}"
        word = 2*pattern
        if any(word[i:i+17]<pattern for i in range(1,17)):
            continue
        concrete = b**pattern.count("1")
        vectors = [potentials.get(word[j:j+17], empty) for j in range(17)]
        offsets = [seed[int(word[j:j+16],2)] for j in range(17)]
        delta = [1+offsets[(i+1)%17]-offsets[i] for i in range(17)]
        assert min(delta) >= 0
        paid = sum(k>0 for k in delta)
        constant += paid*concrete
        if pattern.count("0")==1:
            assert paid == 2 and all(min(v)>=0 for v in vectors)
            continue
        rate = payment*concrete
        if not any(v is not empty for v in vectors):
            assert paid == 2
            continue
        best = minimum(vectors, rate)
        assert best == paid*rate, (pattern, best, paid*rate)
        processed += 1
        if paid>2:
            gaps.append(pattern)
    assert gaps == ["00100100100100101"]
    assert constant == 2*((b+1)**17-b**17-1)//17 + b**6
    print("Layer", b, "active circles", processed, "windows", windows,
          "nonconstant seed charges", constant, "payment", payment, "unit", unit)
    return payment


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("run with assertions enabled")
    assert len(seed)==65536 and max(seed)==15
    assert seed[32767] == 0 and seed[65534] == 15
    payments = [audit(2), audit(3)]
    print("Any gain of one or more requires at least",
          (min(payments)+unit-1)//unit, "changed entries.")

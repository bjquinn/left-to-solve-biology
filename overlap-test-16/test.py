"""A 163-window necessary test for a strict improvement. Forwardness is assumed."""
from itertools import product, permutations
from pathlib import Path
import runpy

# (binary mask, positions varying among the larger letters, lower and upper offset)
# All bits in 'free' are also present in 'mask'. Remaining ones have a fixed filling.
ROWS = ((4, 4, 14, 15), (20, 20, 14, 15),
        (9473, 9472, 0, 3), (8449, 8448, 0, 3), (18722, 18720, 0, 2))


def rows(order, b, filler=0):
    """Yield (window, minimum allowed offset, maximum allowed offset)."""
    if len(order) != 4 or len(set(order)) != 4 or b not in (2, 3):
        raise ValueError("Use four distinct letters and a layer with two or three larger letters")
    minimum, larger = order[-b-1], order[-b:]
    if not 0 <= filler < b:
        raise ValueError("Choose a valid index among the larger letters")
    for mask, free, low, high in ROWS:
        for letters in product(larger, repeat=free.bit_count()):
            it = iter(letters)
            w = ''.join(next(it) if free >> i & 1 else
                        larger[filler] if mask >> i & 1 else minimum
                        for i in range(15, -1, -1))
            yield w, low, high


def test(rule, order="ACGT", filler=0):
    """A True verdict rules out fewer than 2,021,161,667 moves for a forward rule.

    A False verdict gives no guarantee of improvement. Supply a deterministic
    function that returns a zero-based integer offset for a 16-letter string.
    """
    result = {}
    for b in (2, 3):
        errors = []
        n = 0
        for w, low, high in rows(order, b, filler):
            p = rule(w)
            if type(p) is not int or not 0 <= p < 16:
                raise ValueError((w, p))
            if not low <= p <= high:
                errors.append((w, p, low, high))
            n += 1
        result[b] = {"windows": n, "failures": errors}
    return all(not row["failures"] for row in result.values()), result


if __name__ == "__main__":
    assert __debug__
    base = Path(__file__).resolve().parent.parent
    module = runpy.run_path(str(base / "five-word-16/sampler.py"))
    select = module["select"]
    calls = 0
    for perm in permutations("ACGT"):
        order = ''.join(perm)
        for filler in (0, 1):
            asked = set()
            def sample(w):
                assert w not in asked
                asked.add(w)
                return select(w, order)
            ok, detail = test(sample, order, filler)
            assert ok and [x["windows"] for x in detail.values()] == [34, 129]
            assert len(asked) == 163
            calls += len(asked)
        assert all(low <= select(w, order) <= high for w, low, high in rows(order, 3, 2))
        calls += 129
    for i in (0, 15):
        # Constant offsets are forward rules and both fail the test.
        ok, data = test(lambda w: i)
        assert not ok and all(a["failures"] for a in data.values())
    print("24 orders, all filler ranks, checked", calls, "responses")
    print("Queries for one order and one filler per layer", 34, 129, "total", 163)
    print("Five-letter rule passes. Both constant rules fail.")

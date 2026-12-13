"""Use a fixed k-mer score to choose a position, minimizing the score, ties left.
Only the adjacent choice-W-K.dat file and the standard library are needed.
"""
from pathlib import Path
from struct import unpack_from
from hashlib import sha256
from functools import lru_cache

DIGESTS = {
    (3, 16): "9501a0fa1a4dd8f75258ac88e126fd6647350375a3c1a3b6a2c46e172b9c1c39",
    (8, 9): "487a3d3626ddc7e4cca4628005588ae1bd449d64512920d8919558e63fa55c7b",
    (11, 12): "00ca3395385a484d657da9759a5a83d7034dd8ed1db5611a2f3f75f3baacfae9",
    (14, 15): "973c82e44257120836698d18e9d225ffcbbd058b26a3ff7beb13a142185832dd",
}

def long_run(sample):
    return any(base * 5 in sample for base in "ACGT")

@lru_cache(maxsize=4)
def load(w, k):
    if (w, k) not in DIGESTS:
        raise ValueError("Unsupported parameter pair")
    buf = Path(__file__).with_name(f"choice-{w}-{k}.dat").read_bytes()
    if sha256(buf).hexdigest() != DIGESTS[w, k]:
        raise ValueError("Table checksum")
    if buf[:8] != b"DPA1"+bytes([w, k, w+k-1, 0]):
        raise ValueError("Header")
    p, layers = 8, []
    for _ in range(w+k-1):
        count, = unpack_from("<I", buf, p)
        layers.append(p+4)
        p += 4+4*count
    if p != len(buf) or count != 1:
        raise ValueError("Dictionary size")
    return buf, layers

def options(window, w=8, k=9):
    if len(window) != w+k-1 or not set(window) <= set("ACGT"):
        raise ValueError("Expected w+k-1 uppercase DNA letters")
    buf, layers = load(w, k)
    low = min(window)
    p = 0
    for base, layer in zip(reversed(window), reversed(layers)):
        p, = unpack_from("<H", buf, layer + 4*p + 2*(base != low))
    a, b = divmod(p, 16)
    return (a, b) if a != b else (a,)

def choose(window, w=8, k=9, score=long_run):
    """Use the same fixed, totally ordered score for every sample in the stream."""
    return min(options(window, w, k), key=lambda i: score(window[i:i+k]))

def starts(sequence, w=8, k=9, score=long_run):
    """Yield zero-based positions once when they first become selected."""
    previous = -1
    for i in range(len(sequence)-w-k+2):
        x = i + choose(sequence[i:i+w+k-1], w, k, score)
        if x < previous:
            raise ValueError("Selection moved backward. Check the score function.")
        if x > previous:
            yield x
            previous = x

if __name__ == "__main__":
    u = "AACGAAAAAGTCGTCA"
    print(u, [(x, u[x:x+9]) for x in options(u)], "selected", choose(u))

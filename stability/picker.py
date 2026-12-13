"""Use the width-16 and width-8 lookup tables without a solver."""
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LETTERS = "ACGT"
EXCEPTION = "GCCTCCCCCCCCTCCC"


@lru_cache(None)
def tables(w, metric):
    if (w, metric) not in [(16, "offset"), (8, "offset"), (8, "fragment")]:
        raise ValueError("use 16 offset, 8 offset or 8 fragment")
    data = (ROOT / f"{w}-{metric}.bin").read_bytes()
    if len(data) != 3*65536 or max(data) >= w:
        raise ValueError("invalid table")
    return data


def choose(window, w=8, metric="fragment"):
    """Pick an offset, zero-based, on an uppercase sixteen-letter window."""
    if len(window) != 16 or not set(window) <= set(LETTERS):
        raise ValueError("expected 16 uppercase letters from ACGT")
    data = tables(w, metric)
    low = min(window)
    b = 3 - LETTERS.index(low)
    mask = 0
    for base in window:
        mask = 2*mask + int(base != low)
    # When b=0 only the constant mask occurs. The pinned entries agree.
    return data[65536*(max(1, b)-1) + mask]


def alternate(window):
    """A width-16 rule that evades both screens and matches the density."""
    return 13 if window == EXCEPTION else choose(window, 16, "offset")

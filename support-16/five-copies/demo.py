"""Exercise the screening function with the public table and a control."""
from pathlib import Path
from itertools import combinations
import runpy

d = Path(__file__).resolve().parent
screen = runpy.run_path(str(d / "screen.py"))["screen"]
table = runpy.run_path(str(d.parents[1] / "binary-optimum" / "verify.py"))["select"]


def first_c(w):
    return w.find("C") if "C" in w else 15


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    # The control picks the first C or the last position when absent.
    # It is forward. A C introduced on the right cannot pull it back.
    witness = screen(first_c, "ACGT", "A")
    assert witness is not None
    print("Control disagreement", witness, flush=True)
    for n in (3, 4):
        for letters in combinations("ACGT", n):
            symbols = ''.join(letters)
            assert screen(table, symbols, symbols[0]) is None
            print("table agrees on", symbols, "with anchor", symbols[0], flush=True)

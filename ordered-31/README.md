# When the order of the letters helps

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research supplement · 13 December 2026**

[Proof](Proof.md) · [Rules and exact arithmetic](rules.py) · [Counts](rates.txt) · [Earlier result for repeated letters](../optimal-31/Repeated.md)

Consider a sequence that often repeats the previous letter. Can we choose good bookmarks by looking only at the places the letter changes? In one regime, **even the best rule with that information loses to a short scan that also sees which way the letters change**.

## A scan with no lookup table

Fix any order of the letters. Starting at the left of the window, look for the first step down in that order. Take the position of the new letter, starting at zero, modulo the number of choices. If there is no step down, use the last change. If there is no change, return zero.

For example, at width 5 the ten letters A A C C G G G C C T offer five overlapping six-letter fragments. In the order A < C < G < T the first step down is G to C at position 7. The remainder of 7 divided by 5 is 2. Choose the fragment beginning at position 2, C C G G G C. Shifting the window can never send the chosen position backwards. The scan uses constant extra space.

## What the numbers mean

Start with a uniform letter. Each next letter repeats the previous one with probability $p$ and otherwise is uniform among the other letters. At width 15 we select one of fifteen overlapping 16-letter fragments. A move means the selected starting position advances when the window shifts by one. Smaller move probabilities are better.

| Repeat probability | [Table optimal at 25%](../optimal-31/) | First run R | Change positions S | Ordered scan O |
|---:|---:|---:|---:|---:|
| 25% | 9.6774% | 75.0000% | 75.0000% | 37.5000% |
| 90% | 13.3893% | 16.2980% | 15.1225% | 13.4580% |
| 95% | 28.6544% | 28.7803% | 28.3406% | 28.1093% |
| 99.4% | 84.878819% | 84.629958% | 84.627968% | 84.627759% |

With four letters, the scan overtakes the particular table at **90.43162848%** repeats. At 95% it saves roughly **5,452 moves per million shifts** in expectation compared with that table. The scan also beats every deterministic forward rule that sees only change positions for $0.994\le p<1$. This latter advantage can be tiny. The proof gives a sufficient interval and leaves its sharp endpoint open.

A constant window must move with each shift because the same offset is returned each time. This explains why all rates rise toward one for extremely repetitive strings. These are predictions for a symmetric random source. We have no speed, storage or real-sequence improvement to report from this comparison. The unrestricted optimum for intermediate repeat probabilities remains open here.

## Three results beyond the comparison with one table

Take width $w\ge 2$ and fragment length $w+1$. Write the move rate as a sum over the number of changes in a string of $2w+1$ letters, as defined in the [proof](Proof.md).

* When only change positions are visible, the first four coefficients have lexicographic minimum $(1,2,3w-2,2(w-1)^2)$. Rule S attains all four together, giving optimality through third order near $p=1$.
* For $q$ letters and $3w>8q-4$, the ordered scan improves on S for every $0\le p<1$. It beats the entire class of rules using only change positions when $p$ is sufficiently close to one. The two comparisons have different ranges.
* At width 3, the exact minimum within that class for $5/6\le p\le1$ has coefficients $(1,2,7,8,7,3,1)$. A complete search after the first three bounds finds 4,840 tables with constant offset zero and the optimal leading coefficients.

## Reproduce the calculations

Use Python 3.12 with the standard library from the repository root.

    python -I -B ordered-31/rules.py
    python -I -B ordered-31/enumerate_rates.py
    python -I -B ordered-31/small.py

* [rules.py](rules.py) averages over runs of equal letters. It compares with [the existing table](../optimal-31/markov.py) and checks the signs using rational arithmetic. [Output](rates.txt).
* [enumerate_rates.py](enumerate_rates.py) computes decisions for both overlapping windows as each new letter arrives. It groups equivalent partial strings and accounts for all $4^{31}$ inputs without listing them. It also checks the formulas at 48 width and alphabet combinations and directly visits 653,564 small inputs per rule. [Output](enumeration.txt).
* [small.py](small.py) enumerates the possible offset tables for the small case subject to the proven leading bounds. [Output and one optimal table](small.txt).

This supplement follows the [forward sampling problem of Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). For earlier use of offsets modulo the width see [Groot Koerkamp and Pibiri](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.WABI.2024.11). The comparison concerns a correlated source and adds no new uniform-input claim to the Left to Solve submissions. OpenAI Codex (gpt-6.3-astra) developed the arguments, programs and text for this study. The calculations have been replayed locally. Independent review and priority remain unconfirmed.

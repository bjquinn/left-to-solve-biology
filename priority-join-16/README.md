# When the best first decision makes the whole rule worse

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A sliding window contains 16 letters. Give one letter, say A, first priority. If A appears, the sampling rule sees all its positions. Otherwise it looks for the next letter in a fixed order and sees its positions. It may mark any position, even one containing another letter. As the window slides one place to the right, the mark must stay put or advance. How often must it move?

Consider a circular model in which changes into and out of A have special weights. **We give the exact minimum for every positive pair of these weights on three and four letters**, within the priority family with A first. The best rule for the first decision in isolation can be strictly worse once it has to work with the rest of the alphabet.

[Proof](Proof.md) · [Exact calculator and selector](optimum.py) · [Checks](checks.txt) · [Earlier binary result](../binary-complete-16/)

When the order is free, the [two-group theorem](../two-groups-16/) solves the optimization for every alphabet size. It shows when to keep A first and when to leave it in the final pair.

## A four-letter example

Suppose the three other letters are C, G and T. With the parameter $x$ defined below, at $x=40$ the best binary rule for the A positions saves 48,320,000 weighted moves over Q. Using that table forces a combined penalty of 113,947,135 weighted moves when the window loses sight of A and on words without A. Keeping the earlier table saves **65,627,135** overall. These are weighted counts over a common mass. The difference in probability is small.

| $x$ | Binary choice if optimized separately | Optimal combined choice | Saving over the other combined choice among $Q,V$ |
|---:|:---:|:---:|---:|
| 26 | V | Q | 113,718,647 |
| 40 | V | Q | 65,627,135 |
| 45 | V | Q | 12,342,760 |
| 46 | V | V | 2,174,713 |

The binary switch occurs near 25.664. The combined switch occurs near 45.856. The proof rules out every competing priority rule, including ones that use different binary tables from those listed here.

## Model and formula

Use $m=2$ or $3$ letters after A. Give the edge from A to each other letter weight $b>0$, the reverse edge weight $c>0$, and every remaining edge weight one. A length-17 word gets the product of its 17 edge weights, including the last-to-first edge. The first and last 16 letters give the two consecutive windows. This is a distribution on circular words with a distinguished starting point.

Write $x=mbc$, $S=m+m^2$, $H=m^5+m^4+4$. The total mass $Z$ and the baseline $B$ are

$$Z=\mathrm{tr}\left(\begin{bmatrix}1&mb\\ c&m\end{bmatrix}^{17}\right),\qquad B=m+1+\frac{2(Z-m-1)}{17}.$$

The five candidates have the following costs in excess of $B$. Each entry in the middle column must be multiplied by $x^4$ before adding the last column.

| First table | First contribution divided by $x^4$ | Remaining contribution |
|---|---:|---:|
| [A](../six-exceptions/21141.bin) | $x^3$ | $E$ |
| [P](../six-exceptions/18725.bin) | $x^2$ | $E$ |
| [Q](../threshold-16/offsets.bin) | $4x+5+3/x$ | $E$ |
| [V](../high-change-16/cross.bin) | $3x+6+S+H/x$ | $F$ |
| [G](../high-change-16/stair.bin) | $2x+6+S+m^3+m^4+H/x$ | $F$ |

Here $E=1$ for $m=2$ and $E=65$ for $m=3$, while $F=15(m^{17}-m)/17$. The letter A and the binary table named A play different roles. The names of the five tables follow the [binary formula](../binary-complete-16/).

**The minimum move probability is the baseline plus the least of the five excesses, all divided by $Z$.** At $m=3$ and $b=c=1$ this gives 2,021,161,878 moves in 17,179,869,184 shifts. The [gap of 788](../README.md) for rules that see the entire four-letter window remains open.

In increasing order of $x$ the winners are A, P, Q, V, G with switches at $1$, the positive root of $x^3=4x^2+5x+3$, the number $\tau$ below, and $m^3+m^4$. Neighboring choices tie at each switch. Here $\tau$ solves

$$x^3\big(x^2-(S+1)x-H+3\big)=F-E.$$

| Letters | $F-E$ | Bounds on $\tau$ | Last switch |
|---:|---:|---:|---:|
| 3 | 115,649 | $13.772338 < \tau < 13.772339$ | 24 |
| 4 | 113,947,135 | $45.856487 < \tau < 45.856488$ | 108 |

## Using the rules

Run Python 3.10 or later in this directory. In the example below the weights give $x=40$. A choice is an offset from 0 to 15, counted from the left.

~~~python
from fractions import Fraction
from optimum import optimum, selector

b, c = Fraction(40, 3), 1
answer = optimum(3, b, c)
assert answer.winners == "Q"
assert answer.excess == 422592065
choose = selector("ACGT", b, c)
print(choose("GCGTTGCTGCTGGTTT"))
~~~

The calculator uses exact rational arithmetic. The selector needs the five table files linked above. Pass "ACG" for three letters, or any ordering with the distinguished letter first. The model allows no other changes in edge weights. It does not optimize over arbitrary placements of the distinguished letter in the order.

## Verification and credit

Run the following from this directory. The two certificate readers use only standard libraries by default. Repeat the last two commands for second, adjacent and pair.

    python -I -B optimum.py
    python -I -B test.py
    node replay.mjs boundary
    python -I -B verify.py boundary

[Tests](test.py) count all oriented binary shifts, aggregate the costs without using the five formulas, check the switch intervals and exercise the selector. See the [derivation](Proof.md) for the reductions and earlier certificates. Glucose found the four contradictions. [JavaScript](replay.mjs) and [Python](verify.py) independently regenerate their clauses and check the proofs. The optional Python flag `--native` uses python-sat for propagation.

This working research supplement extends the [uniform priority rule](../unequal-16/Priority.md) and the [binary pair model](../binary-complete-16/) motivated by [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). OpenAI Codex contributed substantially to the mathematical arguments, software, searches, verification and writing. The results were checked locally. They have no independent review or formal acceptance. We make no claim of priority.

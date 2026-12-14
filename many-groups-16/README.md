# Optimal priority orders for any number of groups

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A sampler checks letters in a fixed order until it finds one in its sixteen-letter window. It sees all positions of that letter and may mark any position. When the window slides right, the absolute position marked must stay still or move forward. How should we order the letters to minimize moves?

Partition a finite alphabet into any number of nonempty groups. Give each transition within a group weight 1 and each transition between groups the **same weight** $h>0$. The weight of a 17-letter word is the product of all 17 transition weights around the circle. We compare the marks in the first and last sixteen letters of this oriented word.

**The size of each remaining group tells us exactly which letter we can put next in an optimal order.**

| If | Choose the next letter from |
|---|---|
| $h<1$ | A smallest nonempty group. Once started, that group stays smallest until exhausted. |
| $h=1$ | Any nonempty group. |
| $h>1$ | A largest remaining group. Check the sizes again after removing one letter. |

Ties are free at every step. Choose any letter from the selected group. These instructions give every order that permits an optimal priority sampler. The order is fixed before sampling starts. The [proof](Proof.md) extends the [two-group result](../two-groups-16/) and explains how to handle groups containing just one letter. When there are more than two groups we require a common crossing weight in both directions.

## Reading the answer

For example, group A and C together and leave G and T in separate groups. Here are optimal choices for this four-letter example. The table names refer to binary lookup tables, one per stage. [Recorded calculations](checks.txt) include the probabilities as exact fractions.

| $h$ | One optimal order | Tables | Weighted excess above the baseline |
|---:|:---:|:---:|---:|
| 1/2 | GTAC | A, A, A | 18,699/16,384 |
| 1 | ACGT | P, P, A | 794 |
| 2 | ACGT | Q, Q, P | 428,372 |
| 5 | ACGT | Q, Q, U | 2,719,481,212 |

At $h=2$, any order that starts with A or C can be optimal. There are then three groups of one letter each. At $h=1/2$ the first two letters must be G and T in either order. The total input weight changes with $h$, so the final column by itself cannot compare move probabilities across rows.

## Exact cost and construction

Let $q\ge2$ be the number of letters and $n_i$ the group sizes. Form the group matrix $M$ with $M_{ii}=n_i$ and $M_{ij}=h n_j$ for $i\ne j$. Set $Z=\mathrm{tr}(M^{17})$ and $B=q+2(Z-q)/17$.

Build the priority order by the rule above. At each step except the last, remove the chosen letter. Suppose $a$ remaining letters are in its own group and $b$ in all other groups combined. Use $x=a+bh^2$. Add the following cost.

* When at least two letters remain after the removal, add $\Phi(x)=\min(x^7,x^6,4x^5+5x^4+3x^3)$. Its three terms correspond to [A](../six-exceptions/21141.bin), [P](../six-exceptions/18725.bin) and [Q](../threshold-16/offsets.bin).
* When just one letter remains, add $\Psi(x)=\min(x^7,x^6,2x^5+10x^4+6x^3)$. The third term now uses [U](../alternation-16/runs.bin).

If $D$ is the sum, **the minimum probability of a move is $(B+D)/Z$**. In a window use the first present letter's winning table. Represent that letter as zero, the rest as ones, with the oldest bit most significant. If the final letter is the only one present, use the last two-letter table's all-ones entry.

## Run the calculator

In this directory, with Python 3.10 or later and the sibling directories in this repository, run

    python -I -B grouping.py
    python -I -B test.py

For exact noninteger weights use fractions or decimal strings.

~~~python
from grouping import optimum, selector

result = optimum([2, 1, 1], "1/2")
assert result.rules == "AAA"
order, mark = selector(["AC", "G", "T"], "1/2")
assert "".join(order) == "GTAC"
print(result.probability, mark("CGTGTAGTAACCCTAG"))
~~~

The [calculator](grouping.py) can check a custom order. The [tests](test.py) compare the rule to a recursive calculation, check every permutation for several small partitions and count directed shifts using exact filling weights. The finite exclusions are in the [two-group proof](../two-groups-16/Proof.md) and the [binary change-weight proof](../alternation-16/). No new solver evidence is needed here.

This is an exact mathematical benchmark for priority rules on circularly weighted inputs. It leaves the [unrestricted, uniform four-letter question](../README.md) open. We have no measured real-data performance gain. The research builds on [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). OpenAI Codex contributed substantially to the proof, programming, checks and writing. The checks are local. We claim no independent review, formal acceptance or priority.

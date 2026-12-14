# Which group of letters should a sampler check first?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A window contains sixteen letters. A rule checks letters in a fixed priority order until it finds one present. It sees that letter and all its positions, then marks any one of the sixteen positions. As the window slides right, the mark must stay put or advance.

Split any finite alphabet into two nonempty groups. Give transitions within either group weight 1, transitions from the first group to the second weight $b>0$, and the reverse transitions weight $c>0$. Write $y=bc$. Under [the circular model below](#model-and-formula), **the following instructions characterize exactly the orders that can achieve the minimum move rate**. They apply to the letters still available each time we add a letter to the order.

| Weight product | How to build the priority order |
|---|---|
| $y<1$ | Take all letters of the smaller group first. If tied, pick either group and finish it. |
| $y=1$ | Use any order. |
| $y>1$ | Take a letter from the group with more letters left. At a tie choose either group. Recount after each choice. |

Within a group the letters are interchangeable. Once one group is empty, finish the other. This ordering is computed once, before reading the input. The [proof](Proof.md) gives the optimal sampling tables for these orders and rules out every other order. [Exact calculator](optimum.py) · [Tests](test.py) · [Recorded results](checks.txt)

The [general partition theorem](../many-groups-16/) allows any number of groups under a common weight for all crossings.

A separate [binary result](Spacing.md) uses the maximum number of nonneighboring ones on a circle. It gives the exact optimum for every positive geometric ratio and additional monotone price curves, including a [fifth exclusion](Spacing.md#proof) for decreasing prices.

## Four letters

With groups AC and GT, the order ACGT is optimal when $y<1$. When $y>1$, AGCT is optimal. With groups A and CGT, the special letter A must come first below 1 and must be one of the **last two** above 1.

Here are weighted move counts above a common baseline for A versus CGT. Each column gives the best result achievable at that rank of A. The last two ranks always agree because the final two-letter problem exposes the whole binary window.

| $y$ | First | Second | Third or fourth |
|---:|---:|---:|---:|
| 1/2 | **4,889/64** | 15,753/64 | 32,709/128 |
| 1 | **794** | **794** | **794** |
| 2 | 38,297 | 8,193 | **4,889** |
| 10 | 101,331,065 | 13,155,842 | **2,131,594** |

At $y=2$ changing the order saves 33,408 weighted moves. Dividing by the total weight gives about **0.153 moves per million shifts**. The main benefit here is an exact design rule and a benchmark. The table measures the excess, which is a small fraction of the total. No speedup on real data has been measured.

The [earlier result](../priority-join-16/) treated a special letter that had to go first. For its $x=40$ example we have $y=40/3$. The earlier optimum of 422,592,065 above the baseline falls to $1{,}820{,}160{,}292/243$ when the order is free.

## Model and formula

An oriented word of length 17 has weight equal to the product of its 17 transition weights, including the last-to-first transition. We charge a move between the first and last 16-letter windows. The model therefore includes the closing edge, which can change the optimum compared with a linear source.

Let $m\le n$ be the two group sizes, $q=m+n$. The total mass $Z$ and the baseline $B$ are

$$Z=\mathrm{tr}\left(\begin{bmatrix}m&nb\\mc&n\end{bmatrix}^{17}\right),\qquad B=q+\frac{2(Z-q)}{17}.$$

Swapping group labels swaps $b,c$ if needed. Only their product affects any circular weight. Define

$$\Phi(x)=\min\{x^7,x^6,4x^5+5x^4+3x^3\},\qquad \Psi(x)=\min\{x^7,x^6,2x^5+10x^4+6x^3\}.$$

**The minimum move probability among priority rules is $(B+D)/Z$.** Empty sums are zero. For $y\le1$,

$$D=\sum_{k=0}^{m-1}\Phi(k+ny)+\sum_{k=1}^{n-1}\Phi(k).$$

For $y>1$,

$$D=\sum_{k=m}^{n-1}\Phi(k+my)+\sum_{k=1}^{m-1}\big[\Phi(k+(k+1)y)+\Phi(k+ky)\big]+\Psi(y).$$

The calculator uses finite differences to evaluate each sum using at most twelve function values, regardless of the group sizes. Integer and fraction sizes still affect running time.

## Constructing an optimal sampler

When testing a letter, let $i$ count the letters still untested in its own group, excluding the letter itself, and let $j$ count the letters still untested in the other group. Set $x=i+jy$. Encode the letter being tested as zero and all others as one, oldest bit first.

* With at least three letters still in contention, pick the cheapest table in $\Phi(x)$. Its terms in order correspond to [A](../six-exceptions/21141.bin), [P](../six-exceptions/18725.bin) and [Q](../threshold-16/offsets.bin).
* At the last two letters use $\Psi(x)$ and [A](../six-exceptions/21141.bin), [P](../six-exceptions/18725.bin) or [U](../alternation-16/runs.bin) in that order. Keep this table's all-ones entry if only the final letter is present.

Run this example from this directory. The output offset runs from 0 at the left through 15 at the right.

~~~python
from optimum import group_optimum, group_selector, optimum, selector

result = group_optimum(2, 2, 1, 2)
assert result.excess == 16418
order, choose = group_selector("AC", "GT", 1, 2)
assert "".join(order) == "AGCT"
print(choose("GCGTTGCTGCTGGTTT"))

# A single special letter in a four-letter alphabet.
assert optimum(4, 1, 2).excess == 4889
order, choose = selector("ACGT", "A", 1, 2, rank=4)
~~~

## Reproduction and scope

Use Python 3.10 or later and Node.js. Both proof checkers use only standard libraries by default. Check each of the four cases named separated, four, tight and five with both readers. The commands below show the first case.

    python -I -B optimum.py
    python -I -B test.py
    node replay.mjs separated
    python -I -B verify.py separated

[The proof](Proof.md) also gives a more general rule for removing a letter when another has the same row and column in the transition matrix. The new result leaves the [unrestricted uniform four-letter gap](../README.md) at 788. It addresses the order and sampling rule together in the priority family.

This working supplement builds on [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) and our earlier [binary](../alternation-16/) and [priority](../priority-join-16/) calculations. OpenAI Codex contributed substantially to the mathematics, computer searches, software, checks and writing. The checks are local. We claim no independent review, formal acceptance or priority.

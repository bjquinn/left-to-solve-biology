# Six optimal sampling rules when one repeat is much more common

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A sampler sees sixteen bits and chooses a position. As its window slides by one bit, the choice may stay at the same place in the string or move right. We want to minimize the chance that it moves.

**If one kind of repeat has at least 12 times the weight of the other, six fixed tables solve the problem for every positive pair of change weights.** The result covers all deterministic forward rules on binary windows in the circular model below. A [new table](bridge.bin) fills the gap between two earlier rules. Its range of optimality has two exact endpoints.

[Proof](Proof.md) · [Python selector](six.py) · [Direct check](direct.mjs) · [Reproduction log](checks.txt)

A [later result](../phase-16/) lowers the repeat-weight threshold for the complete formula to 3 and determines exactly when the new table is optimal at every ratio.

## Example

Give 00 weight 1, 11 weight 12, 10 weight 1, and 01 weight $x$. The new table wins between approximately 467.334 and 869.074. In particular, **the best rule changes between 869 and 870**. The table shows the excess counts above the same baseline for each choice of $x$.

| $x$ | [Earlier middle table](../unequal-16/middle.bin) | [New table](bridge.bin) | [Next table](../high-change-16/cross.bin) |
|---:|---:|---:|---:|
| 500 | 123,703,375,000,000 | **123,269,875,000,000** | 137,571,500,000,000 |
| 869 | 1,758,235,754,515,702 | **1,755,959,931,851,290** | 1,755,975,025,254,197 |
| 870 | 1,768,058,824,401,000 | 1,765,775,135,997,000 | **1,765,586,145,636,000** |

At 500 the best of the seven earlier tables pays 433,500,000,000 more than the new one. That is about 0.35% of the excess. The full probability falls by only about $4.4\times10^{-14}$ because the total weight is about $9.86\times10^{24}$. The point of this result is to determine the exact mathematical limit in the model. No speedup on DNA data has been established. The unrestricted four-letter gap of 788 moves is unchanged.

## Model and exact formula

The setup is the [width-16 circular model](../unequal-16/#model), with forward sampling as in [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). Use positive weights $a,b,c,d$ for 00, 01, 10 and 11. A 17-bit word receives the product of the 17 weights around its circle, including the edge from the last bit back to the first. Its probability is proportional to that product. Compare the selected positions in its first and last sixteen bits.

Exchange the names of the bits if necessary so $a\le d$, and set

$$z=d/a,\qquad x=bc/a^2,\qquad S=z^2+z.$$

The threshold 12 applies to the ratio of repeat **weights**. The edge weights need not be probabilities. We make no claim that 12 is the smallest sufficient ratio.

Let $Z$ be the trace of the seventeenth power of the matrix with rows $(a,b)$ and $(c,d)$, and $K=a^{17}+d^{17}$. A nonconstant circle has 17 distinct rotations because 17 is prime. Each advance is at most 16 and the advances sum to 17 on each turn. Thus at least two shifts cost a move. A constant word costs one. These facts give a baseline of $K+2(Z-K)/17$.

For $z\ge12$, let $F$ be the entry in the last column below. **The minimum probability of a move is**

$$\frac{K+2(Z-K)/17+a^{17}x^4 F}{Z}.$$

| Range of $x$ | An optimal table | Scaled excess $F$ |
|---|---|---|
| $0<x\le1$ | [$A$](../six-exceptions/21141.bin) | $x^3$ |
| $1\le x\le\alpha$ | [$P$](../six-exceptions/18725.bin) | $x^2$ |
| $\alpha\le x\le\beta$ | [$Q$](../threshold-16/offsets.bin) | $4x+5+3/x$ |
| $\beta\le x\le\gamma$ | [$N$, new](bridge.bin) | $3x+3S+4+(S+3)/x$ |
| $\gamma\le x\le m$ | [$V$](../high-change-16/cross.bin) | $3x+S+6+(Sz^3+4)/x$ |
| $m\le x$ | [$G$](../high-change-16/stair.bin) | $2x+S+m+6+(Sz^3+4)/x$ |

Here $\alpha$ is the unique positive root of $x^3=4x^2+5x+3$, and

$$\beta=\frac{3S-1+\sqrt{(3S-1)^2+4S}}2,\quad
\gamma=\frac{S(z^3-1)+1}{2(S-1)},\quad m=z^4+z^3.$$

Both adjacent tables work at a shared endpoint. We do not assert uniqueness. The new boundaries near $3z^2$ and $z^3/2$ give two distinct transitions before the [previously determined switch](../high-change-16/) at $m$. For $z=12$ the two new endpoints are $\beta\approx467.33381$ and $\gamma=269413/310$.

## How to use it

From Python in this directory, pass integers or exact fractions for the four weights in the order 00, 01, 10, 11.

    from six import bounds, selector

    result = bounds(1, 869, 1, 12)
    assert result.lower == result.upper
    print(result.table)
    choose = selector(1, 869, 1, 12)
    print(choose(12345))

The input to the returned function is the 16-bit window as an integer, oldest bit first. It returns a zero-based offset. The code handles bit exchange automatically. It compares polynomials directly to avoid rounding at the switches. For $1\le z<12$ it keeps the earlier lower bound and compares all eight available tables for the upper bound. Where the bounds differ, optimality remains open here.

## Checks and scope

Use Python 3.10 or newer with assertions enabled, and Node.js. Work inside this directory in the complete research archive or checkout. The readers use built-in modules by default.

    python -I -B six.py
    node direct.mjs
    python -I -B test.py

The [Python census](six.py) covers all 7,710 nonconstant circles. The [direct check](direct.mjs) sums the weights of all 131,072 oriented words for each of 48 matrices using eight tables. The [boundary tests](test.py) compare the choice from the intervals with the minimum of the six costs, using rational inputs on both sides of all five boundaries, including exact ties and brackets for irrational endpoints. The [proof and ten certificate replays](Proof.md) establish the lower bound for real inputs in the stated region.

This research supplement is separate from draft 5.2. Glucose found the certificates. OpenAI Codex assisted extensively with the research, computation, proofs, testing and writing. The checks are local. Independent review is pending.

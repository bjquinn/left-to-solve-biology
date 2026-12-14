# An exact switch between two forward sampling rules

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A sampler picks a position in each 16-bit window of a string. As the window slides by one bit, the position can stay put or move right. Which rule moves least often when adjacent pairs have unequal weights?

In a circular model we can now give the exact point at which a particular rule becomes optimal. The previous [uniform estimate](../unequal-16/#a-uniform-estimate-for-large-change-weights) identified the scale of this transition. Two new tables and eight finite exclusions give the boundary itself.

[Python selector](compare.py) · [First rule](cross.bin) · [Second rule](stair.bin) · [Direct enumeration](direct.mjs) · [Reproduction log](checks.txt)

The [six-rule theorem](../six-rules-16/) extends this analysis to every $x>0$ for $z\ge12$.

## Result

Use positive weights $a,b,c,d$ for the edges 00, 01, 10 and 11. Exchange the names of the bits if necessary so $a\le d$. Set

$$x=bc/a^2,\qquad z=d/a\ge1,\qquad m=z^4+z^3.$$

**When $z\ge6$, the second rule is optimal exactly when $x\ge m$.** For $z^4+4\le x\le m$ the first rule is optimal. At $x=m$ both rules attain the minimum. Below $z^4+4$ we still know the first beats the second, even where the best possible rule remains unknown.

For instance, at $z=6$ the threshold is **1512**. The comparison is over **all deterministic forward rules** on binary windows. There is no restriction to priority rules in this statement.

| At $z=6$ | Excess for [first rule](cross.bin) | Excess for [second rule](stair.bin) |
|---:|---:|---:|
| $x=1300$ | **11,295,822,772,000,000** | 11,901,315,972,000,000 |
| $x=1511$ | **23,910,421,061,398,577** | 23,915,633,702,899,218 |
| $x=1512$ | **23,989,439,470,897,152** | **23,989,439,470,897,152** |
| $x=1513$ | 24,068,666,678,581,279 | **24,063,426,383,870,718** |

These are weighted counts above a common baseline. To put the scale in perspective, consider the additional exact region below. At $(a,b,c,d)=(1,7,4,2)$, the second rule reduces the excess from 60,850,944 for the best of the [previous five tables](../unequal-16/#five-rules) to 57,689,856. The full probability falls by $3{,}161{,}088/147{,}562{,}496{,}120{,}373$, about **0.0214 moves per million shifts**. The main benefit is a mathematical guarantee. No practical speedup on DNA data has been established. The original uniform four-letter problem still has a gap of 788 moves.

## What is being minimized?

Following the [earlier model](../unequal-16/#model), sample an oriented 17-bit word with probability proportional to the product of all its edge weights, **including the closing edge**. We charge a move if the chosen absolute position advances between the first and last 16 bits. This boundary condition matters when interpreting the result. For background on forward sampling see [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736).

The sampler is a table $T$ of 65,536 offsets in $\{0,\ldots,15\}$. Index a window by its binary value with the oldest bit most significant. Every shift $u\to v$ must have advance $1+T[v]-T[u]\ge0$. On a circle the advances sum to 17 and each is at most 16. At least two are positive. Since 17 is prime, every nonconstant rotation class has exactly 17 words. Each constant word moves once.

For a nonconstant circle, let $j$ count runs of ones and let $\ell$ count 11 edges. Both 01 and 10 occur $j$ times. Each rotation therefore has weight $a^{17}x^jz^\ell$. Call a move beyond the first two an extra. Let $D$ be the minimum of the sum of $x^jz^\ell$ over the extras of all nonconstant circles. As before, $Z$ is the trace of the seventeenth power of the matrix with rows $(a,b)$ and $(c,d)$, and $K=a^{17}+d^{17}$. The least probability of moving is

$$\frac{K+2(Z-K)/17+a^{17}D}{Z}.$$

For the rest of this note **divide costs by $x^4$**. Define

$$C=6+z+z^2+z^3+z^4,\qquad B=4+z^4+z^5.$$

The [first table](cross.bin) and [second table](stair.bin) have respective scaled costs

$$V=3x+6+z+z^2+B/x,\qquad G=2x+C+B/x.$$

Here is their complete list of extras, verified in [two ways](#reproduction).

| Runs | First table | Second table |
|---|---|---|
| 5 | Three at $\ell=0$ | Two at $\ell=0$ |
| 4 | Six at 0 and one each at 1 and 2 | Six at 0 and one each at 1, 2, 3 and 4 |
| 3 | Four at 0 and one each at 4 and 5 | Four at 0 and one each at 4 and 5 |
| Other | None | None |

Thus $V-G=x-m$. The change replaces one five-run extra by two four-run extras. The second table also beats the [previous two-extra table](../alternation-16/runs.bin) by $(z^2-1)(z^4+z^5)/x$ in scaled cost for $z>1$, with a tie at $z=1$.

**Theorem.** The following two conclusions hold.

1. For $z\ge6$ and $x\ge z^4+4$, we have $D/x^4=\min(V,G)$.
2. For any $z\ge1$ and $x\ge\max(4+4z+2z^2+z^3,\,m+2z)$, we have $D/x^4=G$.

The first conclusion and $V-G=x-m$ prove the claimed necessary and sufficient condition on the second rule for $z\ge6$. The second conclusion covers smaller repeat ratios once $x$ is large enough. No uniqueness of the attaining tables is claimed.

## Counting restrictions

Write $E_j$ for the number of extras at $j$ runs, before weighting. We use [previously checked exclusions](../alternation-16/#proof-by-run-counts). If $E_6=E_7=E_8=0$, then $E_5\ge2$. If $E_5=2$, then $E_4\ge10$. At $E_4=10$ we need $E_3\ge6$, and at $E_4=11$ we need $E_3\ge2$. If $E_5=3$, then $E_4\ge8$.

We also use three [earlier exclusions for unequal weights](../unequal-16/#six-finite-exclusions) with $E_6=E_7=E_8=0$ and every five-run extra at $\ell=0$.

* For $E_5=2$, at least one four-run extra has $\ell\ge4$.
* For $E_5=3$, at least one four-run extra has $\ell\ge2$.
* For $E_5=3$, if all four-run extras have $\ell\le2$ and at most two have $\ell=2$, then some three-run extra has $\ell\ge5$.

### Eight new exclusions

Each row is impossible. Common assumptions are $E_6=E_7=E_8=0$ and all five-run extras at $\ell=0$. The column headed by $E_5$ gives an upper bound. Conditions in a row apply together. A restriction on $\ell$ concerns only the extras of the indicated run count. Counts left unspecified are free.

| Name | $E_5$ | Further conditions | Data |
|---|---:|---|---|
| tail3 | 2 | At most one four-run extra at $\ell\ge3$ | [Mask](tail3-used.gz) · [Proof](tail3-proof.gz) |
| tail2 | 2 | At most two four-run extras at $\ell\ge2$ | [Mask](tail2-used.gz) · [Proof](tail2-proof.gz) |
| tail1 | 2 | At most three four-run extras at $\ell\ge1$ | [Mask](tail1-used.gz) · [Proof](tail1-proof.gz) |
| peak | 2 | At four runs $\ell\le4$ with at most one each at 2, 3 and 4. At three runs $\ell\le4$ | [Mask](peak-used.gz) · [Proof](peak-proof.gz) |
| pair | 2 | $E_4\le10$ and all four-run extras at $\ell\le4$. At most one three-run extra at $\ell\ge4$ | [Mask](pair-used.gz) · [Proof](pair-proof.gz) |
| split | 3 | At four runs only 0 and 2, at most one at 2. At three runs $\ell\le5$ with at most two at 5. At two runs $\ell\le9$. At one run $\ell\le13$ | [Mask](split-used.gz) · [Proof](split-proof.gz) |
| carry | 3 | At four runs only 0, 1 and 2 with respective caps 6, 1 and 1. At three runs only 0, 1, 2, 3 and 5 with at most one at 5. At two runs $\ell\le8$. At one run $\ell\le12$ | [Mask](carry-used.gz) · [Proof](carry-proof.gz) |
| last | 3 | Same four-run caps as carry. At three runs only 0, 4 and 5 with respective caps 3, 1 and 1. At two runs $\ell\le4$. At one run $\ell\le8$ | [Mask](last-used.gz) · [Proof](last-proof.gz) |

The [reduction to clauses](../unequal-16/#why-the-certificates-imply-these-exclusions) is unchanged. The number of distinct positions visited on a circle equals the number of positive advances, since the positive advances partition one turn. Nested offset flags enforce forwardness. A chosen offset forces a visit flag for its position. If only two positions are visited, hiding one forces the choice of the other. In a capped group, a prefix count on each circle gives overflow flags for visits beyond two. The first overflow disables the two-position implications. A second prefix count limits the sum of the overflow flags across the group.

A table satisfying a row would give a satisfying assignment by using actual offsets, visited positions and counts. Each reader generates the clauses, retains a subset specified by the mask and verifies a contradiction by reverse unit propagation. Each deduction requires a conflict after assuming its negation and propagating forced literals. The readers reconstruct run counts and group membership separately. No search solver needs to be trusted.

## Proof of the theorem

Suppose $x\ge4+4z+2z^2+z^3$ and $x\ge z^4+4$. Both hypotheses hold in either region of the theorem. For the second region, if $z^3+2z<4$ then $z<3/2$ and the first inequality already implies the second.

We have $x\ge11$, $B/x\le z+1$ and $2x\ge C+z^2+3z+2$ by adding the hypotheses. Hence $G\le4x$. Any extra at six or more runs costs at least $x^2$, and four or more at five runs cost at least $4x$. The earlier exclusions therefore leave only $E_5=2,3$ to check.

### Two five-run extras

We prove a lower bound of $G$. The unweighted counts give a contribution of at least $10+6/x$ from runs four and three. Indeed $E_4=10$ requires six at three runs, $E_4=11$ requires two, and $E_4\ge12$ suffices by itself.

Put $A=4+3z+2z^2+z^3$ and $J=2+2z+2z^2+2z^3+z^4$. Then $C-10=(z-1)A$ and $B-6=(z-1)J$. Since $J\le zA$ and $x\ge A+z$, we have $A+J/x\le x$. If either five-run extra has $\ell>0$, its surcharge of at least $x(z-1)$ pays for both differences, giving $G$.

Suppose now that both five-run extras have $\ell=0$. Sort the four-run extras in decreasing order of $\ell$. The first four have $\ell$ at least 4, 3, 2, 1 respectively, by the earlier exclusion and **tail3**, **tail2**, **tail1**. Together they raise the lower bound for the four-run contribution from 10 to $C$, plus one for each extra beyond ten.

If any of the first four values exceeds its lower bound, the price rises by at least $z(z-1)$ because the smallest of the four lower bounds is 1. This pays for $(B-6)/x$ since $J\le zA\le zx$.

Otherwise the top four entries are exactly 4, 3, 2, 1. **Peak** now forces a three-run extra with $\ell\ge5$.

* If $E_4=10$, **pair** forces at least two three-run extras with $\ell\ge4$. Since $E_3\ge6$, the three-run contribution is at least $B/x$.
* If $E_4=11$, the spare four-run extra and at least two three-run extras give $1+(z^5+1)/x\ge B/x$, since $x\ge z^4+4$.
* If $E_4\ge12$, use $2+z^5/x\ge B/x$.

In every case the scaled cost is at least $2x+C+B/x=G$.

### Three five-run extras

We always need eight four-run extras. A positive $\ell$ at five runs costs a surcharge of at least $x(z-1)\ge z^2-1$. Otherwise the previous exclusions force a four-run extra at $\ell\ge2$. Thus the cost is at least $3x+7+z^2$.

For $x\ge m+2z$ this is at least $G$, because their difference is $x-m+1-z-B/x\ge0$. This proves conclusion 2 and the upper part of conclusion 1.

It remains to prove a lower bound of $V$ when $z\ge6$ and $z^4+4\le x\le m+2z$. Put $p=z^4/x$. Then

$$\frac{17}{20}\le\frac{1}{1+1/z+2/z^3}\le p\le1,\qquad p+4/x\le1,\qquad zp^2\ge4.$$

Subtract $3x$ from the cost. The remaining target is

$$V-3x=6+z+z^2+zp+p+4/x\ \le\ 7+2z+z^2.$$

A positive $\ell$ at five runs gives at least $8+x(z-1)$, which suffices. Thus all five-run extras can be taken at $\ell=0$ in the remaining cases. A four-run extra at $\ell\ge3$ gives at least $7+z^3$. Two at $\ell=2$ give at least $6+2z^2$. Both bounds suffice. Consequently we need only treat the case of exactly one four-run extra at $\ell=2$ with all others at 0 or 1. The earlier **edge** exclusion forces a three-run extra at $\ell\ge5$.

At $j=3,2,1$ the price of one extra can be written $z^{4j+\ell-16}p^{4-j}$. If any of these extras has $4j+\ell\ge18$, the cost above $3x$ is at least $7+z^2+z^2p^3$, enough because $zp^3\ge2$. We may therefore assume the three-run, two-run and one-run extras have $\ell\le5,9,13$, respectively. The forced three-run extra has $\ell=5$ and costs $zp$.

If no four-run extra has $\ell=1$, **split** requires at least three three-run extras at $\ell=5$. Now $7+z^2+3zp$ suffices since $2p\ge1$ and $p+4/x\le1$.

Otherwise we have already paid $6+z+z^2+zp$. It remains to find $p+4/x\le1$.

* A second four-run extra at 1 contributes at least $z-1$ beyond the amount counted. A second three-run extra at 5 contributes $zp$. An extra at two runs with $\ell\ge9$ or at one run with $\ell\ge13$ contributes at least $zp^3$. Any one of these suffices.
* If there are more than eight four-run extras, the surplus contributes at least one. Otherwise the counts at 0, 1, 2 are exactly 6, 1, 1. The exclusion **carry** forces a three-run extra at 4, paying $p$.
* We still need $4/x$. An additional three-run extra at any positive $\ell$ costs at least $z/x$. An extra at two runs with $\ell\ge5$ or at one run with $\ell\ge9$ costs at least $zp^2/x$. Either amount suffices. If neither occurs, **last** forces at least four three-run extras at 0, paying the remaining $4/x$.

This completes the proof. In particular the disappearance of the three-run terms in $V-G$ follows from two explicit tables that attain their respective lower bounds on opposite sides of the switch.

## Using the bounds elsewhere

The [selector](compare.py) also works outside the two stated regions. It returns the lowest cost among seven explicit tables and a certified lower bound. When they differ the selector attains the upper bound. For $x\le9/2$ the earlier exact result suffices. For larger $x$, the code takes the stronger of the earlier bound and the following case analysis in units of $x^4$.

* Use $x^2$ for extras at six or more runs, or $4x$ for at least four five-run extras.
* For two five-run extras with a positive $\ell$, use $(1+z)x+10+6/x$. When both have $\ell=0$, use $2x+C+(6+g)/x$ where
  $$g=\min\{xz(z-1),\,z^5-1+\min(z^4-1,x-4)\}.$$
  This retains the smaller contribution before each comparison in the two-extra argument. With at least twelve four-run extras the spare contribution $2x-5$ in units of $1/x$ is at least $x-4$.
* For three five-run extras take the least cost among the cases of the proof, retaining all prices before comparing them to the target. For example the minimum price for $4j+\ell\ge18$ at $j=1,2,3$ is bounded below by $z^2\min(p,p^2,p^3)$. The minimum handles $p>1$ as well. The function named `three_floor` records these cases explicitly.

## Reproduction

Use Python 3.10 or newer with assertions enabled and Node.js. Run these commands in this directory in the full research checkout or archive. The score calculations need the earlier files in neighboring directories.

    python -I -B compare.py
    node direct.mjs
    python -I -B test.py

[Python](compare.py) checks the advances around all 7,710 nonconstant circles and recovers the two lists of extras. [JavaScript](direct.mjs) compares all seven rules by directly summing the weights of the 131,072 words for each of 32 matrices. [Rational tests](test.py) check both sides of the boundaries and compare with the earlier bounds. These examples test the implementations. The proof above covers real weights throughout the stated regions.

To apply the rule from Python, pass integer or rational weights for 00, 01, 10 and 11 in that order. The selector handles an exchange of the letters automatically.

    from compare import bounds, selector
    result = bounds(1, 1511, 1, 6)
    assert result.lower == result.upper
    print(result.table)
    choose = selector(1, 1511, 1, 6)
    print(choose(12345))

The [JavaScript reader](replay.mjs) checks each exclusion with built-in modules.

    node replay.mjs tail3
    node replay.mjs tail2
    node replay.mjs tail1
    node replay.mjs peak
    node replay.mjs pair
    node replay.mjs split
    node replay.mjs carry
    node replay.mjs last

For the [Python reader](verify.py) use, for example, `python -I -B verify.py last`. The optional flag `--native` uses MiniSat propagation with `python-sat==1.9.dev27`. See [checks.txt](checks.txt) for both readers and the [previous supplement](../unequal-16/#reproduction) for the inherited proofs.

This is separate from manuscript 5.2. Glucose found the certificates. OpenAI Codex assisted extensively with the research, proofs, computation, testing and writing. Checks are local. Independent review of this supplement is pending.

# How much information must a better DNA sampler use?

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · Research supplement · Independent review pending

At width 16 and sample length 1 the [public table](../binary-optimum/) makes 2,021,161,878 changes on the 17,179,869,184 possible DNA transitions. We give a necessary test for **any** forward rule that would do better.

Fix a reference letter for each possible set of three or four letters. It can differ from set to set, with no global ranking. The test looks for certain changes in the output when the window contains the same set of letters and the same positions of the reference letter, but the other letters are rearranged or replaced. With one fixed reference per set, the test involves exactly **26,778,679 distinct windows out of 4,294,967,296**, or about **0.62349%**. It imposes no extra conditions on the other 4,268,188,617 windows. Forwardness throughout is assumed.

**If all the comparisons agree, no improvement is possible.** A disagreement is necessary for a better result and gives no guarantee of improvement. In particular, seeing which letters are present and all positions of one designated letter per set is insufficient to beat the table. Even using the full window everywhere outside the tested set cannot help if the tested comparisons still agree.

The unrestricted interval for DNA remains 2,021,161,090 through 2,021,161,878. The new result narrows the search for a better rule. It does not shrink that numerical interval.

## Try the test

From this directory, use Python 3.10 or later with assertions enabled. The standard library suffices. The neighboring binary-optimum directory is needed for the sample rule.

    python -I screen.py
    python -I demo.py

The function `screen(rule, symbols, anchor)` in [screen.py](screen.py) takes a callable on sixteen-character strings returning an offset from 0 to 15. Pass the letters of the set in any fixed order and one of those letters as the anchor. It returns `None` if the comparisons agree on that set. Otherwise it reports two windows, their offsets and the thresholds where they disagree. The demo runs our table on ACG, ACT, AGT, CGT and ACGT, choosing the first letter of each as its anchor. It also demonstrates a different forward rule that fails a comparison.

If each of the five sets has **some** anchor with agreement, the result follows. Thus a better rule must have at least one set on which **every** anchor gives a disagreement. Each call may use its own fixed order for the remaining letters. The count of 26,778,679 uses one call per set and counts each distinct input within a call once.

## What the test certifies

Use the [model of Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). When a window slides, a move from offset $u$ to offset $v$ advances the chosen absolute position by $1+v-u$. This is nonnegative for a forward rule. A positive advance is charged. Since 17 is prime, nonconstant circular words of length 17 have 17 distinct rotations. Their advances sum to 17 and none exceeds 16, so they cost at least two. Call any excess above two the extra cost of the circle. Each constant contributes one charge.

The **support** of a word is the set of distinct letters in it. Separate the circles by their exact supports. For an anchor in a support $S$, call its positions zero and the remaining positions one. Write $b=|S|-1$.

| Exact support size | Number of supports on DNA | Extra cost forced on each | Contribution |
|---:|---:|---:|---:|
| 2 | 6 | 1 | 6 |
| 3 | 4 | 62 | 248 |
| 4 | 1 | 540 | 540 |

The first row holds without any test by the [binary contradiction](../counterexample-16-1/). We prove the other rows separately below. Adding 794 to the ordinary bound $4+2(4^{17}-4)/17$ gives 2,021,161,878. The public table attains this count and passes the test. Its exceptional mask has six ones. The numbers 62 and 540 count assignments to six places using every one of two or three available labels.

## Proof for one support

Fix $b=2$ or $3$, the anchor, and the order of the other $b$ letters. Put $T=62$ or $540$, respectively. Suppose the extra cost on this exact support is **less than $T$** and all tested comparisons for this support agree. We will contradict a finite certificate.

Orient a nonconstant binary circle by its least rotation, let $r$ denote the number of ones and call the hidden position $h$. The visible window is the next sixteen letters starting just after $h$. A filling assigns letters other than the anchor to the ones, using every such letter at least once. Two different fillings give different circles, since the orientation of the binary pattern is unique. All rotations of a fixed filling have equal weight.

### Constructing binary offsets for the proof

Use a variable for the offset at each binary window. We only need a consistent interpretation of the clauses retained by the proof.

* **Three through six ones in the visible window.** Require identical offsets for all fillings with exactly this support. Use that common offset. These comparisons form the first part of the test.
* **Circles with three ones.** Pick a filling minimizing the cost. When a zero is hidden, the offset above applies. When a one is hidden, use the actual offset in this particular filling. Each such two-one window has only one possible extension by a hidden one, so these assignments never conflict. No constraint for circles with fewer than three ones is used. This also covers the case where hiding a letter reduces the support.
* **Circles with four, five or six ones.** The common offsets define a forward binary rule on each circle. To check a step, fill the two successively hidden positions, when both are ones, with the same non-anchor letter. Give that letter two copies if just one of the two positions is a one. There are enough ones to realize all $b$ non-anchor letters and preserve the full support in both windows. When neither hole is a one, any filling suffices. Forwardness of the actual rule implies the required inequality. Different steps may use different fillings.
* **Circles with seven or more ones.** For seven ones there are 112 fillings for two other letters and 630 for three where each of them occurs at least twice. Use the first $T$ in lexicographic order, indexed by the fixed letter order. At larger $r$, append copies of the first non-anchor letter to each seven-place string. The resulting $T$ fillings are still distinct. Since total extra cost is below $T$, at least one of them costs exactly two. Use the actual choices of one such filling in this circle. Even if the anchor itself occurs only once, this argument uses an actual filling and accommodates the missing-anchor window.

### Joining the large circles

Here is the second part of the test. A window with $k$ ones can occur only in the two circles formed by prefixing zero or one, with $r=k$ or $k+1$. It occurs only once in each. For $k=6$ the full-support comparisons above already cover the link to the seven-one circle, because all non-anchor letters are repeated there and the anchor remains visible. A window with sixteen ones is needed only in the sixteen-one circle.

For $7\le k\le15$, inspect the retained threshold literals for that window in the two circles. If both use it, take the union of their queried thresholds. For each of the two circles, project the $T$ prescribed fillings onto the visible window. Require the answer to each queried comparison “is the offset at least $j$?” to agree across this combined list, after deduplication. These windows have the full support, since the anchor is visible and every other letter was repeated.

The resulting agreement permits either chosen offset as the value of the shared variable. It preserves all the queried literals and makes its threshold sequence monotone. If only one circle uses a window, take its offset. If neither does, use any legal value. The extra flag constraints described below involve windows with at most six ones. Consequently there is no other link between the large circles. This argument uses just the retained clauses. We do not require the assembled large-circle choices to satisfy omitted clauses.

### Budget for small circles

A binary circle is exceptional if it costs more than two. A forward exceptional circle selects at least three distinct absolute positions. Indeed the positive advances have total 17, so their successive partial sums before the final return are distinct modulo 17. Choose three different positions selected at three holes, including at least one hole hiding a zero. Such a hole exists and its selected position can always be chosen first. At most two of these holes hide ones.

For $r=4,5,6$, keep the full support at these three holes by requiring the non-anchor letters at the at most two specified one positions to occur at least twice. Every such filling must therefore select at least three distinct positions and pay extra. If the zero holes alone select three different positions, **every** filling pays extra. For $r=3$ the minimum-cost filling determines the exception, so an exception costs extra on all six fillings.

| Ones $r$ | Fillings per support, $b=2,3$ | Guaranteed paying fillings for an exception, $b=2,3$ | Budget units | Units if zero holes already force three choices |
|---:|---:|---:|---:|---:|
| 3 | 6, 6 | 6, 6 | 1 | 1 |
| 4 | 14, 36 | 10, 6 | 1 | 6 |
| 5 | 30, 150 | 26, 72 | 9 | 25 |
| 6 | 62, 540 | 58, 366 | 55 | 90 |

[The counting script](counts.py) enumerates the fillings and checks every possible pair of one positions. Each unit represents at least $T/90$ actual extra cost, rounding down conservatively. Since the tested circles represent disjoint sets of fillings, at most 89 units can be spent. In particular no six-one circle can have three or more positions selected at zero holes.

### The contradiction

[obstruction.py](obstruction.py) regenerates 9,456,070 clauses using 1,331,854 variable indices. The basic [binary proof](../counterexample-16-1/) explains the threshold and position clauses. Each window has fifteen nested threshold variables. For every circle with three to sixteen ones, require forwardness and record any selected absolute position. For a two-charge circle, whenever one of its two selected positions is hidden, the other is forced. The two-charge choices constructed above therefore satisfy the retained clauses of this type.

One Boolean flag per small circle disables that last implication on exceptions. For four or five ones, a second flag can exempt the zero holes from their two-position cap. Set it precisely when the zero holes use three or more positions. For six ones there is no exemption. A sequential counter on the positions selected at zero holes enforces this cap. Its two prefix variables record one or more and two or more selections, and a third is forbidden. The first flag costs 1, 1, 9 or 55 units respectively. The second adds 5 or 16. A second flag implies the first. The weighted prefix counter works as in the [weighted proof](../weighted-16/). Actual partial counts witness feasibility if the budget is respected.

The construction would satisfy all 559,613 retained clauses. Instead the checker derives a contradiction by reverse unit propagation using [used.gz](used.gz) and [proof.gz](proof.gz). This proves the claimed lower bound for the support. The proof was found using Glucose3 and shortened by tracing dependencies. Neither the solver nor the shortening procedure is trusted by the checker.

## Replay and audit

Run these from this directory with assertions enabled. The first two commands recheck the two-letter lower bound and the table. The long obstruction replay can take several minutes.

    python -I ../counterexample-16-1/run.py
    python -I ../binary-optimum/verify.py
    python -I obstruction.py
    python -I counts.py
    python -I crosscheck.py
    python -I screen.py
    python -I demo.py

[masks.py](masks.py) locates the two-sided threshold references using the retained row indices. [crosscheck.py](crosscheck.py) compares the result against the signed literals of the actual clauses. There are 18,073 shared masks in the high range. The test uses 2,014,286 windows for each exact three-letter set and 18,721,535 windows for the four-letter set. Different supports and different masks within a support give disjoint windows. The optional command `node audit.mjs` counts the same windows independently. See [checks.txt](checks.txt).

This is a computer-assisted research result developed with extensive use of OpenAI Codex (GPT-6) for the mathematics, code, verification and writing. It has not received external sign-off or formal Lean verification. No claim of priority is made.

# The exact switch between two forward sampling rules

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · Supplement to [Draft 4](../Forward-Sampling.pdf) · Author checks only

[Two-table selector](measure.py) · [New table](offsets.bin) · [Proof checker](obstruction.py) · [MiniSat replay](audit.py) · [Direct count](direct.mjs) · [Results](checks.txt)

**When should a sampler change its rule?** Take sixteen independent letters, pick one position, slide the window by one, and repeat. The absolute position can stay put or move forward. For two letters, the best rule changes when the more frequent letter is about **5.09655 times as common** as the other. Two fixed 64 KiB tables suffice to reach the minimum for every frequency ratio. Each of the two rules is optimal on one side of the cutoff. Other rules can tie them.

For larger alphabets we solve the same optimization within the following family. Fix a priority order. A rule sees the first letter in the order that occurs in the window and all positions occupied by that letter. **Check rarer letters first**, then use the ratio of the combined frequency of the remaining letters to the frequency of the first present letter to choose a table. This works even with highly unequal frequencies.

The unrestricted four-letter optimum remains open. Under equal letter frequencies the lower and upper counts are still 2,021,161,090 and 2,021,161,878. The new result gives the exact priority optimum for all alphabet sizes and strengthens the earlier [large-alphabet and biased-source bounds](../skew-16/).

## 1. Statement

Use the model of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) at width 16 and sample length 1. Letters are independent with common distribution $p_1,\ldots,p_q>0$ and $\sum_i p_i=1$. The density is the probability that the selected absolute position changes. Its necklace lower bound is

$$L=\sum_i p_i^{17}+\frac{2}{17}\left(1-\sum_i p_i^{17}\right).$$

Call density minus L the **excess**. For $x\le y$ put

$$P(x,y)=x^{11}y^6,\qquad Q(x,y)=4x^{12}y^5+5x^{13}y^4+3x^{14}y^3.$$

Write $F(x,y)=\min(P(x,y),Q(x,y))$ for $0\le x\le y$, and extend F symmetrically by swapping its arguments. In particular $F(x,0)=0$. The positive switch ratio $\rho$ satisfies

$$\rho^3=4\rho^2+5\rho+3,\qquad 5.096551836360<\rho<5.096551836361.$$

Indeed $Q/P=4/z+5/z^2+3/z^3$ is strictly decreasing for $z=y/x>0$. The bounds use integer comparisons at the two rational endpoints.

**Binary theorem.** On two letters of probabilities $x,y$, the minimum density over all deterministic forward rules is $L+F(x,y)$. More generally, F gives the excess contribution from the nonconstant circles on that pair at the optimum for the pair, even when its masses are left unnormalized.

**Priority theorem.** Sort the letters by nondecreasing probability. For $s_i=\sum_{j>i}p_j$ the least density in the priority family, optimizing over orders as well as tables, is

$$L+\sum_{i=1}^{q-1}F(p_i,s_i).$$

For an unrestricted rule the optimum is at least $L+\sum_{i<j}F(p_i,p_j)$. This follows by restriction to each pair. Their nonconstant circles are disjoint. The priority theorem provides an upper bound for the unrestricted problem.

## 2. Four finite exclusions

On a circular word of length 17, place a hole at each position h in turn. The visible window consists of the next sixteen letters. At a shift from offset u to offset v the absolute advance is $1+v-u$. It lies between 0 and 16 and the 17 advances sum to 17. A positive advance costs one move. A nonconstant circle has 17 distinct rotations, each with the same probability, and costs at least two moves. Constants cost one per distinct rotation. This proves the formula for L. An extra move on a nonconstant circle contributes the probability of **one** of its rotations.

For a binary rule let $E_j$ be the number of extra moves summed over circles with j ones. Only nonconstant circles enter these counts. Throughout this section suppose $E_6=\cdots=E_{16}=0$. The following simultaneous upper bounds are impossible.

| Case | $E_5$ at most | $E_4$ at most | $E_3$ at most | Mask and deduction trace |
|---|---:|---:|---:|---|
| 3 | 3 | unrestricted | unrestricted | [Mask](../skew-16/used.gz) · [Trace](../skew-16/proof.gz) |
| 44 | 4 | 4 | unrestricted | [Mask](44-used.gz) · [Trace](44-proof.gz) |
| 51 | 5 | 1 | unrestricted | [Mask](51-used.gz) · [Trace](51-proof.gz) |
| 452 | 4 | 5 | 2 | [Mask](452-used.gz) · [Trace](452-proof.gz) |

The first row is reused from the [dominant-letter result](../skew-16/). No endpoint choices are imposed. The limits count excess moves, so a circle with five moves spends three units.

**Encoding.** Give each possible sixteen-bit window fifteen nested thresholds $f(u)\ge j$ for $1\le j\le15$. On each transition require $f(u)\ge j$ to imply $f(v)\ge j-1$ for $2\le j\le15$. These constraints express forwardness. The two omitted constant transitions are automatically forward.

Use a Boolean indicator for each position ever chosen on a circle, indexed by the rotation starting there. Whenever the window at hole h selects position p, its indicator is forced true. On a circle with exactly two moves the selector uses exactly two positions. In fact on any nonconstant circle the number of distinct selected positions equals the number of moves, since the positive advances make one full turn and each intermediate partial sum lies strictly between 0 and 17. Thus if h and p are both selected and distinct, on a two-move circle the choice at hole h is forced to be p. Require these implications for all circles with at least six ones. In a budgeted group allow the first overflow flag to disable the implications on that circle. Groups with fewer ones than the last budgeted group require only forwardness.

**Counters.** In a group with cap d, count the selected positions around each circle in rotation order. For each of the first sixteen prefixes create $d+2$ flags for reaching the corresponding counts. Carry a reached threshold to the next prefix, and advance it by one if the next position is selected. A selected position also forces the first threshold. Forbid any count above $d+2$. The last update only needs to keep the d thresholds for reaching 3 through $d+2$ positions. These are the overflow flags. A second prefix counter over all such flags in the group imposes the total cap d. The different groups have separate budgets.

If an excluded rule existed, the actual window offsets, selected positions and prefix counts would satisfy all these clauses. This direction alone suffices for a contradiction. The checker reconstructs the clauses, keeps the subset identified by the mask, and checks every necessary deduction by reverse unit propagation. Removing clauses preserves satisfiability. The [other implementation](audit.py) uses string rotations and MiniSat. Both replays are local author checks.

## 3. The exact binary minimum

Label the heavier letter 1. For $0<x\le y$ write $z=y/x\ge1$. Divide the excess by $x^{17}$, obtaining $\sum_{j=1}^{16}E_j z^j$. If any $E_j$ with $j\ge6$ is positive, the sum is at least $z^6$. Otherwise apply Section 2.

* Case 3 forces $E_5\ge4$. If $E_5=4$, case 44 forces $E_4\ge5$. Therefore for $1\le z\le5$ the sum is at least $z^6$. Indeed $5z^5\ge z^6$ and $4z^5+5z^4-z^6=z^4(5-z)(z+1)\ge0$.
* Now take $z\ge5$. If $E_5=4$ and $E_4=5$, case 452 forces $E_3\ge3$. This gives $R=4z^5+5z^4+3z^3$. For $E_5=4$ and $E_4\ge6$, the lower bound $4z^5+6z^4$ exceeds R by $z^3(z-3)$.
* If $E_5=5$, case 51 forces $E_4\ge2$. Here $5z^5+2z^4-R=z^3(z^2-3z-3)>0$. If $E_5\ge6$, $6z^5$ is larger still.

Thus the scaled lower bound is $\min(z^6,R)$. The following two tables attain the two polynomials. The entries are extra moves at each weight. All other weights have zero excess.

| Table | $E_3$ | $E_4$ | $E_5$ | $E_6$ |
|---|---:|---:|---:|---:|
| [P](../binary-optimum/offsets.bin) | 0 | 0 | 0 | 1 |
| [Q](offsets.bin) | 3 | 5 | 4 | 0 |

Each byte is a zero-based offset indexed by the sixteen visible bits, with the first bit most significant. The rotation checker in [measure.py](measure.py) tests all 7,710 nonconstant circles. [direct.mjs](direct.mjs) instead visits all 131,072 oriented binary inputs and counts moves per weight. Both verify forwardness and the endpoint values at indices 32767 and 65534. Multiplying by $x^{17}$ proves the binary theorem.

## 4. From pairs to priority rules

Fix an order. Consider circles whose first present letter has mass a, with remaining total mass b after it in the order. Mark that letter by zero and all later letters by one. The priority information determines a binary table for every window with at least one zero. If the circle has at least two zeros, each window sees the first present letter. If it has exactly one zero, only one window can hide it. Complete the all-ones table entry using a filling that minimizes the cost of this unique-zero circle. Both comparisons at that hole come from this actual filling. All other comparisons are fixed. This gives a forward binary table, including the trivial constant comparisons, with no greater cost than the actual rule on any filling of any mask in the layer.

A fixed oriented mask with r ones has total filling mass $a^{17-r}b^r$. Each nonconstant binary mask has a unique least rotation, so summing over fillings counts each concrete circle once. The binary theorem forces excess at least $F(a,b)$ in this layer. Add these bounds over all layers.

For an ascending order $a\le b$ except at the last letter, which has no nonconstant layer of its own. Pick the cheaper of P and Q at each rank. When the sole zero disappears, the previous and next offsets are 0 and 15 in both tables. Thus any choice t in the intervening window gives two positive advances $1+t$ and $16-t$. This preserves both forwardness and the binary cost on all such circles. The lower bound for ascending order is attained. The construction builds on the minimum-mask method of [sobrien032](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/46).

## 5. Why sorting the letters works even across the switch

To finish the priority theorem we must show that the sum of layer lower bounds for an arbitrary order is at least the ascending sum. It suffices to consider two adjacent letter masses $0<a\le b$ with total mass $c\ge0$ after both. We prove

$$F(b,a+c)-F(b,c)\ge F(a,b+c)-F(a,c). \tag{1}$$

This means exchanging b then a for a then b never raises the sum. Earlier and later layers are unchanged. The case $c=0$ follows by symmetry. Below we evaluate P and Q in their displayed argument order even when the first argument is larger. For positive arguments F is at most either polynomial in either order, since in each monomial the first exponent is greater.

For either polynomial T we have

$$T(b,a+c)-T(b,c)\ge T(a,b+c)-T(a,c). \tag{2}$$

Indeed for each monomial $x^r y^s$ in T, expanding the differences reduces this to $b^r a^j\ge a^r b^j$ for $1\le j\le s<r$.

**Case A.** Suppose $b>a+c$. Choose T attaining $F(b,a+c)=T(a+c,b)$. For each monomial,

$$b^s((a+c)^r-c^r)\ge b^s a^{r-s}(a+c)^s\ge a^r(b+c)^s.$$

For the first inequality, divide by $(a+c)^r$ inside the comparison and use $(c/(a+c))^r+(a/(a+c))^{r-s}\le1$. The second follows from $b(a+c)\ge a(b+c)$. The left side of (1) is at least $T(a+c,b)-T(c,b)$, and the right side is at most $T(a,b+c)$. This proves (1).

**Case B.** Suppose $b\le a+c\le\rho b$. The positive term on the left of (1) equals $P(b,a+c)$.

* If $c<a$, then $b+c\le a+2c<3a$, so $F(a,b+c)=P(a,b+c)$. For $t\ge c$ the correction $P(t,c)-F(t,c)$ is nondecreasing in t. To see this, $F(t,c)=\min(P(c,t),Q(c,t))$. For either polynomial in this minimum, its derivative in t on its active interval is at most $6F(t,c)/t$ since the second exponents are at most six. Meanwhile the derivative of $P(t,c)$ is $11P(t,c)/t$ and $P(t,c)\ge F(t,c)$. Continuity gives the assertion across the switch. Add the larger correction on the left and the smaller on the right of (2) with T equal to P.
* If $a\le c\le\rho a$, then $F(a,c)=P(a,c)$. The left side of (1) is at least the left side of (2) with T equal to P, and the right side of (1) is at most its right side.
* If $c>\rho a$, the right side of (1) is an increment of Q. On $y\ge c$ we have $Q(a,y)\le P(a,y)$, and $Q_y(a,y)\le5Q(a,y)/y\le P_y(a,y)$. Integration bounds this increment by the corresponding increment of P. Apply (2) as before.

**Case C.** Suppose $a+c>\rho b$. Then $c>(\rho-1)b>b$ and both positive terms in (1) use Q. If $c\ge\rho a$, the right side is an increment of Q and the left side is at least the corresponding increment of Q. Apply (2).

It remains to consider $c<\rho a$. Both subtracted terms use P. For $a\le t\le b$ put $y=a+b+c-t$. We have $y\ge a+c>\rho b>5t$. All three monomials contribute positively to $Q_x(t,y)-Q_y(t,y)$. The first alone gives

$$Q_x(t,y)-Q_y(t,y)\ge4t^{11}y^5(12-5t/y)>44t^{11}y^5.$$

Since $c<\rho a<6a$,

$$4ty^5/c^6\ge4(a/c)(1+a/c)^5>(4/6)(7/6)^5>1.$$

It follows that the derivative of $Q(t,a+b+c-t)$ is at least $11t^{10}c^6$, the derivative of $P(t,c)$. Integrate from a to b to obtain (1). This completes the proof.

## 6. Examples and limits

For a uniform alphabet of size q, multiply the excess by $q^{17}$ to count extra moves over all inputs. The exact priority excess in counts is

$$\sum_{b=1}^{q-1}\min(b^6,4b^5+5b^4+3b^3).$$

The earlier table is optimal at ranks with at most five later letters in the ascending construction. Use the new one at ranks with six or more. The sum includes all nonconstant input circles exactly once through their first present letter.

| Alphabet size | Exact priority excess | Total priority moves | All inputs |
|---|---:|---:|---:|
| 2 | 1 | 15,423 | 131,072 |
| 4 | 794 | 2,021,161,878 | 17,179,869,184 |
| 6 | 20,515 | 1,991,371,719,901 | 16,926,659,444,736 |
| 7 | 58,747 | 27,368,295,821,954 | 232,630,513,987,207 |
| 8 | 139,009 | 264,917,625,278,457 | 2,251,799,813,685,248 |

For DNA probabilities 0.1, 0.1, 0.1 and 0.7, the unrestricted excess lies between $240789/10^{17}$ and $504538/10^{17}$. The upper endpoint is exact in the priority family. Using P alone in ascending order gives $911234/10^{17}$ excess. The saving is about 44.63% of that excess but only about one move per 246 billion shifts. This is a theoretical comparison for independent symbols. It establishes no gain in real search speed or accuracy.

### Reproduce

From the root of the checkout or unpacked archive, use Python 3.12 with assertions enabled. The first two commands require only the standard library and the files in the archive. The third uses Node.js. The optional last check uses python-sat 1.9.dev27.

    python -I -B threshold-16/obstruction.py
    python -I -B threshold-16/measure.py
    node threshold-16/direct.mjs
    python -I -B threshold-16/audit.py

The [results log](checks.txt) includes the clause and deduction counts. The numerical swap tests illustrate the cases of Section 5. The analytic inequalities establish the claim on the continuum of possible probabilities. To sample an actual window, call `selector([1, 1, 1, 7])` in [measure.py](measure.py) once, then call the returned function on sixteen integer labels from 0 to 3. The result is a zero-based offset.

Glucose was used for proof discovery. The table was found by restricting exceptional circles and solving for offset thresholds, then checked by exhaustive enumeration. OpenAI Codex (GPT-6) contributed extensively to the mathematics, code, checking and writing. All checks here are by the same contributor. Independent review and formalization are pending. No claim of priority is made.

# Pricing neighboring letters on a circle

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A binary rule sees 16 letters and picks an offset from 0 to 15. When the window slides, the selected absolute position must stay fixed or move right. For a **circular** distribution on 17 letters, three fixed tables give the minimum probability of a move over **all** deterministic forward rules throughout the parameter range below.

The model includes a weight for the edge from the last letter back to the first. That edge makes rotations equally likely. The [open-chain calculation](../histogram-16/Repeat.md) has a different distribution and optimizes over a smaller family of rules.

## Model and answer

Give transitions 00, 01, 10 and 11 positive weights $a,b,c,d$, respectively. A word has weight equal to the product of the 17 transition weights around the circle. Draw a word with probability proportional to that weight. Charge one if the selected position moves from the first window to the second. For instance, if the two rows of the weight matrix sum to one, this model starts a Markov chain at a uniformly random bit and conditions on a return to the same bit after 17 steps.

Interchange the names of the bits if necessary so $a\le d$. Put

$$x=bc/a^2,\qquad z=d/a.$$

**Theorem.** Assume $bc\le ad$. The same result holds when $bc>ad$ and $x^5\le2$. The optimal table can be chosen using $x$ alone. Let $\rho$ be the unique positive solution of $\rho^3=4\rho^2+5\rho+3$, approximately 5.09655.

| Range | One optimal rule | Weighted excess divided by $a^{17}$ |
|---|---|---|
| $0<x\le1$ | [21141](21141.bin) | $x^7$ |
| $1\le x\le\rho$ | [18725](18725.bin) | $x^6$ |
| $x\ge\rho$ | [Large-bias table](../threshold-16/offsets.bin) | $4x^5+5x^4+3x^3$ |

At the overlapping endpoints both choices work. The entries are indexed by the 16-bit window, most significant bit first. This classification permits additional minimizers.

Write $\Phi(x)$ for the minimum of the three expressions. The sum of all word weights is

$$Z=\operatorname{tr}\left(\begin{pmatrix}a&b\\c&d\end{pmatrix}^{17}\right).$$

Expanding the trace counts every word once, including the closing edge. Put $K=a^{17}+d^{17}$. The minimum probability of a move is

$$\frac{K+2(Z-K)/17+a^{17}\Phi(x)}{Z}.$$

The constants contribute $K$. All other words have 17 distinct rotations, each equally weighted, and each class costs at least two moves. Hence the first two terms in the numerator give the rotation bound of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) with these weights. The final term prices extra moves.

With all four weights one we get $15{,}423/131{,}072$. With weights $(4,1,1,4)$ the optimum is $120{,}090{,}191{,}952/763{,}068{,}593{,}288$. Here table 21141 incurs only 64 units of excess, compared with 1,024 units for table 18725. The reduction in the full probability of moving is about $1.26\cdot10^{-9}$.

## Why it works

Let $j$ count the 01 edges on the circle and $\ell$ the 11 edges. There are $j$ edges 10, so the number of ones is $r=j+\ell$. One rotation has weight

$$a^{17-2j-\ell}(bc)^j d^\ell=a^{17} x^j z^\ell.$$

We count extra moves in units of $a^{17}$. The two [single-exception rules](README.md) in the table have their only extra move at $(j,\ell)=(7,0)$ and $(6,0)$ respectively. The [large-bias rule](../threshold-16/) has three extra moves at $(3,0)$, five at $(4,0)$ and four at $(5,0)$. This proves the upper bounds.

**When $x\le1$.** Every nonconstant circle has $1\le j\le8$. Exactly two circles have $j=8$, since there must be a single repeated edge and the bits elsewhere alternate. Their representatives are 21845 and 43691. The finite proof below shows that every forward rule has some exceptional circle **outside these two**, even if they can each pay arbitrarily many extra moves. Its cost is at least $x^7$ because $j\le7$, $x\le1$ and $z\ge1$.

**When $1\le x\le z$.** Each extra move costs at least $x^{j+\ell}=x^r$. These comparison weights are precisely the independent-letter weights in the [threshold theorem](../threshold-16/) after dividing by the weight of the all-zero word. That theorem gives the lower bound $\min(x^6,4x^5+5x^4+3x^3)$. Both attaining tables pay only on circles with $\ell=0$, so the comparison is exact on the extra moves. Dividing the polynomial by $x^6$ gives a strictly decreasing function on the positive line, explaining the single switch in this range.

**When $1\le z<x$ and $x^5\le2$.** A listed exception from the [six-location theorem](README.md) has $j=6$ or 7, including after letter exchange. Its cost is at least $x^6$. If none is present, at least two distinct circles are exceptional, each costing at least $x$. The condition gives $2x\ge x^6$. Table 18725 therefore attains the minimum.

The [alternation supplement](../alternation-16/) settles the remaining case $z=1$ for every $x$. It also proves the $x^6$ formula for $1\le x\le\tau$ for all $z\ge1$, where $\tau$ is approximately 4.511405. For $1<z<x$ with $x>\tau$ it gives bounds.

## Larger alphabets

For a positive matrix $W$ on a larger alphabet give each circular word the product of its transition weights as before. Put $Z=\operatorname{tr}(W^{17})$ and $K=\sum_i W_{ii}^{17}$. Suppose every two-letter submatrix satisfies the theorem after relabeling. For each unordered pair $\{i,j\}$ put $a_{ij}=\min(W_{ii},W_{jj})$ and $x_{ij}=W_{ij}W_{ji}/a_{ij}^2$. A lower bound on the move probability is

$$\frac{K+2(Z-K)/17+\sum_{i<j} a_{ij}^{17}\Phi(x_{ij})}{Z}.$$

Indeed, restrict any rule to each pair. Their nonconstant circles are disjoint. The sum adds only their excess to the baseline for all words. With four letters and all weights one this gives the previous lower endpoint of 2,021,161,090 moves. There is no claim of attainment for larger alphabets. For the family of rules that sees the positions of just the first letter present in a priority list, the [priority theorem](Priority.md) gives an exact answer when equal neighbors receive a common multiplier of at least one.

## Check the calculation

[Python](prices.py) counts all binary circles by $(j,\ell)$ and checks the trace recurrence. [JavaScript](prices.mjs) instead sums all 131,072 words directly with integer arithmetic, checking seven examples and all three tables. The neighboring threshold table is required. These calculations establish the witness counts. The lower bounds require the indicated proofs as well.

    python -I -B prices.py
    node prices.mjs

For the finite exclusion at $x\le1$, use the [proof format and checker](README.md) with the alternate option. Keep all 7,710 circles and all forwardness and exact-choice constraints. Omit the two-position implications on just 21845 and 43691. Use no exception or prefix flags. This gives 8,780,684 clauses over 1,114,110 variables. The certificate retains 1,116,977 of those clauses. It has 62,872 proof lines including the terminating empty clause. The resulting contradiction forces some circle with $j\le7$ to pay extra.

    node replay.mjs --alternating
    python -I -B verify.py --alternating

[Retained clauses](alternating-used.gz) · [Proof](alternating-proof.gz) · [Check output](checks.txt). The other two regions use the [independent-weight proof](../threshold-16/) and the [six-location proof](README.md) respectively. These calculations used extensive OpenAI Codex assistance. Independent review is pending.

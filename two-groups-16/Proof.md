# Why the group sizes determine the optimal order

Use the [model and notation](README.md). On circular words, the two types of crossing occur equally often. We therefore write $y=bc$ regardless of group labels. We prove the statement for all positive real weights. The calculator takes rational inputs.

## Counting moves

The weight matrix vanishes on vectors with coordinate sum zero in each group. On vectors constant within each group it acts by the two-by-two matrix in the statement. The trace of its seventeenth power counts closed walks with a distinguished starting point, giving the mass $Z$.

A constant word contributes one move at weight one. A nonconstant word has 17 different rotations since 17 is prime. With offsets $u,v$ in consecutive windows the advance $1+v-u$ is nonnegative and at most 16. Over a whole turn the advances sum to 17, so at least two are positive. This gives the baseline $B$. Each positive advance beyond two on a nonconstant circle is an **extra** and costs the weight of one orientation.

## A binary lower bound using separated positions

For a nonconstant circular binary mask $w$, define $s(w)$ as the maximum number of ones one can choose with no two neighboring on the circle. A run of $r$ ones contributes $\lceil r/2\rceil$. For example, a mask with runs of lengths 1, 2 and 5 has $s=5$. Count extras with multiplicity, writing $F_i$ for their total on masks with $s=i$.

**Lemma.** For $x\ge1$, if the price of an extra on $w$ is at least $x^{s(w)}$, every forward binary table pays at least $\Phi(x)$. If equality of prices holds on masks with isolated ones, the bound is attained.

Here is the finite part. Assume no extra has $s\ge6$. Each row is an **impossible** simultaneous cap on the remaining counts. A dash imposes no condition.

| Case | $F_5$ | $F_4$ | $F_3$ | Files |
|---|---:|---:|---:|---|
| separated | 3 | – | – | [Mask](separated-used.gz) · [Proof](separated-proof.gz) |
| four | 4 | 4 | – | [Mask](four-used.gz) · [Proof](four-proof.gz) |
| tight | 4 | 5 | 2 | [Mask](tight-used.gz) · [Proof](tight-proof.gz) |
| five | 5 | 1 | – | [Mask](five-used.gz) · [Proof](five-proof.gz) |

The [replay argument](#how-to-check-the-exclusions) below checks these exclusions directly. An extra with $s\ge6$ already pays $x^6$. Otherwise $F_5\ge4$. For $1\le x\le5$, five such extras suffice, or four and at least five with $s=4$ suffice because $4x+5\ge x^2$.

Take $x\ge5$. Six at level five suffice since $6x\ge4x+5+3/x$. With exactly five we get at least two at level four and $5x+2\ge4x+5+3/x$. With four we get at least five at level four. A sixth at level four covers $3/x$, and if there are only five then the tight row forces three extras at level three. This proves the lower bound. The [direct census](test.py) checks that tables A, P, Q pay precisely the three terms in $\Phi$ when the prices are exact on isolated ones.

## A letter with an identical partner

Group the nonconstant circles by their first present letter in the chosen order. At each stage remove earlier letters from the alphabet. For the first letter $a$ in the resulting alphabet write zero at each occurrence of $a$, one elsewhere. Windows containing zero use a binary table. Only a circle with a single zero can hide it. Complete the table's all-ones entry using a filling of that circle that minimizes its number of moves. Both shifts using this entry occur in the minimizing filling, so the completed table is forward. Its cost lower-bounds the actual cost for every filling. For each nonconstant mask use one orientation, for instance the least rotation. Every filling of that orientation represents a different concrete circle.

For the next argument allow any positive transition matrix $W$. Suppose the row and column of $a$ agree with those of a different remaining letter $a'$, and $W_{aa}=1$. Define

$$x=\sum_{u\ne a} W_{au}W_{ua}\ge1.$$

The inequality follows from the term $u=a'$. Choose $s(w)$ nonneighboring one positions. Put $a'$ in all other one positions. At the chosen positions allow any letter except $a$. Every edge between fixed positions has weight one, and the two edges incident to each variable position together sum over its choices to $x$. The total weight of just these fillings is $x^{s(w)}$. If all ones are isolated, this counts every filling.

The lemma gives the exact extra cost $\Phi(x)$ for the layer. It can be attained together with **any** forward rule on the remaining alphabet. Indeed in each of A, P, Q, offsets at the windows 011…1 and 11…10 are 0 and 15 respectively. If the sole zero is hidden and the next layer supplies offset $v$, the two advances are $1+v$ and $16-v$, both positive. Thus every layer with such a partner separates from the rest of the optimization. For groups of current sizes $i,j$, taking a letter from the first when $i\ge2$ costs $\Phi(i-1+jy)$.

## An inequality for exchanging two choices

Write $\delta(t)=\Phi(t+y)-\Phi(t)$ for fixed $y>0$. We need just the following comparison for $v>u\ge0$.

$$y\ge1/2\quad\text{or}\quad v-u\ge1/2\qquad\Longrightarrow\qquad\delta(v)>\delta(u).$$

The minimum defining $\Phi$ is not convex at its switches. To verify the comparison let $Q(t)=4t^5+5t^4+3t^3$. The branches are $t^7$ up to 1, $t^6$ up to the root $\alpha$ of $t^3=4t^2+5t+3$ between 5 and 5.1, then $Q(t)$. The cubic has just one positive root by its coefficient signs.

We claim $\Phi'(w)>\Phi'(t)$ whenever $w\ge t+1/2$, away from the two switches. This is immediate in one branch. Crossing 1 from the first into the second, $6(t+1/2)^5>7t^6$ for $0\le t\le1$, since $t+1/2\ge3t/2$. Crossing both switches is immediate from $Q'(5)>7$. Crossing from the second into the third, $Q'(t+1/2)/t^5$ decreases with $t>0$, as its expansion contains only positive multiples of negative powers. At $t=5.1$ it still exceeds 6. This proves the claim. For $y\ge1/2$ integrate $\Phi'(t+y)-\Phi'(t)$ from $u$ to $v$. Otherwise integrate $\Phi'(v+t)-\Phi'(u+t)$ from 0 to $y$. These piecewise-polynomial integrals prove the comparison.

## One letter in a group

Suppose one distinguished letter faces $r$ letters from the other group. At $r=1$ either order exposes the entire binary window. The optimum excess is $\Psi(y)$ by the [binary change-weight theorem](../alternation-16/).

If the distinguished letter comes first, a mask with $l$ runs and $e$ adjacent pairs 11 has filling weight $(ry)^l r^e$. Indeed there are $l+e$ positions to fill and $l$ crossings in each direction. Set $x=ry$. If $x\le r^2$, the layer price is exactly $\Phi(x)$ at optimum. For $x\ge1$ use $s\le l+e/2$, hence $x^{s}\le x^l r^e$. For $x<1$ the [binary change-weight theorem](../alternation-16/) gives the lower bound $\Psi(x)=x^7$ by dropping the factors $r^e$. The three upper tables have extras only on isolated ones and accommodate any following layer.

The remaining $r$ ordinary letters in this order cost $\sum_{k=1}^{r-1}\Phi(k)$ by the identical-partner argument. If an ordinary letter comes first instead and $r\ge2$, it has a partner and costs $\Phi(r-1+y)$ plus the optimum on the shorter suffix.

For $y<1$ and each $k\ge1$ the comparison of increments gives

$$\Phi((k+1)y)-\Phi(ky)<\Phi(k+y)-\Phi(k).$$

The arguments of $\delta$ differ by $k(1-y)$, sufficient whenever $y<1/2$. Since $\Psi(y)=\Phi(y)$ here, induction on $r$ proves that starting with the distinguished letter strictly wins for $r\ge2$.

For $1<y\le r$, summing the strict reverse inequalities for $k=1,\ldots,r-1$ shows that starting with the distinguished letter costs more than

$$\Psi(y)+\sum_{k=1}^{r-1}\Phi(k+y),$$

using $\Psi(y)\le\Phi(y)$. This displayed cost is attained by leaving the distinguished letter in the final pair.

For $y>r\ge2$, starting with that letter costs at least $\Psi(ry)\ge2(ry)^5$ in the first layer alone. This follows by dropping $r^e$ as above and using $ry>4$. The displayed competitor costs at most

$$\frac{29}{4}y^5\big(1+(r-1)(2-1/r)^5\big)<2r^5 y^5.$$

Indeed $Q(t)\le(29/4)t^5$ for $t\ge2$. For $r=2$ the strict numerical inequality follows by substitution. For $r\ge3$ replace $(2-1/r)^5$ by 32. At 3 the coefficient is $471.25<486$, and the right side then increases faster. Therefore for all $y>1$ an ordinary letter must go first while $r\ge2$. Repetition leaves the distinguished letter in either of the last two positions.

## Two groups of arbitrary sizes

The case $y=1$ is uniform, since each circular weight is one. Every order has the same optimum by symmetry. If only one group remains, the same conclusion holds.

Otherwise argue by induction on the remaining number of letters. The preceding section settles singleton groups. For current sizes $i,j\ge2$ both first choices have a partner, even after taking one letter from the opposite group. Compare taking one letter from each group in the two possible orders, followed by the same suffix. The first-group-first cost minus the second-group-first cost is

$$\delta(i-1+(j-1)y)-\delta(j-1+(i-1)y).$$

The two arguments differ by $(i-j)(1-y)$. When $i\ne j$ the comparison applies because either $y\ge1/2$ or the absolute difference exceeds $1/2$. Hence the smaller group strictly wins this comparison for $y<1$, and the larger group strictly wins for $y>1$.

To see why the comparison suffices, suppose a rule starts with the other group. By induction its best continuation can start with a letter from the preferred group. For $y<1$ removing from the larger group leaves the smaller group smaller or tied. For $y>1$ removing from the smaller group leaves the larger group larger. In either event exchanging the two choices strictly improves the cost. At equal sizes both choices have equal optimum by symmetry. This proves all and only the orders in the [statement](README.md).

For $y<1$, exhausting the smaller group and then the larger gives the first sum formula. For $y>1$, first equalize the group sizes. Then each successive pair of choices reduces two equal sizes $k+1,k+1$ to $k,k$ at cost $\Phi(k+(k+1)y)+\Phi(k+ky)$ until the last pair, which costs $\Psi(y)$. At $y=1$ either formula reduces to $\sum_{k=1}^{q-1}\Phi(k)$. All required choices coexist by the offset check above.

## How to check the exclusions

The certificates use the [binary counting method](../binary-complete-16/Proof.md#why-the-certificates-imply-the-exclusions), grouping circles by the maximum number of nonneighboring ones. The numbers of nonconstant rotation classes at $s=1,\ldots,8$ are $2,28,208,880,2112,2688,1536,256$. The [Python reader](verify.py) strips bits greedily from one end of the least rotation. The [JavaScript reader](replay.mjs) splits at zeros and sums half-lengths rounded up. Each reconstructs the constraints independently.

Nested flags encode which offset thresholds 1 through 15 each window reaches. Reaching $h\ge2$ forces the next window to reach $h-1$, encoding forwardness. A flag for each position is forced true when the rule visits it. The number of distinct visited positions equals the number of moves, since the positive advances partition one turn. When only two positions are visited, a window hiding one must choose the other. Prefix counters count visits on each circle, allowing the first two for free. Flags for successive extra visits enter a second counter enforcing each group cap. A first extra visit disables the two-position implications for that circle. In a group with cap zero the two-position implications alone suffice, since hiding a visited position would otherwise force two different choices.

Every putative table satisfying a row would satisfy these constraints by setting the flags to their true meanings. The proof mask selects a subset of the constraints. For each deduction the checkers assume its negation and use unit propagation to obtain a conflict. A final unconditional conflict rules out the row. Glucose was used to find proofs. Both checkers work without that solver. The optional Python argument `--native` uses python-sat for faster propagation. See [checks.txt](checks.txt) for the recorded results.

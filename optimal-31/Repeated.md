# A bound for very persistent sequences

This note studies the same forward sampling problem when a symbol tends to repeat. The argument applies to every width $w\ge 2$ and $k=(m-1)w+1$ with integer $m\ge 1$. Thus each window contains $L=mw$ letters. It also covers $k=1$.

Take q symbols, $q\ge 2$. Start uniformly. From each letter the next letter stays the same with probability $p$ and otherwise is uniform among the other $q-1$. Steps use independent randomness. Define $e=1-p$ and $g=p^{L-1}$. Let $d_*$ be the smallest probability of moving in one shift, over deterministic forward rules on these windows. We measure moves on a stationary source, so the first and second windows have the same distribution.

## Result

Take the length of the first run of equal letters in the window modulo w as the offset. In particular a constant window gets 0. Write R for its move probability. Then

$$
R=p^L + e\sum_{j=0}^{m-1}p^{jw}.
$$

Whenever $g\ge 1/2$,

$$
R-e(1-g)^2 \le d_* \le R.
$$

In particular, for fixed w and m as $e$ tends to zero,

$$
d_*=1-(L-m)e+\frac{L(L-m)}2 e^2+O(e^3).
$$

The same single rule therefore attains the optimum through second order, for every alphabet size in this model. For (15,16) this is $1-28e+420e^2+O(e^3)$. This asymptotic result leaves room for other rules to improve higher-order terms.

## The rule is forward and has the stated rate

If the first run has length r with $2\le r<L$, it shortens by one. The offset either drops by one or goes from 0 to $w-1$, both legal. A constant window has offset 0 and always pays. When $r=1$, the old offset is 1, so any new offset is legal. There is a charge exactly when the next first run has nonzero residue.

Constant windows have probability $g$. For each $1\le j<m$, a run of exactly $jw$ letters at the start of the window has probability $e p^{jw-1}$. If the first two letters differ, which occurs with probability e, the new window begins a fresh run. Its initial residue is zero with probability $g+e\sum_{j=1}^{m-1}p^{jw-1}$. Combining these disjoint cases gives

$$
R=g+e\sum_{j=1}^{m-1}p^{jw-1}
  +e\left(1-g-e\sum_{j=1}^{m-1}p^{jw-1}\right),
$$

which simplifies to the displayed rate.

## A lower bound from paths between constant windows

For $p=1$ the result is immediate. Otherwise consider the infinite stationary sequence with $g\ge 1/2$. A run is long if its length is at least L. After each switch a fresh run has probability g of being long. A path starts when the next letter after a constant window differs. Follow the sliding window until it is constant again. These paths partition the shifts except for shifts entirely within constant stretches. Each excluded shift costs one under every rule.

Starts have probability $ge$ per shift. After a start, there are T short runs of lengths $s_1,\ldots,s_T$ before the next long run. We have $\Pr(T=t)=g(1-g)^t$ for $t\ge0$. Run lengths are independent of the transitions between distinct run labels. The path has $N=L+\sum_i s_i$ shifts. To turn an expected cost difference per path into a rate difference, multiply by $ge$. Indeed each shift inside a path belongs to exactly one start. Summing its cost over all possible distances from that start and using stationarity gives the identity. The path length has finite mean.

Let $c_a$ denote the offset that a competing rule assigns to a constant window of symbol a. If the path starts at a and ends at b, its advances telescope to $N+c_b-c_a$. Every positive advance is at most w. The number of charges must be at least

$$
\left\lceil\frac{N+c_b-c_a}{w}\right\rceil.
$$

We can replace this lower bound by $\lceil N/w\rceil$ **in expectation**, even for a rule that assigns different offsets to different symbols. Let D be the fraction of ordered pairs of distinct symbols for which $c_b>c_a$. By swapping a and b, the fraction with $c_b<c_a$ is also D.

* When $T=0$, the endpoints are a uniform distinct pair and $N=L$ is a multiple of w. The ceiling therefore gains one unit with probability D and never loses one.
* Given any fixed positive T and any short lengths, conditional on the endpoints being distinct their ordered pair is uniform by symmetry. If distinct endpoints are impossible, both offsets agree. The ceiling can lose at most one unit, and only when $c_b<c_a$. This event has conditional probability at most D.

Thus the expected difference between the two ceilings is at least $gD-(1-g)D\ge0$. This is the only step requiring $g\ge1/2$.

## How much can the first-run rule lose?

On that same path the first-run rule pays exactly

$$
m+\sum_i\lceil s_i/w\rceil.
$$

To see this, count the charge when leaving the initial constant window and the later charges as that initial run shrinks through the positive multiples of w below L. These give m. Each short run contributes one charge when it first becomes the leading run if its length is not divisible by w. It contributes another charge for each positive multiple of w it passes through as the leading run, including the initial length when divisible by w. The final long run enters with offset zero.

Subtracting $\lceil N/w\rceil$ leaves a nonnegative difference bounded by $\max(T-1,0)$, since combining two ceilings loses at most one. The expectation of this bound is $(1-g)^2/g$. Multiplying by the start probability $ge$ proves the result. Since $1-g\le (L-1)e$, the gap is at most $(L-1)^2e^3$. Expanding the formula for R gives the stated coefficients.

### A sharper finite bound

For exactly two short runs the loss is one precisely when both residues are nonzero and sum to at most w. Set

$$
u_a=\sum_{j=0}^{m-1} e\,p^{a+jw-1},\qquad
H=\sum_{a,b\ge1,\ a+b\le w}u_a u_b.
$$

Here $u_a$ is the unconditional probability of a short run with nonzero residue a. The expected contribution from exactly two short runs, per start, is $gH$ including the probability that the third run is long. Using the previous geometric bound only for $T\ge3$ gives

$$
0\le R-d_* \le e\left(g^2 H+(1-g)^3(1+g)\right).
$$

The [program](repeated.py) applies this refinement and the [stationary lower bounds](README.md) with exact fractions. It also checks the rate polynomial for small widths by exhaustive enumeration at enough rational probabilities to identify all its coefficients, and tests the path accounting on 1,678 paths. Its [output](repeated.txt) rounds rates to 12 decimal places only for display. These finite tests supplement the proof above.

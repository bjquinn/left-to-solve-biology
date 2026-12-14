# When the two kinds of repeats have different weights

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A rule sees sixteen consecutive bits and picks one position. On each shift it can keep the same position or move right. We want to minimize the probability that it moves. Suppose 00 and 11 carry different weights, and a change of bit can be much more likely than either repeat.

We give an exact answer on a larger range of weights, a bound on the error of a simple approximation for all sufficiently large change weights, and a [new rule](middle.bin) that beats four previous choices on some inputs. The exact result implies a [formula for priority rules](Priority.md) on **every finite alphabet with equal letter weights**, for every positive multiplier on changes.

[Python selector](scores.py) · [Direct enumeration](direct.mjs) · [Four-letter calculation](four.mjs) · [Proof checks](checks.txt)

## Model

The setting is forward sampling as in [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736), here with a specific circular distribution. Give the edges 00, 01, 10 and 11 positive weights $a,b,c,d$. An oriented word of length 17 receives the product of its edge weights **including the closing edge**. Its probability is proportional to this weight. Compare the selected positions in its first and last 16 bits. A linear sample from a Markov chain has a different boundary condition.

Exchange the names of the letters if needed so $a\le d$. Put

$$x=bc/a^2,\qquad z=d/a,\qquad Z=\operatorname{tr}(W^{17}),\qquad K=a^{17}+d^{17},$$

where $W$ has rows $(a,b)$ and $(c,d)$. The trace sums all closed walks with a distinguished start, giving the total mass $Z$. The constants have mass $K$.

A table $T$ assigns every 16-bit window a zero-based offset in $[0,15]$. On each shift from $u$ to $v$ its advance $1+T[v]-T[u]$ must be nonnegative. A move means a positive advance. Each nonconstant circle has 17 distinct rotations because 17 is prime. The advances over one turn sum to 17 and none exceeds 16. So each such circle costs at least two moves. Each constant word costs one.

On a nonconstant circle let $j$ count the edges 01, equivalently the runs of ones, and let $\ell$ count the edges 11. There are also $j$ edges 10, so the weight of any orientation is $a^{17}x^jz^\ell$. Count each move above two on the circle as an extra move. Let $D(x,z)$ be the least sum of $x^jz^\ell$ over these extra moves across all nonconstant circles. The minimum probability over all deterministic forward tables is

$$\frac{K+2(Z-K)/17+a^{17}D(x,z)}{Z}.$$

## Five rules

Each file stores 65,536 one-byte offsets, indexed by the bits of the window with the oldest bit most significant. The formulas give the excess in units of $a^{17}$.

| Table | Excess |
|---|---|
| [$A$](../six-exceptions/21141.bin) | $x^7$ |
| [$P$](../six-exceptions/18725.bin) | $x^6$ |
| [$Q$](../threshold-16/offsets.bin) | $4x^5+5x^4+3x^3$ |
| [$U$](../alternation-16/runs.bin) | $2x^5+(6+z+z^2+z^3+z^4)x^4+(4+z^6+z^7)x^3$ |
| [$M$](middle.bin), new | $3x^5+(4+3z+3z^2)x^4+(3+2z+z^2+2z^3)x^3$ |

The choice between $Q,U,M$ illustrates a tradeoff. Table $U$ spends only two extra moves on circles with five runs, but one of its four-run moves has multiplier $z^4$. Table $Q$ spends four at five runs and avoids all repeat multipliers. Table $M$ spends three at five runs and limits the four-run multipliers to $z^2$.

At $(a,b,c,d)=(1,8,16,4)$, $x=128$ and $z=4$. The best of the first four rules is $Q$, with excess 138,787,422,208. Table $M$ gives 120,584,142,848. This saves **13.12% of the excess**. The baseline is already 3,223,723,610,665,571,585, and the total mass is 27,401,650,561,808,339,585. The saving in the full rate is only about **0.000664 moves per million shifts**. We have neither proved optimality of $M$ at this input nor measured a speedup on real sequence data.

## Exact regions

Write $\Phi(x)=\min(A,P,Q)$ and $\Psi(x)=\min(A,P,U(x,1))$, using the table names for their costs. The [equal-repeat theorem](../alternation-16/) gives $D(x,1)=\Psi(x)$. Since $z\ge1$ cannot reduce a table's cost, $D(x,z)\ge\Psi(x)$ everywhere. Up to the unique positive root $\tau$ of $\tau^3=2\tau^2+10\tau+6$, approximately 4.511405, table $A$ or $P$ attains that lower bound for every $z$.

**Theorem.** We have $D(x,z)=\Phi(x)$ whenever at least one of these conditions holds.

* $0<x\le\tau$.
* $x\le z^2$.
* $z\ge3$ and $x\le2z^2$.
* $z\ge6$ and $x\le3z^2$.

This extends the [previous region](../six-exceptions/Prices.md) $x\le z$. At some other finite inputs the bounds below differ. The [priority theorem](Priority.md) needs only the exact regions and $z=1$.

## Six finite exclusions

Write $E_j$ for the number of extra moves on circles with $j$ runs, summed over all $\ell$. If $E_6=E_7=E_8=0$, the [earlier exclusions](../alternation-16/#proof-by-run-counts) imply $E_5\ge2$. When $E_5$ is 2, 3 or 4 they imply $E_4\ge10,8,5$ respectively.

The next six rows are new. **Every row is impossible** under the common assumptions $E_6=E_7=E_8=0$ and that all five-run extras have $\ell=0$. Restrictions within a row apply simultaneously. Omitted counts are unrestricted. A restriction on $\ell$ applies only to the extra moves at the indicated run count.

| Case | $E_5$ at most | Restrictions at four runs | Restrictions at three runs | Certificate |
|---|---:|---|---|---|
| two | 2 | $\ell\le3$ | none | [Mask](two-used.gz) · [Proof](two-proof.gz) |
| three | 3 | $\ell\le1$ | none | [Mask](three-used.gz) · [Proof](three-proof.gz) |
| edge | 3 | $\ell\le2$, at most two extras at $\ell=2$ | $\ell\le4$ | [Mask](edge-used.gz) · [Proof](edge-proof.gz) |
| four | 4 | $E_4\le5$, $\ell=0$ | $E_3\le2$ | [Mask](four-used.gz) · [Proof](four-proof.gz) |
| five | 5 | $E_4\le1$ | none | [Mask](five-used.gz) · [Proof](five-proof.gz) |
| border | 3 | $E_4\le8$, $\ell\le2$ | $E_3\le2$ | [Mask](border-used.gz) · [Proof](border-proof.gz) |

For instance, the first row forces at least one extra move at four runs with $\ell\ge4$ if exactly two extras occur at five runs and both have $\ell=0$. It places no cap on the number of four-run extras at smaller $\ell$.

### Why the certificates imply these exclusions

Use the [counting construction](../alternation-16/#what-the-six-proofs-establish) with groups determined by both $j$ and $\ell$.

1. Encode each offset by nested flags $T[u]\ge i$ for $1\le i\le15$. For every shift, $T[u]\ge i$ implies $T[v]\ge i-1$ when $i\ge2$.
2. On a restricted circle the window at hole $h$ starts just after position $h$. A chosen offset $i$ forces a visit flag for position $h+1+i$ modulo 17. The number of distinct visits equals the number of moves. The positive advances partition one turn of length 17, so the intermediate cumulative distances are distinct and strictly between 0 and 17.
3. With two visits, hiding either visited position forces the choice of the other. For distinct positions $h,p$, their visit flags therefore imply the choice of $p$ at hole $h$ on a circle forbidden to have any extras. On a circle with a budget, the first overflow flag below disables this implication if the circle has extra visits.
4. For a group of capacity $c$, use a prefix count of visited positions on each circle, up to $c+2$. A true visit forces a count of at least one, previous thresholds persist, and a new visit increases a reached threshold by one. Forbid a visit after reaching $c+2$. At the last step retain the thresholds 3 through $c+2$ as overflow flags. A circle with $e$ extra moves forces at least its first $e$ flags. A second prefix count limits the sum of overflow flags over the group to $c$.

Any table meeting a row's requirements would give a satisfying assignment by setting the flags to the actual offsets, visits and counts. The readers regenerate these clauses. A mask byte per clause selects a subset sufficient for the contradiction. For each proposed deduction the readers assume its negation and propagate forced literals until a conflict. This justifies the deduction by reverse unit propagation. A conflict with no assumptions refutes the subset, hence the full constraints. The search solver is unnecessary for checking the result.

## Computing a lower bound

Suppose $x>\tau>9/2$ and measure cost in units of $x^5$. Write $Q'=4+5/x+3/x^2$. In the following table take the minimum of the ten expressions in the right column. This gives a lower bound on $D(x,z)/x^5$. One can also take the maximum of this bound and $\Psi(x)/x^5$.

Below the first row assume no extras at six or more runs. Within each run count, use the rows in order.

| Case | Lower bound in scaled units |
|---|---|
| Any extra at six or more runs | $x$ |
| Cases charged at least $Q'$ as detailed below | $Q'$ |
| $E_5=4$, $E_4=5$, some extra at either level has $\ell>0$ | $4+(4+z)/x$ |
| $E_5=5$, some five-run extra has $\ell>0$ | $4+z$ |
| $E_5=2$, some five-run extra has $\ell>0$ | $1+z+10/x$ |
| $E_5=2$, otherwise | $2+(9+z^4)/x$ |
| $E_5=3$, some five-run extra has $\ell>0$ | $2+z+8/x$ |
| $E_5=3$, some four-run extra has $\ell\ge3$ | $3+(7+z^3)/x$ |
| $E_5=3$, some three-run extra has $\ell\ge5$ | $3+(7+z^2)/x+z^5/x^2$ |
| $E_5=3$, otherwise | $3+(5+3z^2)/x+3/x^2$ |

Here is the case split justifying the table.

* Six or more extras at five runs already cost at least $6>Q'$. With five extras all at $\ell=0$, case **five** forces at least two four-run extras. Then $5+2/x>Q'$.
* With four five-run extras we need at least five four-run extras. Six or more give $4+6/x\ge Q'$. If there are exactly five and all extras at both levels have $\ell=0$, case **four** forces $E_3\ge3$, giving $Q'$. Otherwise the least surcharge for a positive $\ell$ is $(z-1)/x$.
* With two five-run extras we need at least ten four-run extras. If both five-run extras have $\ell=0$, case **two** forces a four-run multiplier of at least $z^4$.
* With three five-run extras we need at least eight four-run extras. If all five-run extras have $\ell=0$, case **three** forces a four-run multiplier of at least $z^2$. A four-run extra with $\ell\ge3$ or a three-run extra with $\ell\ge5$ gives the corresponding stronger row. Otherwise **edge** forces at least three four-run extras with $\ell=2$. If $E_4=8$, **border** now forces $E_3\ge3$. If $E_4\ge9$, the additional $1/x$ pays for $3/x^2$ instead.

### Proof of the exact regions

For $x\le\tau$ the monotonicity argument above applies. For $x>\tau$ the goal in scaled units is $\min(x,Q')$. This is an upper bound by $P,Q$. It suffices to compare the remaining eight expressions with that minimum.

If $x\le z^2$ then $z\ge\sqrt{x}>2$. Both $4+z$ and $4+(4+z)/x$ dominate $Q'$. Also

$$z+5/x\ge\sqrt{x}+5/x\ge(3/2)\sqrt[3]{10}>3.2>3+3/x^2.$$

The middle inequality follows by minimizing at $x=10^{2/3}$. This gives $1+z+10/x\ge Q'$, and $2+z+8/x$ is larger. The term $2+(9+z^4)/x$ exceeds $x$. The next two expressions involving $z^3$ or $z^5$ are at least $4+7/x\ge Q'$ using $z^2\ge x$. The last row also dominates $Q'$.

For either $z\ge3,\ x\le2z^2$ or $z\ge6,\ x\le3z^2$, the four expressions linear in $z$ dominate $Q'$ by $z\ge3$. We have $z^4/x\ge9/2$, so $2+(9+z^4)/x>Q'$. Set $y=z^2/x$. The last three rows dominate $Q'$ since $zy\ge1$, $y+zy^2\ge1$ and $3y\ge1$. Indeed use $y\ge1/2$ in the first region and $y\ge1/3$ in the second. This proves the theorem.

## A uniform estimate for large change weights

Let $t=x^{1/4}\ge5$, $y=z^2/x$, $r=z^4/x$, and define $F=\min\{4,3+3y,2+r\}$. Then for **all** $z\ge1$,

$$F-\frac1t\ \le\ \frac{D(x,z)}{x^5}\ \le\ F+\frac4t.$$

Taking the least expensive of $Q,M,U$ has cost at most $5/t$ above the optimum in these scaled units. The two transitions are visible by fixing a positive constant $c$ and letting $z$ grow.

* At $x=cz^2$, the scaled optimum tends to $\min(4,3+3/c)$.
* At $x=cz^4$, the scaled optimum tends to $\min(3,2+1/c)$.

These are limits. A [later supplement](../high-change-16/) gives the exact second switch at $x=z^4+z^3$ for $z\ge6$ and the optimal tables on both sides for $x\ge z^4+4$. The exact minimum for some other finite inputs remains open.

### Proof of the estimate

For the lower bound use the ten expressions above. If $1\le z\le t$, then $r\le1$ and $F=2+r\le3$. The only term requiring an extra comparison is $1+z+10/x$. Subtracting $F$ gives $z-1+(10-z^4)/x$. On $[1,2]$ it is concave and positive at both endpoints. For $2\le z\le t$ use $r\le1$. If $z\ge t$, each expression is at least $F$ directly except possibly the penultimate one. For that term,

$$3+7/x+y+zy^2\ge3+3y-1/z\ge F-1/t,$$

because $zy^2-2y+1/z$ is a square.

For the upper bound one of three tables suffices.

* If $F=4$, the remainder for $Q$ is $5/x+3/x^2\le6/x\le4/t$.
* If $F=3+3y$, then $y\le1/3$ and $r\ge1$, so $z\ge t$. The scaled remainder for $M$ is
  $$\frac{(3+4/z)y+(2+1/z+2/z^2+3/z^3)y^2}{z}\le\frac2z.$$
* If $F=2+r$, then $r\le1+3y$. For $z\ge t$ we have $r\le25/22$ by $y=r/z^2$ and $z\ge5$. The scaled remainder for $U$ is
  $$\frac{r(1+1/z+1/z^2+6/z^3)+r^2(1+1/z+4/z^7)}{z}\le\frac4z.$$
  Both numerical inequalities follow by substituting the displayed upper bounds for $y$ or $r$ and $1/z\le1/5$. For $z\le t$ the same remainder for $U$ is $(6+z+z^2+z^3)/x+(4+z^6+z^7)/x^2$. It increases with $z$ at fixed $x$. At $z=t$ we have $r=1$, so the bound $4/t$ follows there as well.

## Reproduction

Use the research archive or a checkout of the research branch so the four earlier tables are available in neighboring directories. Run from this directory with Python 3.10 or newer, assertions enabled, and Node.js.

    python -I -B scores.py
    node direct.mjs
    node four.mjs
    python -I -B test.py

[Python](scores.py) computes every table's histogram by rotation class. [JavaScript](direct.mjs) scores all 131,072 oriented words directly for fourteen sets of weights. The [four-letter check](four.mjs) independently sums fillings for the priority construction. The [rational tests](test.py) examine the bound comparisons, switching regions and the joins between priority layers. See the [recorded results](checks.txt).

For example, use integers or exact fractions as arguments in Python.

    from scores import bounds, selector
    result = bounds(1, 6, 18, 6)
    assert result.lower == result.upper
    result = bounds(1, 8, 16, 4)
    print(result.lower, result.upper, result.table)
    choose = selector(1, 8, 16, 4)
    print(choose(12345))

The selector attains the upper probability even when the bounds differ. It accounts for any exchange of letter names automatically.

Run each certificate through the [JavaScript reader](replay.mjs).

    node replay.mjs two
    node replay.mjs three
    node replay.mjs edge
    node replay.mjs four
    node replay.mjs five
    node replay.mjs border

The [Python reader](verify.py) is an alternative. For example, run `python -I -B verify.py edge`. The optional `--native` flag uses MiniSat propagation with `python-sat==1.9.dev27`. The recorded checks use both readers. Each generates clauses separately, one using strings and one using integers. See the [earlier replay instructions](../alternation-16/#reproduction) for the exclusions inherited from the equal-repeat problem.

This supplement is separate from draft 5.2. The certificates were found with Glucose. OpenAI Codex assisted extensively with research, proofs, computation, tests and writing. The checks are local. Independent review is pending.

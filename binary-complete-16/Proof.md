# Proof of the complete binary formula

We use the [model, rule names and notation](README.md) of the statement. The three parts are a lower bound for the missing rectangle, a description of the switches, and a proof of the minimum number of fixed tables.

## Reduction

The trace $Z$ sums weights of closed walks of length 17 with a distinguished starting point. Both constant words move at every shift. Each nonconstant circle has 17 distinct rotations since 17 is prime. On one turn the advances $1+T[v]-T[u]$ are nonnegative, sum to 17 and are at most 16. Thus at least two are positive. This gives the baseline $K+2(Z-K)/17$.

Call each positive advance beyond the two required on a nonconstant circle an **extra**. On a circle with $j$ runs of ones and $\ell$ edges 11, there are $j$ edges each of types 01 and 10. The price of one extra is

$$a^{17-2j-\ell}(bc)^j d^\ell=a^{17}x^j z^\ell.$$

For positive weights divide all excesses by $a^{17}x^4$ from now on. The unit price is $x^{j-4}z^\ell$. The [rotation census](optimum.py) checks every shift of the six named tables and counts all their extras, verifying the six polynomials. Their minimum is an upper bound.

Three previous results leave only the closed rectangle

$$9/2\le x\le114,\qquad 1\le z\le3.$$

* For $z\ge3$ use the [two switch orders](../phase-16/Proof.md).
* For $x\le9/2$ use the [unequal-weight theorem](../unequal-16/#exact-regions).
* For $1\le z\le3$ and $x\ge114$ use the [large-change theorem](../high-change-16/#what-is-being-minimized). Its two thresholds $4+4z+2z^2+z^3$ and $m+2z$ are increasing and at most 114 here.

On the rectangle we will prove the lower bound

$$L=\min(P,Q,V,G).$$

In particular this will show that neither $A$ nor $N$ beats $L$ there. All polynomial comparisons referred to by a code name below are proved on **the entire rectangle** in the [arithmetic step](#arithmetic-step).

## Finite exclusions

Let $E_j$ count all extras at $j$ runs. A restriction on $\ell$ at a run count refers only to extras at that count. For example, saying that at most two extras have $\ell\ge2$ leaves all the smaller values unrestricted.

Throughout this section assume **no extras at six or more runs**. Each row below gives an impossible set of simultaneous conditions. Unmentioned counts are free.

### Six rows allowing any repeat counts at five runs

| Row | Conditions | Certificate |
|---|---|---|
| first | $E_5\le2$. At four runs $\ell\le3$. | [Mask](first-used.gz) · [Proof](first-proof.gz) |
| second | $E_5\le2$. At four runs at most one extra has $\ell\ge3$. | [Mask](second-used.gz) · [Proof](second-proof.gz) |
| third | $E_5\le2$. At four runs at most two extras have $\ell\ge2$. | [Mask](third-used.gz) · [Proof](third-proof.gz) |
| rise | $E_5\le3$. At four runs $\ell\le1$. | [Mask](rise-used.gz) · [Proof](rise-proof.gz) |
| four | $E_5\le4$, $E_4\le5$, $E_3\le2$. | [Mask](four-used.gz) · [Proof](four-proof.gz) |
| six | $E_5\le3$, $E_4\le8$, $E_3\le5$. | [Mask](six-used.gz) · [Proof](six-proof.gz) |

### Eight rows with isolated five-run extras

For these rows every five-run extra must have $\ell=0$. We call this isolated. At four runs the four numbers in the first table are caps on counts at $\ell=2,3,4,5$ in that order. The entries at 0 and 1 are unrestricted. In each of these four rows take $E_5\le2$, forbid four-run extras above 5, and require $\ell\le4$ at three runs.

| Row | Four-run caps at 2, 3, 4, 5 | Certificate |
|---|---|---|
| raise2 | 2, 1, 1, 0 | [Mask](raise2-used.gz) · [Proof](raise2-proof.gz) |
| raise3 | 0, 2, 1, 0 | [Mask](raise3-used.gz) · [Proof](raise3-proof.gz) |
| raise4 | 1, 0, 2, 0 | [Mask](raise4-used.gz) · [Proof](raise4-proof.gz) |
| raise5 | 1, 1, 0, 1 | [Mask](raise5-used.gz) · [Proof](raise5-proof.gz) |

The last four rows each have their own conditions in addition to isolation and the absence of extras at six or more runs.

| Row | Conditions | Certificate |
|---|---|---|
| eleven | $E_5\le2$. At four runs $\ell\le4$ with caps 7, 1, 1, 1, 1 at 0 through 4. $E_3\le2$. | [Mask](eleven-used.gz) · [Proof](eleven-proof.gz) |
| ridge | $E_5\le3$. At four runs $\ell\le3$ with at most one extra at 2 or 3 combined. At three runs $\ell\le4$. | [Mask](ridge-used.gz) · [Proof](ridge-proof.gz) |
| alone | $E_5\le3$. At four runs only 0, 2, 3 are allowed, with at most one at 2 or 3 combined. At three runs $\ell\le7$ with at most two extras in 5 through 7 combined. | [Mask](alone-used.gz) · [Proof](alone-proof.gz) |
| short | $E_5\le3$. At four runs $\ell\le2$ with at most one each at 1 and 2. At three runs $\ell\le6$ with at most one in 4 through 6 combined. At two runs $\ell\le8$. At one run $\ell\le14$. | [Mask](short-used.gz) · [Proof](short-proof.gz) |

### Why the certificates imply the exclusions

The [Python](verify.py) and [JavaScript](replay.mjs) readers independently rebuild the clauses. The former groups circles by integer rotation, population count and listed ranges. The latter uses bit strings, cyclic pairs and explicit case conditions.

The reduction follows the [ordinary counting construction](../unequal-16/#why-the-certificates-imply-these-exclusions). Nested flags specify whether a window's offset reaches each threshold from 1 through 15. Reaching $i\ge2$ forces the next window to reach $i-1$, encoding forwardness. On each restricted circle the chosen offset forces a flag for the visited position. The number of distinct visited positions equals the number of positive advances, because the positive advances partition exactly one turn. If just two positions are visited, hiding one forces the window to choose the other.

For a positive group cap $c$, count visits on each circle by prefix thresholds up to $c+2$. Forbid any further visit. The final thresholds from 3 through $c+2$ give one flag per extra, and the first of these disables the two-position implications. Count these flags with another prefix counter to enforce the total across the group. With cap zero apply the two-position implications unconditionally. Unrestricted circles need only forwardness.

A table meeting a row would give a satisfying assignment by using its actual offsets, visits and prefix counts. A mask selects a subset of the clauses. The certificate refutes this subset by reverse unit propagation. To justify each new necessary clause, assume its negation and derive a conflict by propagating forced literals. A conflict without assumptions ends the proof. Glucose was used to find certificates. Rechecking them does not require that solver.

## Organizing the lower bounds

If there is an extra at six or more runs, we have at least $x^2=P$. Otherwise the [earlier run-count exclusions](../alternation-16/#proof-by-run-counts) give $E_5\ge2$. For $E_5=2,3,4$ they imply respectively $E_4\ge10,8,5$.

Six or more five-run extras cost at least $6x>Q$. With exactly five, a nonisolated one gives at least $(4+z)x$ (**five** in the arithmetic step). With all five isolated, the earlier [five exclusion](../unequal-16/#six-finite-exclusions) gives $E_4\ge2$ and $5x+2>Q$. With exactly four, six or more four-run extras suffice since $4x+6\ge Q$. At $E_4=5$ the new **four** exclusion forces $E_3\ge3$, giving $Q$.

### Two five-run extras

Start with the unweighted lower bound $10+6/x$ on the terms at four and three runs. Indeed the earlier [run counts](../alternation-16/#proof-by-run-counts) imply $E_3\ge6$ if $E_4=10$ and $E_3\ge2$ if $E_4=11$. Since $x\ge9/2$, an eleventh four-run extra pays for $4/x$, and two additional four-run extras pay for $6/x$.

The three largest four-run repeat counts are at least 4, 3 and 2 in descending order by **first**, **second**, **third**. If a five-run extra is nonisolated we obtain at least

$$(1+z)x+7+z^2+z^3+z^4+6/x\qquad\text{(two-shift)}.$$

Take both five-run extras isolated. The earlier [tail1 exclusion](../high-change-16/#eight-new-exclusions) forces the fourth largest four-run repeat count to be at least 1. Thus a lower bound is $D+6/x$ where $D=2x+6+z+z^2+z^3+z^4$.

Compare the four largest repeat counts coordinate by coordinate with $(4,3,2,1)$.

* If the total increase is at least two, the surcharge is at least $(z^2+z)(z-1)=z^3-z$ (**two-rise**). The two smallest possible successive unit increases cost $z(z-1)$ and $z^2(z-1)$, whether applied to one entry or two.
* If the increase is one and a fifth count is at least 2, the four largest must be $(4,3,2,2)$. We get at least $D+6/x+2z^2-z-1$ (**spare**).
* In the remaining cases the four counts equal the original tuple or a tuple with one entry increased by one, and all other counts are at most 1. In the unchanged case use the earlier [peak exclusion](../high-change-16/#eight-new-exclusions). In the four changed cases use **raise2**, **raise3**, **raise4** or **raise5** according to the new value of that entry. We conclude that a three-run extra has $\ell\ge5$.

It remains to analyze this last situation.

| Situation | Lower bound | Justification |
|---|---|---|
| $E_4=10$ and unchanged top four | $G$ | The earlier [pair exclusion](../high-change-16/#eight-new-exclusions) requires a second three-run extra at $\ell\ge4$. There are at least six at three runs. |
| $E_4=10$ and a rise | $D+z^2-z+(z^5+5)/x$ | The smallest rise is from 1 to 2. Use **ten**. |
| $E_4=11$ and a rise or any further positive repeat count at four runs | $D+z+(z^5+1)/x$ | The eleventh term and surcharge pay at least $z$. Use **eleven-plus**. |
| $E_4=11$ with no such surcharge | $D+1+(z^5+2)/x$ | The new **eleven** exclusion forces $E_3\ge3$. Use **eleven-flat**. |
| $E_4\ge12$ | $D+2+z^5/x$ | Use **twelve**. |

### Three five-run extras

We have at least eight four-run extras. The new **six** exclusion gives at least six three-run extras if $E_4=8$. This fact lets us keep the cost accounting uniform.

The table below specifies lower bounds by lists of repeat counts. Each listed number requires a distinct extra at that run count with at least that many 11 edges. A dash means no extra requirement.

1. Charge $3x$ at five runs, with the indicated surcharge in the first row only.
2. At four runs pad the list with zeros to length eight. At three runs use the listed terms. At one or two runs use any listed term.
3. If $E_4=8$, pad the three-run list to length six (suffix **-8**). If $E_4\ge9$, add one more four-run extra at zero instead (suffix **-9**).

For example, **nine-8** is $3x+6+S+(z^5+5)/x+z^9/x^2$, while **nine-9** is $3x+7+S+z^5/x+z^9/x^2$.

| Name | Four runs | Three runs | Further term |
|---|---|---|---|
| three-shift | 2 | – | $(z-1)x$ surcharge |
| high | 4 | – | – |
| mixed | 3, 2 | – | – |
| triple | 2, 2, 2 | – | – |
| double | 2, 2 | 5 | – |
| alone-eight | 2 | 8 | – |
| alone-three | 2 | 5, 5, 5 | – |
| high-one | 3, 1 | 5 | – |
| seven | 2, 1 | 7 | – |
| paired | 2, 1 | 5, 4 | – |
| nine | 2, 1 | 5 | $z^9/x^2$ |
| fifteen | 2, 1 | 5 | $z^{15}/x^3$ |
| four-ones | 2, 1, 1, 1, 1 | 5 | – |
| six | 2, 1, 1 | 6 | – |
| thirteen | 2, 1, 1 | 5 | $z^{13}/x^3$ |
| low-seven | 2, 1, 1, 1 | 5 | $z^7/x^2$ |
| low-ten | 2, 1, 1, 1 | 5 | $z^{10}/x^3$ |

We justify that these rows, together with one last bound below, cover every possibility.

By **rise** there is a four-run extra at $\ell\ge2$. If any five-run extra is nonisolated, use **three-shift**. Hence take all five-run extras isolated.

* If a four-run count is at least 4, use **high**. If one is 3 and another is at least 2, use **mixed**. If at least three are 2, use **triple**.
* With exactly two at 2 and all other counts below 2, the earlier [edge exclusion](../unequal-16/#six-finite-exclusions) gives a three-run extra at $\ell\ge5$. Use **double**.
* We are left with exactly one four-run count at 2 or 3 and all others at 0 or 1. The **ridge** exclusion gives a three-run extra at $\ell\ge5$. If no four-run count equals 1, then **alone** forces a three-run count at least 8 or three counts at least 5. Use **alone-eight** or **alone-three**. If a four-run count is 1 and the largest is 3, use **high-one**.

It remains to treat one four-run count at 2 and a positive number $h$ at 1. If a three-run count reaches 7, use **seven**. If two reach 4, one of them reaches 5, so use **paired**. If a two-run count reaches 9, use **nine**. If a one-run count reaches 15, use **fifteen**. With all these possibilities excluded, **short** rules out $h=1$.

For $h\ge4$ use **four-ones**. For $h=2,3$ use **six** if a three-run count reaches 6 and **thirteen** if a one-run count reaches 13. Thus the only remaining three-run count at or above 4 equals 5. At two runs the maximum allowed is 8 and at one run it is 12.

The earlier [fourth exclusion](../six-rules-16/Proof.md#five-ordinary-counts) now rules out $h=2$. At $h=3$ the [threeones exclusion](../six-rules-16/Proof.md#five-ordinary-counts) requires one of the following.

* A two-run count reaches 7 or a one-run count reaches 10. Use **low-seven** or **low-ten**.
* At least six four-run counts are zero. We therefore have at least $3x+6+3z+z^2+z^5/x$ (**three-ones**, without padding).

This exhausts the three-extra case.

## Arithmetic step

There are 43 lower bounds to check. They consist of **five**, seven bounds for the two-extra case, two versions of each of the 17 rows in the three-extra table and **three-ones**. Two programs check the comparisons with $L$ by integer arithmetic. Here is why their finite output proves inequalities on a continuum.

For a proposed lower bound $R$ and one of $T=P,Q,V,G$, form $f=x^3(R-T)$. This is a polynomial with integer coefficients. To prove $R\ge L$ on a closed rectangle, it suffices to prove $f\ge0$ there for any one choice of $T$. The choice may vary across subrectangles.

The [Python program](rectangles.py) maps each coordinate interval $[a/d,b/d]$ to the variable $(a+bu)/(d+du)$ for $u\ge0$, including the far endpoint by continuity. For degree $m$ in that variable, clear the denominator by $(d+du)^m$. A power $i$ contributes

$$(a+bu)^i(d+du)^{m-i}.$$

Use independent variables for the two coordinates. If every resulting coefficient is nonnegative, so is the difference. If no comparison succeeds yet, bisect one coordinate into two closed intervals and require **both** children to pass. The first split is in $x$ and the coordinates then alternate. The [recorded check](checks.txt) covers the 43 bounds in a total of 1,935 terminal rectangles with maximum depth 27.

The [JavaScript program](rectangles.mjs) separately constructs the prices by adding surcharges to a baseline. It expands in the basis $(1-t)^{m-i}t^i$ on the unit interval, separately in each coordinate. The basis functions are nonnegative. To split a coefficient vector, substitute $t/2$ for the left half and multiply by $2^m$. Its term at $i$ becomes $t^i(2(1-t)+t)^{m-i}$. Reversal gives the right half. This checker splits $z$ first, then alternates. It covers all 43 bounds in 3,183 terminal rectangles. Both programs fail if a box cannot be certified within the depth limit. They never accept a box by sampling.

This proves $L$ as a lower bound. Combined with the tables and the earlier regions this proves the formula on the full positive domain.

## Switches and triple ties

For $z\ge3$ the [previous comparison](../phase-16/Proof.md#where-n-can-win) already proves the stated switches, including the unique crossing at $z_3$. We give the rest of the comparison for $1\le z\le3$.

The inequalities for $N$ against $Q,V$ require $\beta\le x\le\gamma$. This is impossible here by the same previous comparison. For $x\le1$ rule $A$ wins, and above 1 rule $P$ beats $A$. The ratios $Q/P$ and $G/P$ decrease strictly through 1 at $\alpha$ and $\psi$ respectively. The remaining comparisons follow from

$$x(Q-G)=2x^2-(1+S+m)x-(B-3),$$
$$x(Q-V)=x^2-(S+1)x-(B-3),\qquad V-G=x-m.$$

Each quadratic has one positive root, $\eta$ or $\rho$ respectively. The sign changes from negative to positive. The first root $\eta$ increases strictly with $z$ because both subtracted coefficients do. It crosses the constant $\alpha$ exactly once, at $z_1$.

At $x=m$ we have $Q-V=m-S-1-z-1/m$ since $Sz^3/m=z$. This expression is negative at 1 and increases strictly to infinity, as $4z^3+3z^2>2z+2$ on $z\ge1$. It vanishes at $z_2$, where $\rho=m=\eta$.

The [rational check](test.py) brackets these two ratios as

$$1.28452553539<z_1<1.28452553540,\qquad
1.34211659542<z_2<1.34211659543.$$

For the first bracket, bisect the cubic for $\alpha$ on $[5,6]$. Substituting the lower enclosure of $\alpha$ at the lower endpoint into $x(Q-G)$ gives a positive result. The upper enclosure at the upper endpoint gives a negative result. The unique positive root property gives the desired signs for $\alpha-\eta$. For the second bracket evaluate $m(Q-V)$ at the two endpoints with $x=m$. We also have $m(z_1)<\alpha<m(z_2)$.

For $z<z_2$ we have $m<\rho$ and $m<\eta$. Thus $Q$ beats $V$ up to $m$ and $G$ beats $V$ above $m$. Only $P,Q,G$ need consideration for $x>1$.

* For $z<z_1$, $\eta<\alpha$. Rule $P$ beats $Q$ through $\eta$, after which $G$ beats $Q$. This leaves the switch from $P$ to $G$ at $\psi$.
* For $z_1<z<z_2$, $\alpha<\eta$. Thus $P$ wins through $\alpha$, $Q$ wins until $\eta$, and $G$ wins thereafter.

For $z>z_2$ we have $\rho<m$ and $\rho>\alpha$, since $\rho$ increases strictly with $z$ and $\rho(z_2)=m(z_2)>\alpha$. Up to $m$ we have $V\le G$ and the order is $P,Q,V$ above $x=1$. Beyond $m$, $G$ wins. At equality in either of the two critical comparisons the middle interval collapses to a point. This proves the first two triple ties and all the stated orders.

## Why six tables are necessary

Consider a finite collection of fixed tables. One table must be chosen to serve **all** windows at a given set of weights. Start with fixed bit names, setting $(a,b,c,d)=(1,x,1,z)$ for $x,z>0$, now allowing $z<1$. Each table has one excess polynomial $\sum e_{j,\ell} x^j z^\ell$.

All six displayed costs, after multiplication by $x^4$, are distinct polynomials. Each alone is strictly cheapest among the six on some open set. For instance take $z=7$ and $x=1/2,2,10,168,200,3000$ in order and use continuity. Complementing the bits replaces $\ell$ by $17-2j-\ell$. This gives six more polynomials, optimal on open sets with $z<1$. Indeed label exchange takes the parameters to $(x/z^2,1/z)$ with a common positive factor $z^{17}$ in excess. The [census](optimum.py) checks that all twelve polynomials are distinct.

To attain a polynomial $H$ everywhere on one of these open sets, the collection must contain a table with that very polynomial. Otherwise the product of all differences between table polynomials and $H$ would be a nonzero polynomial vanishing on an open set, which is impossible. So at least twelve fixed tables are necessary. The six and their complements suffice. If a global exchange of bit names is free, each table can give at most two polynomials, so the exact minimum becomes six.

## Zero edge weights

For nonnegative weights $Z>0$ exactly when at least one of $a,d$ is positive. If both vanish, an odd closed walk cannot use only changes. Otherwise a constant word has positive weight. When $bc=0$ only constants have positive weight. If the smaller repeat weight vanishes, after normalization each of the six profiles has $17-2j-\ell>0$ for every extra. In both cases all six have zero excess, so the baseline is attained. The calculator evaluates the unscaled monomials directly.

OpenAI Codex assisted extensively with the mathematics, computations, verification and writing. Independent review is pending.

# Proof of the two switch orders

We use the [model, costs and notation](README.md) of this note. Each rule name also denotes its cost in units of $a^{17}x^4$ above the common baseline. The six tables and their costs are verified by [rotation classes](../six-rules-16/six.py) and [direct enumeration](direct.mjs). Hence their minimum is an upper bound. We first determine the order of the six costs and then prove a matching lower bound for $z\ge3$.

## Where N can win

For every $z\ge1$ we have

$$x(N-Q)=(3S-1-x)x+S,\qquad x(N-V)=2(S-1)(x-\gamma),$$

$$x(V-Q)=(S+1-x)x+Sz^3+1,\qquad V-G=x-m.$$

Thus $N$ can be optimal only if $\beta\le x\le\gamma$. We next show that the interval opens exactly once as $z$ increases.

We have $\beta=3S-1+S/\beta$ and $2\gamma=z^3-1+z^3/(S-1)$. For $1\le z\le6$,

$$2\gamma\le6z^2-1+z<6S-2<2\beta.$$

For $z\ge6$, $\gamma-(3S-1)$ increases strictly. Indeed $z^3-6S$ has positive derivative there, and the derivative of $z^3/(S-1)$ is $z^2(z^2+2z-3)/(S-1)^2$. Also $S/\beta$ decreases. To see this, put $r=\beta/S>1$. It is the positive root of $r^2-3r+(r-1)/S=0$. Increasing $S$ makes the polynomial negative at the old root, so the root increases.

Consequently $\gamma-\beta$ increases strictly on $[6,\infty)$. It changes sign between 6 and 7. More precisely, evaluating $\gamma^2-(3S-1)\gamma-S$ by [rational arithmetic](test.py) gives opposite signs, negative then positive, at $675007943798/10^{11}$ and $675007943799/10^{11}$. This proves the asserted bounds and uniqueness for $z_*$.

For $z\ge3$ the minimum of $A,P,Q$ changes at $1,\alpha$ with $5<\alpha<6$. This follows by comparing $x^3,x^2$ and noting that $Q/P$ decreases through one. Both $\beta$ and $\rho$ exceed $2z^2$. For $\rho$, substitute $2z^2$ and use $2z^2(z^2-z-1)<Sz^3+1$. Also $\beta<3S<m$, $\gamma<z^3<m$ and $\rho<m$. For the last inequality, $V-Q$ at $m$ is $S+1-m+z+1/m<0$.

When $\gamma<\beta$, $N$ loses to $Q$ or $V$ everywhere. When $\beta<\gamma$, $N$ wins against both throughout the open interval between them. At equality all three costs agree at that one point. Below $m$, $V$ beats $G$. Above $m$, $G$ beats $V$ which already beats $Q,N$. These comparisons give exactly the orders in the [statement](README.md). Once we have proved the lower bound, they also prove the criterion for $N$ on **all** $z\ge1$ since $\beta>\gamma$ below 3.

## Reduction to a finite range

Assume $z\ge3$. The [unequal-weight theorem](../unequal-16/#exact-regions) gives the minimum of $A,P,Q$ for $x\le2z^2$. The [large-change theorem](../high-change-16/#what-is-being-minimized) gives $G$ for $x\ge m+2z$, since $m+2z\ge4+4z+2z^2+z^3$. It suffices to treat

$$2z^2\le x\le m+2z.$$

An extra is a move beyond the two required on a nonconstant circle. If the circle has $j$ runs of ones and $\ell$ edges of type 11, each extra costs $x^{j-4}z^\ell$. Let $E_j$ count extras at $j$ runs. Call an extra isolated when $\ell=0$.

We use the following finite exclusions, with their original names. All apply to deterministic forward tables with 16-bit windows.

* [Run counts](../alternation-16/#proof-by-run-counts). With no extras at six or more runs, $E_5\ge2$. For $E_5=2,3,4$ we have $E_4\ge10,8,5$, respectively. For $E_5=2$, values 10 and 11 of $E_4$ require at least 6 and 2 extras at three runs.
* [Unequal weights](../unequal-16/#six-finite-exclusions). Under the same assumption, when all five-run extras are isolated, we use **two**, **three**, **edge** and **four**.
* [Large changes](../high-change-16/#eight-new-exclusions). We use **tail3**, **tail2**, **tail1**, **peak**, **pair** and **split**.
* [Six rules](../six-rules-16/Proof.md#the-ten-finite-exclusions). We use the five weighted exclusions, together with **fourth**, **threeones**, **onetwo**, **zeros** and **bottom**.

Any extra at six or more runs gives at least $x^2>Q$. At least five at five runs give $5x>Q$. With four at five runs, $E_4\ge6$ gives $4x+6\ge Q$. At $E_4=5$, any positive $\ell$ at these two levels adds at least $z-1>3/x$ above $4x+5$. If all are isolated, **four** forces $E_3\ge3$, giving $Q$.

If $E_5=2$ or 3 and one of these extras has positive $\ell$, the lower bounds are $(1+z)x+10$ and $(2+z)x+8$, respectively. Both exceed $Q$. This leaves only two or three isolated five-run extras.

## Two isolated five-run extras

Write $C=6+S+m$ and $B=Sz^3+4$, so $G=2x+C+B/x$. The four largest four-run values of $\ell$, in descending order, are at least 4, 3, 2 and 1 by **two** and the three **tail** exclusions. Including the other six required four-run extras gives at least $C$.

If any of those four values exceeds its bound, the surcharge is at least $z(z-1)$. Otherwise **peak** forces a three-run extra with $\ell\ge5$.

* At $E_4=10$, **pair** forces a second three-run extra with $\ell\ge4$. We have $E_3\ge6$, so the three-run contribution is at least $B/x$.
* At $E_4=11$, we get one additional four-run extra and at least two three-run extras. This contributes at least $1+(z^5+1)/x$ above $C$. At $E_4\ge12$, $2+z^5/x$ is at least as much.

Thus beyond $2x+C$ the three possible lower bounds are $z(z-1)$, $B/x$ and $1+(z^5+1)/x$. Each suffices for $\min(V,G)$. For $x\ge m$, use $z(z-1)\ge z+4/m=B/m$ and $m\ge z^4+3$. For $2z^2\le x\le m$ we compare with $V$. The first and third bounds require respectively

$$x(m-x+z(z-1))\ge B,\qquad x(m-x+1)\ge z^4+3.$$

Both left sides are concave in $x$. We just checked the endpoint $m$. At $2z^2$, use $m-2z^2\ge z^4$ and $2z^6\ge B$. This completes the case.

## Three isolated five-run extras

Subtract $3x$ throughout this case. Put

$$t=z^3/x,\quad p=tz=z^4/x,\quad u=4/x,\quad \delta=2-t,$$

$$q=Q-3x=x+5+3/x,\quad n=N-3x=3S+4+(S+3)/x,\quad v=V-3x=(1+t)S+6+u.$$

We have $p\ge1/(1+1/z+2/z^3)\ge27/38>7/10$, $u\le2/9$ and $(S+3)/x<1$. It suffices to reach $\min(q,n,v)$.

A useful comparison for $3\le z\le4$ is

$$3z^2+5\ge\min(q,v).$$

Indeed, for $x\le3z^2-1/6$ use $3/x\le1/6$. Above that cutoff it suffices that

$$(3z^2-1/6)(2z^2-z-1)\ge Sz^3+4.$$

Divide by $z^4$. The left side is the product of $3-1/(6z^2)$ and $2-1/z-1/z^2$. The difference between this product and the right side is positive on $[3,4]$. To see this, replace just the first factor by $3-1/54$. The resulting lower bound $(3-1/54)(2-1/z-1/z^2)-z-1-4/z^4$ is concave and positive at both endpoints.

A four-run extra at $\ell\ge3$ gives at least $z^3+7$ including the other seven required extras. For $3\le z\le4$ this reaches $3z^2+5$. For $z\ge4$ it exceeds $n$. Hence take all four-run extras at $\ell=0,1,2$ and write $a_i$ for their counts. We have $a_2\ge1$ by **three**. For $a_2=1,2$, **edge** forces a three-run extra at $\ell\ge5$.

### The range $t\ge2$

Here $z\ge4$ since $x\ge2z^2$. Use the [weighted counts](../six-rules-16/Proof.md#five-weighted-counts) $W_b$ for extras with $j\le4$, degree $b=3j+\ell$ and multiplicity $2^{4-j}$. The actual price of each extra is $z^{b-12}t^{4-j}$. Degree at least 15 gives $z^3$ or more. A four-run extra at this degree was already treated. At lower run counts add the eight required four-run extras to exceed $n$ even at $z=4$.

With no such degree, **edge** and $a_2\ge1$ imply $W_{14}\ge3$. If $W_{14}\ge4$, the price is at least $8+4(z^2-1)=4z^2+4>n$. Here the initial eight units count the required four-run extras. Subtracting one per unit of multiplicity avoids double counting. At $W_{14}=3$, **linear** forces $W_{13}\ge3$. If $W_{13}\ge4$ the same argument gives

$$8+3(z^2-1)+4(z-1)=3z^2+4z+1>n.$$

At equality in the two counts, **constant** forces $W_{12}\ge4$. A higher value gives $3S+5>n$. At equality again, **minusone**, **minustwo** and **minusthree** force successively $W_{11}\ge2$, then $W_{10}\ge2$ if the preceding count is two, then $W_9\ge6$ if both preceding counts are two.

All counts below degree 12 are even, and their prices per unit of multiplicity are at least $(t/2)z^{b-12}$. A surplus of two at degree 11 or 10 pays the full remaining requirement at lower degrees, using $2z^2\ge2z+6$ and $2z\ge6$. Thus the price is at least

$$3S+4+\frac t2\left(\frac2z+\frac2{z^2}+\frac6{z^3}\right)=n.$$

### The range $t\le2$

For $a_2=2$, **edge** yields at least $2z^2+6+zp$. This exceeds $v$ since $z^2-z\ge z^2/2+u\ge p+u$ using $x\ge2z^2$. At $a_2\ge4$ the bound $4z^2+4$ suffices by the comparison for $z\le4$ and by comparison with $n$ for $z\ge4$. It remains to treat $a_2=1,3$.

### One four-run extra at 2

The four-run contribution is at least $z^2+7$. We already have one three-run extra with $\ell\ge5$.

If there is one at $\ell\ge6$, the price beyond $z^2+7$ is at least $z^2p$. If there is a two-run extra at $\ell\ge10$ or a one-run extra at $\ell\ge14$, the corresponding bound is $zp+z^2p^2$ or $zp+z^2p^3$, counting the forced three-run extra as well. If none of these occurs and $a_1=0$, **split** gives at least three three-run extras at 5, hence a bound of $3zp$.

Each of the four bounds reaches $v-z^2-7=(z+1)p+z-1+u$. For the first and last use $p\ge7/10$, $u\le2/9$ and respectively

$$(z^2-z-1)7/10\ge z-1+2/9,\qquad (2z-1)7/10\ge z-1+2/9.$$

For the other two use $z^2p^k-p\ge z^2(7/10)^3-7/10\ge z-1+2/9$ for $k=2,3$. Both functions of $p$ increase on the required range, and the last inequality holds at $z=3$ with increasing margin thereafter.

We may now take $a_1\ge1$. We have at least $S+6+zp$, leaving $p+u$ to reach $v$. A second three-run extra at 5, a two-run extra at $\ell\ge9$ or a one-run extra at $\ell\ge13$ contributes at least $z\min(p,p^2,p^3)>p+u$, since $u/p=4/z^4$ and $z(7/10)^2>1+4/z^4$. Hence assume exactly one at $(3,5)$ and $\ell\le8,12$ at two and one run respectively.

**If a three-run extra occurs at 4**, it pays $p$. We need only $u=4/x$. A ninth four-run extra, a second four-run extra at 1 or a second three-run extra at 4 suffices. So does a two-run extra at $\ell\ge7$ or a one-run extra at $\ell\ge11$, since $z^3p$ and $z^3p^2$ exceed 4. Otherwise the new **residue** exclusion below forces at least four three-run extras with $0\le\ell\le3$, paying $u$.

**If none occurs at 4**, the exclusion **fourth** forces $a_1\ge3$. At $a_1\ge4$ the additional $3(z-1)$ covers $p+u$. Indeed $p\le z^2/2$ for $3\le z\le4$, where $3(z-1)-z^2/2\ge1$ by concavity. For $z\ge4$ use $p\le2z$.

At $a_1=3$ the lower bound is $(1+t)z^2+3z+4$. This reaches $v$ if $\delta z\ge2+u$. Otherwise $t>2-(2+2/9)/z>1$. By **threeones**, there must be at least six four-run extras at 0, a two-run extra at $\ell\ge7$ or a one-run extra at $\ell\ge10$. Each raises the bound by at least two since the latter prices are at least $zt^2$ or $zt^3$. The new bound reaches $v$ when $\delta z\ge u$. Otherwise $\delta z^2<uz\le2/z$ and the new bound exceeds $n$ by $2-\delta z^2-(S+3)/x>0$.

### Three four-run extras at 2

We have at least $3z^2+5$. This suffices for $3\le z\le4$ by the earlier comparison with $\min(q,v)$. Hence let $z\ge4$. Unless the bound already reaches $v$ we have

$$\delta z^2<(1+t)z+1+u,\qquad \delta z<3,\qquad t>2-3/z\ge5/4.$$

The middle inequality follows by adding $\delta z$ to both sides of the first, since $1+u<3$. An extra of degree at least 14 at three or fewer runs costs at least $tz^2>3z$. That suffices for $n$. Otherwise $W_{14}=3$ and **linear** forces $W_{13}\ge3$.

If $W_{13}\ge4$, the increase over $3z^2+5$ is at least one of

$$4(z-1),\quad 2(z-1)+tz,\quad 2tz,\quad t^2z.$$

Indeed a four-run extra at 1 adds at least $z-1$, a three-run extra at 4 adds $tz$ with multiplicity two, and one at two or fewer runs adds at least $t^2z$. The first bound reaches $n$ since $4(z-1)\ge3z$. For the middle two compare to $v$. After subtraction of $(1+t)z$ and addition of $\delta z^2$ we have at least $z-2$ and $z$, respectively. For the last use

$$\delta z+t^2-1-t=1+(2-t)(z-t-1)\ge1.$$

Thus each of the last three increases covers $(1+t)z+1+u-\delta z^2$, as needed.

At $W_{13}=3$, the multiplicities leave two possibilities.

* If $a_1=1$, there is exactly one three-run extra at 4. At least four four-run extras occur at 0. By **onetwo** we need a fifth, a two-run extra at $\ell\ge6$ or a one-run extra at $\ell\ge9$. Each pays at least one. We have $3z^2+(1+t)z+5$, sufficient for $v$ if $\delta z^2\ge1+u$. Otherwise
  $$\delta z+(S+3)/x<(1+8/z^3)/z+2(S+3)/z^3\le1,$$
  where the last expression decreases from one at $z=4$. This proves the bound $n$.
* If $a_1=3$, no other degree-13 extras occur. By **zeros** there are at least four four-run extras at 0, giving at least $3S+4$. Unless this already reaches $v$, we have $\delta S<2+u$ and so $t>7/4$. A further degree-12 extra pays at least one, enough for $n$. Otherwise $W_{12}=4$.

In the last case **minusone** forces $W_{11}\ge2$. If it is larger, the price is at least $\min(2t,t^2,t^3)/z\ge(S+3)/x$, using $1+1/z+3/z^2\le7/4$. At equality there is exactly one three-run extra at 2, paying $z^2/x$. Then **minustwo** forces $W_{10}\ge2$. A larger count pays at least $\min(2t,t^2,t^3)/z^2\ge(z+3)/x$ since $1+3/z\le7/4$. At equality one three-run extra at 1 pays $z/x$. Finally **bottom** forces at least three three-run extras at 0, paying the remaining $3/x$.

This completes the lower bound in all cases.

## The new residue exclusion

The following simultaneous restrictions are impossible. The counts are ordinary counts of extras. All omitted entries are unrestricted.

| Runs | Restrictions on extras |
|---|---|
| 6 through 8 | None allowed |
| 5 | At most three, all at $\ell=0$ |
| 4 | At most 6, 1, 1 at $\ell=0,1,2$ respectively, none higher |
| 3 | At most three in total at $\ell=0,1,2,3$, at most one each at 4 and 5, none higher |
| 2 | $\ell\le6$ |
| 1 | $\ell\le10$ |

[Clause mask](residue-used.gz) · [Contradiction](residue-proof.gz) · [Python reader](verify.py) · [JavaScript reader](replay.mjs)

We give the justification for the [counting reduction](../unequal-16/#why-the-certificates-imply-these-exclusions). Each window has nested flags for offset thresholds 1 through 15. A forward shift takes a true threshold $i\ge2$ to a true threshold $i-1$. On a restricted circle the chosen offset forces a flag for the visited position. The number of distinct positions visited equals the number of positive advances, since the latter partition a full turn. If there are only two visits, hiding one of those positions forces the choice of the other.

For each positive cap $c$, prefix counts of visits on each circle run to $c+2$ and forbid any further visit. Thresholds 3 through $c+2$ at the end give one flag per extra. The first disables the two-position implications. A second prefix counter caps the total across the group. For groups where extras are forbidden the two-position implications apply directly. Any forward table meeting the restrictions gives a satisfying assignment by using the true offsets, positions and counts. The constant circles need no restrictions.

The search used Glucose. Each proof reader reconstructs all 8,857,959 clauses, selects 204,199 by the mask and checks the contradiction by reverse unit propagation. Each necessary deduction must follow by a conflict when its negation is assumed. There are 5,758 lines including the empty clause. The Python reader obtains a conflict at step 5,757. See the [recorded checks](checks.txt) and [commands](README.md#reproduction).

OpenAI Codex assisted extensively with the mathematics, computations, tests and writing. Independent review is pending.

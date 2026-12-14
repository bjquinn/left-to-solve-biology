# Proof of the six-rule theorem

Use the [model and notation of the theorem](README.md). In this proof each letter $A,P,Q,N,V,G$ denotes the **scaled** excess of the named table. All costs omit the baseline and are divided by $a^{17}x^4$. We assume $z\ge12$.

An extra is a positive advance beyond the two required on a nonconstant circle. Write $j$ for the number of runs of ones and $\ell$ for the number of 11 edges. With $j$ edges of each of types 01 and 10, one extra costs $x^{j-4}z^\ell$. Write $E_j$ for the total number of extras at $j$ runs. On the new table there are three extras at $(5,0)$, four at $(4,0)$, three each at $(4,1)$ and $(4,2)$, three at $(3,0)$ and one each at $(3,1)$ and $(3,2)$. This gives $N$ by direct enumeration. The other five tables have already been checked and are included in the [new census](six.py).

## What remains to prove

The [unequal-weight theorem](../unequal-16/#exact-regions) gives $\min(A,P,Q)$ through $x=3z^2$. The [large-change theorem](../high-change-16/#what-is-being-minimized) gives $\min(V,G)$ from $x=z^4+4$ onward. We fill the interval between them.

The five switches follow from ordinary comparisons. In particular,

$$x(N-Q)=(3S-1-x)x+S,\qquad x(N-V)=2(S-1)(x-\gamma),\qquad V-G=x-m.$$

The positive root $\beta$ of the first expression is strictly between $3S-1$ and $3S$. The successive ranges are ordered since

$$1<\alpha<6<3z^2<\beta<3S<z^3/2<\gamma<z^3<z^4+4<m.$$

Indeed, $4/x+5/x^2+3/x^3$ decreases through 1 between 5 and 6, giving $\alpha$. For the middle inequalities use $6S<z^3$ and $2\gamma=z^3+(z^3-S+1)/(S-1)$. We will show that the minimum is $\min(Q,N)$ from $3z^2$ to $z^3/2$ and $\min(N,V)$ from $z^3/2$ to $z^4+4$.

## Reductions from earlier exclusions

Throughout the remaining interval, $x\ge3z^2$. Here are the earlier results used below.

* [Run counts](../alternation-16/#proof-by-run-counts). With no extras at six or more runs we have $E_5\ge2$. For $E_5=2,3,4$ we have $E_4\ge10,8,5$ respectively.
* [Unequal weights](../unequal-16/#six-finite-exclusions). Under the same assumption and with all five-run extras at $\ell=0$, two five-run extras force a four-run extra at $\ell\ge4$. Three force one at $\ell\ge2$. In the latter case if all four-run extras have $\ell\le2$ and at most two have $\ell=2$, a three-run extra has $\ell\ge5$ by **edge**.
* [Large change weights](../high-change-16/#eight-new-exclusions). For two isolated five-run extras, the four largest four-run values of $\ell$ are at least 4, 3, 2 and 1 respectively. For three isolated five-run extras we also use **split** and **last** from that table. Here and below, isolated means $\ell=0$.

One extra at six or more runs costs at least $x^2>Q$. Five or more at five runs cost at least $5x>Q$. Four cost at least $Q$. To see the last statement, six four-run extras give $4x+6\ge Q$. With exactly five, any positive $\ell$ at either level pays at least $z-1$ above $4x+5$. If all are isolated, **four** in the unequal-weight exclusions gives at least three extras at three runs.

If $E_5=2$ or 3 and a five-run extra has positive $\ell$, the cost is at least $(1+z)x>Q$. With two isolated five-run extras the cost is at least $2x+6+S+m$. This exceeds $V$ since

$$V-(2x+6+S+m)=x-m+(Sz^3+4)/x\le4-z^3+(Sz^3+4)/(3z^2)<0.$$

Only three isolated five-run extras need further attention. Subtract the common $3x$ for this case. Define

$$t=z^3/x,\qquad n=N-3x=3S+4+(S+3)/x,\qquad v=V-3x=(1+t)S+6+4/x.$$

In particular $(S+3)/x<1$. For $j\le4$ define the degree $b=3j+\ell$. The price of an extra is $z^{b-12}t^{4-j}$. We will compare the remaining cost with $n$ for $t\ge2$ and with $\min(n,v)$ for $t\le2$.

## The ten finite exclusions

Each row in the following two tables is impossible. The shared assumptions are that there are no extras at six or more runs, there are **at most three** at five runs and every five-run extra is isolated. All restrictions within a row hold simultaneously. Counts not specified in a row are unrestricted.

### Five weighted counts

For $j\le4$ let $W_b$ count the extras of degree $b$, giving each such extra multiplicity $2^{4-j}$. These multiplicities are 1, 2, 4 and 8 at four, three, two and one run respectively. They are the coefficients of $z^{b-12}$ in the price at $t=2$.

For the next five rows only, forbid all extras of degree at least 15 at $j\le4$. Entries are upper bounds. A dash leaves a count free.

| Row | $W_{14}$ | $W_{13}$ | $W_{12}$ | $W_{11}$ | $W_{10}$ | $W_9$ | Data |
|---|---:|---:|---:|---:|---:|---:|---|
| linear | 3 | 2 | – | – | – | – | [Mask](linear-used.gz) · [Proof](linear-proof.gz) |
| constant | 3 | 3 | 3 | – | – | – | [Mask](constant-used.gz) · [Proof](constant-proof.gz) |
| minusone | 3 | 3 | 4 | 0 | – | – | [Mask](minusone-used.gz) · [Proof](minusone-proof.gz) |
| minustwo | 3 | 3 | 4 | 2 | 0 | – | [Mask](minustwo-used.gz) · [Proof](minustwo-proof.gz) |
| minusthree | 3 | 3 | 4 | 2 | 2 | 5 | [Mask](minusthree-used.gz) · [Proof](minusthree-proof.gz) |

### Five ordinary counts

The next rows use ordinary counts and have their own restrictions on $\ell$. In the four-run column, a triple gives caps at $\ell=0,1,2$ respectively, with no larger value allowed. A dash within a triple leaves that entry free.

| Row | Four runs | Three runs | Two runs | One run | Data |
|---|---|---|---|---|---|
| fourth | (–,2,1) | Only 0 through 3 and 5, at most one at 5 | $\ell\le8$ | $\ell\le12$ | [Mask](fourth-used.gz) · [Proof](fourth-proof.gz) |
| threeones | (5,3,1) | Only 0 through 3 and 5, at most one at 5 | $\ell\le6$ | $\ell\le9$ | [Mask](threeones-used.gz) · [Proof](threeones-proof.gz) |
| onetwo | (4,1,3) | $\ell\le4$, at most one at 4 | $\ell\le5$ | $\ell\le8$ | [Mask](onetwo-used.gz) · [Proof](onetwo-proof.gz) |
| zeros | (3,3,3) | $\ell\le3$ | $\ell\le6$ | $\ell\le9$ | [Mask](zeros-used.gz) · [Proof](zeros-proof.gz) |
| bottom | (4,3,3) | Only 0, 1, 2 with caps 2, 1, 1 | $\ell\le3$ | $\ell\le6$ | [Mask](bottom-used.gz) · [Proof](bottom-proof.gz) |

### Why the checks suffice

Use the [earlier reduction](../unequal-16/#why-the-certificates-imply-these-exclusions). Each window has nested offset flags for thresholds 1 through 15. On a shift the flag at threshold $i\ge2$ implies the next window's flag at $i-1$. On a restricted circle, choosing an offset forces the corresponding visit flag. The number of distinct visited positions equals the number of positive advances, since the latter partition a full turn. When only two positions are visited, hiding either forces the choice of the other.

For a group of capacity $c>0$, a prefix count on each circle records visits up to $c+2$, forbidding any further visit. Thresholds 3 through $c+2$ on the full circle give overflow flags, one per extra. The first of these flags disables the two-position implications. In a group of zero capacity those implications always apply and no counter is needed.

For the weighted rows the only change is to the group count. Feed each overflow flag **consecutively $2^{4-j}$ times** into the group prefix counter at $j\le4$. Use a single copy at five runs and everywhere in the ordinary rows. If the flag is true, every copy advances the count. Thus the weighted sum is counted exactly on the assignment with the true visits and prefix counts. Any feasible table would give a satisfying assignment, which is the direction required for an exclusion.

Each reader generates the clauses, selects the subset indicated by the mask and checks a contradiction using reverse unit propagation. For every deduction, assuming its negation must lead to a conflict by forced assignments. The two readers reconstruct the groups separately from bit strings and integers. See [Reproduction](#reproduction) for commands.

## When $t\ge2$

An extra of degree at least 15 costs at least $z^3>n$. With none, $W_{14}\ge3$. Indeed there is at least one four-run extra at $\ell=2$. If there are only one or two, **edge** forces a three-run extra at $\ell=5$, which has multiplicity two. Each degree $b$ now contributes at least $W_b z^{b-12}$. Below degree 12 we can multiply this bound by $t/2$, since all extras there have at most three runs.

If $W_{14}>3$, the cost is at least $4z^2>n$. At equality **linear** forces $W_{13}\ge3$. A value above three gives at least $3z^2+4z>n$. At equality again, **constant** forces $W_{12}\ge4$, and any larger value gives at least $3S+5>n$.

With these three initial counts fixed at 3, 3, 4, the last three weighted exclusions apply in sequence. Counts below degree 12 are even. Thus $W_{11}\ge2$, then $W_{10}\ge2$ if $W_{11}=2$, and finally $W_9\ge6$ if both equal two. A surplus of two at degree 11 pays for the entire remaining requirement since $2z^2\ge2z+6$. A surplus of two at degree 10 also suffices. The total is therefore at least

$$3S+4+\frac{t}{2}\left(\frac2z+\frac2{z^2}+\frac6{z^3}\right)=n.$$

This gives the desired minimum $\min(Q,N)$.

## When $t\le2$

Write $p=tz=z^4/x$ and $\delta=2-t$. We have $p\ge99/100$ since $x\le z^4+4$. The targets are

$$n=3S+4+(S+3)/x,\qquad v=(1+t)S+6+4/x.$$

The following comparisons keep the smaller of these targets. A four-run extra at $\ell\ge3$ alone costs $z^3>n$. Let $a_2$ count the four-run extras at 2 and $a_1$ those at 1. We have $a_2\ge1$. At $a_2\ge4$ the lower bound $4z^2$ suffices. At $a_2=2$, **edge** gives a three-run extra at $\ell\ge5$, so the residual cost is at least $(2+t)z^2+6>v$. Two cases remain.

### One four-run extra at 2

By **edge** there is a three-run extra at $\ell\ge5$. The four-run contribution is at least $z^2+7$. We first distinguish whether $a_1$ vanishes.

* An extra at three runs with $\ell\ge6$, at two runs with $\ell\ge10$, or at one run with $\ell\ge14$ costs at least $z^2\min(p,p^2,p^3)$. This suffices along with $z^2+7$ since $z^2\min(p,p^2,p^3)\ge zp+z+p$ for $z\ge12$, $p\ge99/100$. For $p\ge1$ use $z^2p\ge zp+z+p$. For smaller $p$ use $z^2(99/100)^3>2z+1$.
* If $a_1=0$, earlier **split** now requires at least three three-run extras at 5. Thus $z^2+7+3zp\ge v$ using $2zp\ge z+p$ and $4/x<1$.
* If $a_1\ge1$, we have at least $z^2+z+6+zp$. To reach $v$ we need $p+4/x$. A second three-run extra at 5, a two-run extra at $\ell\ge9$ or a one-run extra at $\ell\ge13$ contributes at least $z\min(p,p^2,p^3)>p+4/x$. We can now assume exactly one at $(3,5)$ and at most 8 and 12 for $\ell$ at two and one run respectively.

If any three-run extra has $\ell=4$, it pays $p$. The remaining $4/x$ is covered by a ninth four-run extra, a second four-run extra at 1, or any additional three-run extra at positive $\ell$. An extra at two runs with $\ell\ge5$ or one run with $\ell\ge9$ also suffices since $zp\ge4$ and $zp^2\ge4$. In the absence of all these possibilities the earlier **last** exclusion forces four three-run extras at 0, completing the bound.

Otherwise **fourth** forces $a_1\ge3$. At $a_1\ge4$, the additional $3(z-1)$ beyond the first four-run extra at 1 covers $p+4/x$ since $p\le2z$. For $a_1=3$ we have at least

$$(1+t)z^2+3z+4.$$

If $\delta z\ge3$, this exceeds $v$. Otherwise $t>2-3/z\ge7/4$. By **threeones**, either there are at least six four-run extras at 0, or an extra occurs at two runs with $\ell\ge7$ or one run with $\ell\ge10$. Such an extra costs at least $zt^2>2$. We have thus raised the displayed bound by at least two. The new bound exceeds $v$ if $\delta\ge1/z^2$ because $\delta z\ge1/z>4/x$. If $\delta<1/z^2$, it exceeds $n$ because $\delta z^2<1$ and $(S+3)/x<1$.

### Three four-run extras at 2

The lower bound $3z^2+5$ suffices for $v$ when $\delta z\ge3$, since $\delta z^2-(1+t)z\ge3$. Hence assume $t>2-3/z\ge7/4$. An additional extra at degree at least 14 with $j\le3$ gives at least $tz^2$, sufficient for $n$. Thus $W_{14}=3$ and **linear** forces $W_{13}\ge3$.

If $W_{13}\ge4$, the bound rises from $3z^2+5$ by at least $3z$. To see this, each four-run extra at 1 raises the price by at least $z-1\ge3z/4$. Each three-run extra at 4 adds $tz\ge 2(3z/4)$, and a two-run extra at 7 or one-run extra at 10 adds at least $t^2z\ge3z$. This pays for $n$.

If $W_{13}=3$, the multiplicities leave only two possibilities.

* If $a_1=1$, there is exactly one three-run extra at 4. At least four four-run extras occur at 0. By **onetwo**, there must be a fifth, or an extra at two runs with $\ell\ge6$ or one run with $\ell\ge9$. Either alternative pays at least one. This gives $3z^2+(1+t)z+5$. It exceeds $v$ if $\delta z^2\ge2$. Otherwise $\delta z<2/z$ and $2/z+(S+3)/x<1$, so it exceeds $n$.
* If $a_1=3$, no other degree-13 extras occur. By **zeros** at least four four-run extras occur at 0. The residual cost is at least $3S+4$. Any further degree-12 extra suffices since $(S+3)/x<1$. Otherwise $W_{12}=4$. By **minusone**, $W_{11}\ge2$. If greater than two, its price is at least $\min(2t,t^2,t^3)/z\ge(S+3)/x$, since $t\ge7/4$ and $(S+3)/x=(t/z)(1+1/z+3/z^2)$. At equality there is exactly one three-run extra at 2, contributing $z^2/x$. Then **minustwo** forces $W_{10}\ge2$. If greater than two its price is at least $\min(2t,t^2,t^3)/z^2\ge(z+3)/x$. At equality there is exactly one three-run extra at 1, contributing $z/x$. Finally **bottom** forces at least three three-run extras at 0, paying $3/x$. This proves the bound $n$.

All cases give at least $\min(n,v)$. Together with the explicit tables, this proves the formula for every $z\ge12$ and $x>0$.

## Reproduction

In the supplement directory, run the [JavaScript reader](replay.mjs) on the five weighted exclusions and the five ordinary exclusions.

    node replay.mjs linear
    node replay.mjs constant
    node replay.mjs minusone
    node replay.mjs minustwo
    node replay.mjs minusthree
    node replay.mjs fourth
    node replay.mjs threeones
    node replay.mjs onetwo
    node replay.mjs zeros
    node replay.mjs bottom

The [Python reader](verify.py) takes the same case names. For example, run `python -I -B verify.py minusthree`. The optional `--native` flag uses MiniSat propagation with `python-sat==1.9.dev27`. The [recorded checks](checks.txt) use both implementations. Earlier exclusions can be checked using the commands in [the research replay guide](../REPLAY.md).

OpenAI Codex assisted extensively with the mathematics, computations, testing and writing. These computer-assisted arguments await independent review.

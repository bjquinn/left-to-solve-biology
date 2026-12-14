# Proof of the priority formula

Use the notation of the [statement](README.md). Letters other than the distinguished one will be called the remaining letters. Put $\Delta=F-E$. We show why the best first table in isolation can force a loss of exactly $\Delta$ in the combined rule. The proof uses four additional finite exclusions.

## Separate the first letter

The full weight matrix has an invariant subspace of vectors constant on the remaining letters. Its restriction there is the two-by-two matrix in the statement. It kills the subspace supported on the remaining letters with coordinate sum zero. The trace of the seventeenth power therefore gives $Z$ by enumerating closed walks. There are $m+1$ constant words of weight one. Each moves once. On any nonconstant circle there are 17 distinct rotations. The advances are nonnegative, at most 16 and sum to 17. At least two are positive, giving $B$.

Encode the first letter by zero and each remaining letter by one. Group the nonconstant binary masks into rotation classes. If there are $j$ runs of ones and $\ell$ edges 11, there are $j+\ell$ positions to fill. The sum of weights over fillings at one orientation is $m^{j+\ell}(bc)^j=x^jm^\ell$. An **extra** is a positive advance beyond the two required on a circle. Each extra on a binary circle therefore costs $x^jm^\ell$ when the same behavior is used for every filling.

Let $M$ count moves on the $m^{17}$ words over the remaining letters. Their baseline is $B_m=m+2(m^{17}-m)/17$. By the [uniform priority theorem](../unequal-16/Priority.md), $M\ge B_m+E$. Constant offset on these windows would give $M=m^{17}=B_m+F$.

All windows containing a zero use one binary table $T$, except that $T[65535]$ has yet to be defined. This entry matters among nonconstant masks only when a sole zero leaves the window. Write

$$L=T[32767],\qquad R=T[65534].$$

These are the offsets immediately before and after the hidden zero. Every length-16 window on the remaining letters occurs in the middle of this pair of shifts. Its actual offset $s$ belongs to

$$I=[0,15]\cap[L-1,R+1]\cap\mathbb Z.$$

The number of moves on these two shifts is

$$g(s)=[1+s-L>0]+[1+R-s>0].$$

Complete $T$ with any minimizer of $g$ on $I$. The table is forward because the two inequalities defining $I$ cover both new shifts. The all-ones self-loop is automatically forward. Call all minimizers preferred. If $C$ is the binary excess of the completed table, the total excess is exactly

$$C+M-B_m+bc\sum_{u}\big(g(s(u))-\min_I g\big),$$

where $u$ runs through the $m^{16}$ remaining-letter windows. Each such window uniquely labels a circle with a single zero, of weight $bc$ per rotation. All other nonconstant binary circles see the same offsets for every filling.

## Achievable costs

For A, P, Q the pair $(L,R)$ is $(0,15)$ and both shifts always move. Use the optimal uniform priority rule inside. Specifically, for three remaining letters use P on the next letter and A on the last two. For two remaining letters use A. Always keep the final binary table's all-ones value for the last letter.

For V and G the triples $(L,R,T[65535])$ are $(1,2,3)$ and $(13,14,15)$ respectively. Use the listed last offset on every remaining-letter window. It minimizes $g$. The [binary census](../binary-complete-16/optimum.py) and the [direct shift counts](test.py) now give all five costs of the statement.

## When the boundary alone forces the loss

In the rest of the proof the rule names $A,P,Q,V,G$ stand for the middle column of the table in the statement. Put $D=\min(V,G)$, and let $\rho$ be the positive root of $x^2-(S+1)x-H+3=0$. The [complete binary formula](../binary-complete-16/) at repeat ratio $m$ says that $C/x^4$ is at least $\min(A,P,Q)$ up to $\rho$ and at least $D$ thereafter. Thus the result through $\rho$ follows immediately from $M\ge B_m+E$ and the constructions.

Take $x\ge\rho$ from now on. We need to show the total excess is at least

$$E+\min(x^4 Q,\ x^4 D+\Delta). \tag{1}$$

In particular, $x\ge a$ where $a=11$ for $m=2$ and $a=25$ for $m=3$. This implies $bc=x/m\ge2m$.

If $(L,R)\ne(0,15)$ then at least one equality in the two forward inequalities is attainable in $I$. There is at least one feasible offset. The preferred offsets are those of $L-1,R+1$ that lie in $I$, counting a coincidence just once. If $L\ne R+1$, no two preferred offsets differ by one.

Let $d$ count windows on the remaining letters whose offset is not preferred. For $L\ne R+1$ a shift of zero advance must touch one of these windows, since the offset decreases by one. Each such window occurs as prefix or suffix of at most $2m$ oriented words. Thus $M\ge m^{17}-2md$. The surcharge in the exact identity is at least $bc\,d$, so the combined cost is at least $C+F$. This proves (1) except in two cases.

* **Free boundary** means $L=0,R=15$.
* **Adjacent boundary** means $L=R+1$.

In the adjacent case we can still use $M\ge B_m+E$. What matters is the cost the *first* table must then incur.

## Four finite exclusions

Let $E_j$ count extras with $j$ runs in the completed binary table. In the following table suppose no extras have six or more runs and every five-run extra is isolated, meaning $\ell=0$. The last column gives a necessary consequence.

| Boundary | Assumption | Consequence | Proof files |
|---|---|---|---|
| Free | $E_5\le3$ | At least one four-run extra with $\ell\ge4$ | [Mask](boundary-used.gz) · [Proof](boundary-proof.gz) |
| Free | $E_5\le2$ | At least two four-run extras with $\ell\ge4$ | [Mask](second-used.gz) · [Proof](second-proof.gz) |
| Adjacent | $E_5\le3$ | The first consequence or an extra at $(j,\ell)=(1,15)$ | [Mask](adjacent-used.gz) · [Proof](adjacent-proof.gz) |
| Adjacent | $E_5\le2$ | The second consequence or an extra at $(1,15)$ | [Mask](pair-used.gz) · [Proof](pair-proof.gz) |

Each proof assumes the negation of its consequence. The [Python reader](verify.py) and [JavaScript reader](replay.mjs) independently generate the [binary counting constraints](../binary-complete-16/Proof.md#why-the-certificates-imply-the-exclusions). For clarity, thresholds record whether each offset reaches $i$ for $1\le i\le15$. Reaching $i\ge2$ forces the next window to reach $i-1$. The selected positions on each restricted circle are flagged. There are as many distinct positions as positive advances since the advances partition a single turn. If there are two positions, hiding one forces selection of the other. Prefix counters enforce the caps on numbers of extras.

The free case fixes the first threshold of $L$ false and the last threshold of $R$ true. The adjacent case fixes those thresholds true and false, respectively, and imposes $[L\ge i+1]=[R\ge i]$ for $1\le i\le14$. These 14 equivalences are 28 binary clauses. The two unit clauses in each case are always included. A mask selects a subset of the other clauses. Each line of the proof is verified by unit propagation under its negation, ending in a contradiction. The [replay logs](checks.txt) give the sizes.

## Accounting for the first table

Prices in this section are divided by $x^4$. We can finish if $C/x^4\ge Q$ or $C/x^4\ge D+\Delta/x^4$. We cite the [earlier run counts](../alternation-16/#proof-by-run-counts) and the named rows of the [binary proof](../binary-complete-16/Proof.md#finite-exclusions).

An extra at six or more runs costs at least $x^2>Q$. Otherwise $E_5\ge2$. Five or more five-run extras cost at least $5x>Q$. With four, $E_4\ge5$. Six at four runs suffice, and with exactly five the **four** exclusion forces $E_3\ge3$, giving $Q$. With three, $E_4\ge8$. If any of the three is nonisolated we get at least $(2+m)x+8>Q$.

With two five-run extras, $E_4\ge10$ and the three largest four-run repeat counts are at least 4, 3, 2 by **first**, **second**, **third**. If both five-run extras are isolated, the [tail1 exclusion](../high-change-16/#eight-new-exclusions) makes the fourth largest at least 1.

The following three lower bounds therefore apply.

| Situation | Bound |
|---|---:|
| Three isolated, at least one four-run repeat count at least 4 | $3x+7+m^4$ |
| Two isolated, at least two four-run repeat counts at least 4 | $2x+6+S+2m^4$ |
| Two, at least one nonisolated | $(1+m)x+7+m^2+m^3+m^4$ |

Each bound suffices. Take $t=14$ or $42$ for $m=2$ or $3$ respectively. On $[a,t]$, subtract $4x$ and bound each linear remainder below at its smaller endpoint value. Each exceeds $5+3/a$. On $x\ge t$, subtract $V,G,G$ respectively. The remainders are at least

$$\min\{1+m^4-S,\ m^4-m^3,\ (m-1)t+1-m\}-H/t>\Delta/t^4.$$

The inequalities use only the two integer parameter sets and are [checked exactly](test.py).

## Paying for an adjacent boundary

By the four exclusions, the only remaining case has an extra at $(1,15)$, worth $xm^{15}$ before scaling. This exceeds $\Delta$ already at $x=a$. We show how to count it without charging any extra twice.

For two isolated five-run extras, the [two-extra argument](../binary-complete-16/Proof.md#two-five-run-extras) bounds the contribution from runs three through five alone by at least $\min(P,Q,V,G)=D$ on $[\rho,114]$. The [large-change argument](../high-change-16/) gives $G$ above 114 using those same run counts. Neither uses the one-run price. For three isolated extras the large-change estimate $3x+7+m^2\ge G$ also suffices for $x\ge u$, where $u=28$ for $m=2$ and $114$ for $m=3$. Indeed the **rise** exclusion gives the term $m^2$, and $x-m^3-m^4+1-m-H/x$ is increasing and positive at $u$.

It remains to handle three isolated extras for $\rho\le x\le u$. The largest four-run repeat count is 2 or 3, by **rise** and the cases already handled. The scaled cost from runs three through five is at least

$$3x+6+S+\min(m^2-m,\ m^5/x).$$

* If at least two four-run counts reach 2, the four-run terms alone give $6+2m^2$.
* Otherwise **ridge** forces a three-run count at least 5. If a second four-run count reaches 1 we have $6+S$ at four runs, as required.
* If all the other four-run counts are zero, **alone** forces one three-run count at least 8 or at least three of them at least 5. We have $m^8\ge3m^5$ and $2m^5/u\ge m-1$, so the three-run terms cover $m^5/x$ and the shortfall of at most $m-1$ at four runs.

Set $y=m^5/(m^2-m)$ and $J=\max(Hy^2,(m^4+4)u^2)$. Compared with $x^4V$, the unscaled shortfall is at most $xJ$. For $x\le y$ discard the minimum and bound $Hx^3$ by $xHy^2$. For $x\ge y$ the term $m^5/x$ leaves only $(m^4+4)x^3$. In both cases the one-run price pays the shortfall and the entire loss since

$$x(m^{15}-J)\ge a(m^{15}-J)>\Delta.$$

This proves (1). The constructions attain it. Finally $x^4(Q-V)=x^3(x^2-(S+1)x-H+3)$ increases strictly from zero for $x\ge\rho$. It crosses $\Delta$ in the rational interval given in the [statement](README.md), before $V$ meets $G$ at $m^3+m^4$. The earlier switches follow from the binary formula. This completes the proof.

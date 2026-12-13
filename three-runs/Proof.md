# A third-order bound for arbitrary forward selectors

[Overview](README.md) · [Executable rule](scan.py)

## 1. Statement

Use $q\ge2$ letters, width $w\ge2$, fragment length $w+1$ and window length $L=2w$. Let F be any function from windows to offsets $0,\ldots,w-1$. For a context of $L+1$ letters the advance is $1+F(\text{suffix})-F(\text{prefix})$, using windows of length L. We require this to be nonnegative for every context. A positive advance costs one.

A switch at $i$ separates the letters at positions $i-1,i$ with indexing from zero. For contexts with $h$ switches we sum costs over the $\binom Lh$ placements and **average** over the $q(q-1)^h$ equally likely lists of successive run labels. Call this $C_h$. With the symmetric repeat probability $p$ from the [overview](README.md), write $e=1-p$. Then

$$
d_F(p)=\sum_{h=0}^L C_h e^h p^{L-h}.
$$

The initial letter is uniform and the alternatives at each change have equal probability. At fixed $h$ the prefix and suffix windows have the same distribution because each omits one end gap and the chain of run labels is stationary. Thus total advance under the same summation and averaging is $\binom Lh$. In particular $C_0=1$, $C_h\ge\binom Lh/w$, and $q(q-1)^h C_h$ is integral.

Define

$$
N=\binom{w-1}2,\qquad R=\binom{2w-1}2+N,\qquad
K=R-\frac{3N+w}{2},\qquad
\theta=\frac{q-2}{(q-1)^2}.
$$

**Lower bound.** The vector $(C_0,C_1,C_2,C_3)$ is lexicographically at least

$$
(1,2,3w-2,B),\qquad B=(1-\theta)K+\theta\,2(w-1)^2.
$$

This compares entries only after equality at every preceding entry. For two letters $B=K$ and equality is attainable simultaneously at every width. At each fixed width there are finitely many rules. The lexicographically smallest full vector therefore gives the minimum for $p<1$ sufficiently close to 1. On two letters the minimum density has expansion

$$
p^{2w}+2ep^{2w-1}+(3w-2)e^2p^{2w-2}+Ke^3p^{2w-3}+O(e^4).
$$

On four letters at width 15 the lower bound on the fourth entry is $1085/3$ and our construction gives $10181/27$. Section 5 converts the bounds to finite probabilities.

## 2. Paths with up to three switches

This section adapts the [change-position proof](../ordered-31/Proof.md) to paths with specified run labels. It is important that the labels of the windows before and after a switch exits need not be the same.

### One and two switches

We have $C_1\ge2$. For equality every individual one-switch advance must be zero or $w$, since otherwise the cost times $w$ would exceed total advance. Slide one change from a constant window of letter A to one of letter B. Over $L$ steps the net advance is $L+c_B-c_A$, with $c_A,c_B$ the constant-window offsets. Divisibility by $w$ forces a common offset c. The one-switch offset at position i is then $(i+c)\bmod w$ for all labels. With switches at 1 and L an interior $0<c<w-1$ would give a forbidden drop from $c+1$ to $c-1$. Reversing every window and replacing the output by $w-1$ minus that output preserves all counts and reverses each tested pair. We may take $c=0$.

Fix a list $U=(A,B,C)$ of three run labels with adjacent labels distinct, and a spacing $1\le s<L$. At time $s\le v\le L$, place switches at $L-v,L+s-v$, retaining only internal positions. At the start the second switch is outside the window and the visible labels are A,B. At the end the first has left and the labels are B,C. Let $Y_s^U(v)$ be $v$ plus the offset. The endpoints are $w\lceil s/w\rceil$ and $L+(s\bmod w)$. Every two-switch placement occurs once among these path edges. The net advance divided by $w$, rounded up, requires $2-\lfloor s/w\rfloor$ moves on each path. Summing yields $C_2\ge3w-2$.

Assume equality for now. Every path has the minimum number of moves. Let $A_s^U(v)$ be $\lceil s/w\rceil$ plus the moves up to time $v$ on this path. Write

$$
D_s^U(v)=w A_s^U(v)-Y_s^U(v),\qquad
d_{s,t}^U=D_s^U(s+t),\qquad
\delta_s=w\lceil s/w\rceil-s .
$$

Since each paid step advances at most $w$, D increases weakly from zero to $\delta_s$. The notation $d_{s,t}^U$ is used for $s,t>0$, $s+t<L$.

### Three switches

Now take four successive labels A,B,C,D and write $U=(A,B,C)$, $V=(B,C,D)$. The pairs U,V are dependent, with identical marginals. For spacings $s,t$ and $u=L-s-t>0$, the three-switch path moves the three positions $L-v,L+s-v,L+s+t-v$ from time $s+t$ to $L$. Its absolute endpoints are $Y_s^U(s+t)$ and $s+Y_t^V(t+u)$. A lower bound on its number of moves is

$$
A_t^V(t+u)-A_s^U(s+t)+
\left\lceil\frac{s+d_{s,t}^U-d_{t,u}^V}{w}\right\rceil .
$$

The A terms cancel in expectation after summation over all ordered compositions $s+t+u=L$, by cyclic rotation. The sum of $\lceil s/w\rceil$ alone is R. The displayed ceiling can save at most one from that benchmark, exactly when

$$
a=s\bmod w>0,\qquad d_{t,u}^V\ge d_{s,t}^U+a.
$$

This requires positive $t\bmod w$ and $a+(t\bmod w)\le w$. There must be exactly one gap at least $w$. If all three were smaller then $s+t>w$.

For each orbit of possible savings under cyclic rotation, write the gaps with the large one last as $(a,b,w+c)$, where $a,b>0$, $c\ge0$ and $a+b+c=w$. For a triple W of labels define

$$
x_W=d_{a,b}^W,\qquad y_W=d_{b,w+c}^W,\qquad z_W=d_{w+c,a}^W .
$$

For $c>0$, $x_W$ is either zero or at least $c+1$. Indeed at time $a+b=w-c$ any paid step makes $A_a^W\ge2$, whereas $Y_a^W\le w-c+w-1$. Also $x_W\le b+c$, $y_W\le a+c$, and $z_W$ is zero or $a+b$ because the large spacing has just one paid step. Consequently the three possible savings have the following exact descriptions.

| Rotation | Event |
|---|---|
| I | $x_U=0$ and $y_V\ge a$ |
| II | $y_U\le a$ and $z_V=a+b$ |
| III | $z_U=0$ and $x_V>0$ |

For $c=0$ only I can save and it requires $x_U=0$, $y_V=a$. The same dichotomy for x follows by taking $c=0$.

## 3. Bounding the savings

We first bound the average for any joint law of U,V with equal marginals. We then sharpen it on a subset of label lists.

Fix $b$ and put $m=w-b-1$. For $c=1,\ldots,m$ write $T_c$ for the sum of the three event probabilities. By the table, I and III use disjoint alternatives of the same marginal for x, so their probabilities sum to at most one. Likewise II and III sum to at most one by the alternatives for z. Hence

$$
T_c\le 1+\min\{\Pr(y\le a),\Pr(y\ge a)\}.
$$

Probabilities without a subscript use the common marginal. For each list of labels the value $y=D_b(b+w+c)$ is nondecreasing in $c$, while $a=w-b-c$ strictly decreases. Thus $\Pr(y\le a)$ at any later index is at most $1-\Pr(y\ge a)$ at an earlier index. **At most one** $T_c$ can exceed $3/2$.

Let $r$ be the probability that y equals $w-b$ at $c=0$. The boundary saving is at most $r$. For positive c the same fraction already has $y>a$, so $T_c\le2-r$. For $m\ge1$ there are two cases.

* If $r\ge1/2$, the total is at most $r+m(2-r)\le 3m/2+1/2$.
* If $r<1/2$, the possible exceptional term exceeds $3/2$ by at most $1/2-r$. Including the boundary again gives at most $3m/2+1/2$.

For $m=0$ the boundary contributes at most one. Summing over $b=1,\ldots,w-1$ gives at most $(3N+w)/2$ savings. This proves the lower bound K.

### A sharper bound when the first and last run labels agree

The event $D=A$ has probability $\theta$. When it has positive probability, the labels A,B,C are then uniformly distributed over ordered distinct triples. The conditional marginals of U,V are still identical, as they also are on $D\ne A$.

On $D=A$ the law permits coupling the three rotations by using the three successive label triples $U=(A,B,C)$, $V=(B,C,A)$ and $W=(C,A,B)$. Evaluate I with $(U,V)$, II with $(V,W)$ and III with $(W,U)$. Each pair has the required law. For $c>0$, I needs $x_U=0$ while III needs $x_U>0$. II needs $z_W=a+b$ while III needs $z_W=0$. A second saving therefore requires I and II together, forcing $y_V=a$. At the boundary a saving also requires $y_V=a$. For fixed b and labels this equality holds at most once as c varies. The total is at most $N+(w-1)=\binom w2$, giving $R-\binom w2=2(w-1)^2$. Combining the conditional bounds proves the stated B.

## 4. Constructing a rule

Fix any coloring of the possible successive triples of run labels by two modes, low and high. Use zero on a constant window and $i\bmod w$ for a single switch at i. For two switches $i<j$ use their three labels to choose one of the following functions.

* Low returns $i-1$ if $i<w$ and $j-i<w$. Otherwise it returns $i\bmod w$.
* High returns $j\bmod w$, except when $j=i+1$ and $i\ge w$, in which case it returns $i\bmod w$.

Write $P_U(i,j)$ for the function selected by triple U. For three or more switches retain only the first three at $i,i+s,i+s+t$. Take U and V from their four successive run labels as above, put $u=L-s-t$, and compute

$$
A=P_U(u,u+s),\qquad E=P_V(s,s+t),\qquad
F=\min\{(i+A-u)\bmod w,\ i+E\}.
$$

These formulas give offsets in range. The modulo operation always uses the nonnegative remainder.

### Forwardness and path costs

One-switch paths have two full jumps. For two switches, use the absolute coordinate from Section 2. For $s<w$ the path starts at $w$ and ends at $2w+s$. In low mode its internal values are $w$ while the first switch index is at least $w$, then $2w-1$. In high mode they are $w+s$ while the second index is at least $w$, then $2w+s$, with the initial value $w$ substituted when $s=1$ and the first index is at least $w$. These give exactly two positive jumps, each at most $w$. For $s=w$ the path jumps from $w$ to $2w$ at entry. For $s>w$ it starts at $2w$ and ends at $w+s$, making its only jump at exit in low mode and at entry in high mode.

For a three-switch path the endpoint displacement $u+E-A$ is nonnegative. In low mode $A\le u$. In high mode without the exception, $A=(u+s)\bmod w\le u+(s\bmod w)$. For $u\ge w$ the displacement is nonnegative automatically. Otherwise $s+t>w$.

* If V is low and $E=s\bmod w$, the preceding inequality suffices. If $E=s-1$, then $s,t<w$ and $u+s=2w-t>w$, so $A=u+s-w$.
* If V is high and the exception is absent, $E=(s+t)\bmod w=w-u$. In the exception $t=1$ and $s\ge w$, so $u+E=w-1$.

At elapsed time $v=u-i$ before the end, the absolute choice is

$$
\min\{A+w\lceil(v-A)/w\rceil,\ u+E\}.
$$

This includes the first endpoint $v=0$. Thus the choice stays put until passed by the left edge, then jumps the full width or just enough to reach the final endpoint. At $v=u$ use the prescribed $u+E$. If the endpoint has not yet been reached, the remaining jump is at most $w$ since the previous absolute choice was at least $u-1$ and $E\le w-1$. All positive jumps except possibly the last have length $w$. Hence the ceiling bound for this path is exact.

It remains to check contexts with more than three switches. Unless the first switch leaves, both decisions are determined by the same first three switches along one path. When it leaves, $i=1$. If U is low the old offset is at most one, because $A=u\bmod w$ or $u-1$. If U is high the old offset is at most both $1+E$ and $1+s$. We need a suffix offset of at least $\min(E,s)$.

For that suffix the first switches are at $s,s+t$. If V is low, its three-switch formula returns at least $P_V(s,s+t)=E$. Indeed its first term is $s\bmod w$ or $s-1$, the latter possible only for $s<w$ and $t<w$, and its cap is at least s. If V is high the first term is $(s+t)\bmod w$ unless the initial exception applies. In that exception $t=1$ and the term is $s\bmod w$, which equals E when $s\ge w$ and equals s otherwise. Conversely if $t=1$ and $s\ge w$, the initial exception necessarily applies since the initial first switch is at least s. Again the cap is at least s. This proves forwardness for any coloring and any continuation.

### Cost as a function of the coloring

Let $\rho=\Pr(U\ \text{low},V\ \text{high})$. The reverse transition has the same probability. For the triples in the table of Section 2 the explicit two-switch paths give the following values.

| Quantity | Low | High |
|---|---:|---:|
| $x$ | 0 | 0 if $a=1$, otherwise $w-a$ |
| $y$ | 1 | $w-b$ |
| $z$ for $c>0$ | 0 | $a+b$ |

For $c>0$ and $a>1$, the expected saving is $3\rho$. When $c>0$ and $a=1$, I always holds, II has probability $\rho$ and III is impossible. There are $w-2$ such interior triples. At $c=0$ the saving has probability $\rho$ except for $a=1$ where it is certain. Summing gives

$$
C_3=R-(w-1)-\rho\bigl(3N-(w-2)\bigr).
$$

With two letters, give the two possible triples opposite colors. Then $\rho=1/2$ and $C_3=K$, proving attainability.

On four letters numbered 0 through 3, color a triple $(a,b,c)$ high if $b=0$ or if $a\ne0$, $b\ge2$, $c\ne0$ and $(a,b,c)\ne(3,2,3)$. All other triples are low. This gives $\rho=44/108=11/27$.

To verify optimality **within this family**, put a vertex at each of the 36 admissible triples and an edge from U to V for each of the 108 admissible quadruples. Exactly $216\rho$ edges cross the coloring since the marginals agree. The supplied coloring leaves 20 edges uncut. The [exhaustive search](check.py) fixes one color by symmetry and tries both colors at every remaining vertex. A partial assignment already loses each monochromatic edge between assigned vertices. For each unassigned vertex it must additionally lose at least the smaller of its incident edge counts to the two assigned colors. Those sets of edges are disjoint, counting both directions on a two-cycle. The search prunes at 20 losses, proving that no better coloring exists. The choice of which vertex to try next only affects search time.

## 5. A bound at specified repeat probabilities

We relax the assumption of equality at two switches. Still assume $C_1=2$. Suppose a spacing path of type U has $m_s^U$ excess moves over its minimum. Then $D_s^U$ ends at $\delta_s+w m_s^U$ and remains nondecreasing. Write $\Delta=C_2-(3w-2)=\sum_s\mathbb E m_s^U$.

In the three-switch ceiling expression **only**, set all d values of every path with excess moves to zero. Leave all A terms untouched so that their cancellation is unchanged. The replacement d values meet all the restrictions used in Sections 2 and 3, including monotonicity and the two alternatives for z. Removing a positive term from the numerator can only lower the calculated bound. Removing a subtracted term from path $(t,V)$ can increase it by at most $2m_t^V$, since for $m_t^V>0$ the removed quantity is below $w(m_t^V+1)\le2wm_t^V$. For fixed t there are $L-t-1\le L-2$ choices of the other spacings. Thus

$$
C_3\ge B-2(L-2)\Delta.
$$

Write $z=(1-p)/p$ and divide the density by $p^L$. For $2(L-2)z\le1$ the extra $\Delta z^2$ pays for the possible loss in the cubic term. For $C_1>2$ use $C_1\ge2+1/[q(q-1)]$ and the universal lower bounds

$$
H_h=\frac{\left\lceil q(q-1)^h\binom Lh/w\right\rceil}{q(q-1)^h}.
$$

For $z\le z_0=1/199$, $w=15$ and $q=2,4$, the program checks

$$
\frac1{q(q-1)}+\min(0,H_2-(3w-2))z_0+\min(0,H_3-B)z_0^2>0.
$$

This covers the remaining case. Therefore for $199/200\le p\le1$ the vector $(1,2,3w-2,B,H_4,\ldots,H_L)$ gives a lower bound on the **rate** for all rules. The [output](scan.txt) compares it with the construction.

## 6. Comparing three explicit rules at width 15

For four letters subtract the earlier rule's coefficients from the new rule's and let $P(z)$ be the polynomial of differences. In both comparisons all terms of degree four and higher have strictly positive coefficients, as checked in [scan.py](scan.py).

* Against the first descent rule the first four differences are $0,0,0,-449/54$. Thus $P(z)/z^3$ is strictly increasing for positive z. The crossing lies strictly between $p=0.989778258311110$ and $p=0.989778258311111$.
* Against the uniform-optimal table the differences begin $0,-1/2,7/18,-1013/54$. The derivative of $P(z)/z^4$ multiplied by $z^4$ is at least $3/2-(7/9)z+(1013/54)z^2$, positive by its negative discriminant. The crossing lies strictly between $p=0.936132874549623$ and $p=0.936132874549624$.

The signs at the endpoints of each bracket are checked exactly. In each comparison the new rule wins above the crossing until $p=1$, where all rules tie.

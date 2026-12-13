# Proofs for the ordered scan and the change-position bound

[Summary and programs](README.md)

## 1. Counting moves

Fix $w\ge2$, $L=2w$ and a totally ordered alphabet of $q\ge2$ letters. A window has $L$ letters and offers $w$ possible starts of a fragment of length $w+1$. A deterministic rule F returns an offset from 0 to $w-1$. In a context of $L+1$ letters let P be the first window and Q the last. The advance is

$$
J=1+F(Q)-F(P).
$$

Forwardness means $J\ge0$ on every context. A move costs one if $J>0$ and zero otherwise. Each advance is at most $w$. For $1\le i\le L$ a switch at position $i$ means that letters $i-1$ and $i$ differ. A rule seeing only switch positions will be called a switch-only rule. Its input is a subset of $1,\ldots,L-1$.

Start uniformly and at each step repeat with probability $p$, otherwise choosing uniformly among the other letters. Set $e=1-p$. For a given number $h$ of switches, sum move costs over all placements, averaging over the $q(q-1)^h$ possible lists of successive run labels. Denote this sum by $C_h(F)$. Each particular placement has probability $e^h p^{L-h}$. Thus the density is

$$
d_F(p)=\sum_{h=0}^L C_h(F)e^h p^{L-h}.
$$

We use the same coefficients even at the endpoints by polynomial evaluation. In particular $C_0=1$. We take out-of-range binomial coefficients to be zero.

The two windows have identical distributions for uniform placements of $h$ switches. In either window the omitted end gap is a switch with probability $h/L$, the remaining switches have uniform locations, and the first letter is uniform independently of those locations. Consequently the sum of advances, with the same averaging as above, equals $\binom Lh$. Every forward rule satisfies $C_h\ge\binom Lh/w$. For a switch-only rule $C_h$ is an integer, so we may round this lower bound up.

## 2. Two rules based only on switch positions

Rule R uses the first switch position modulo $w$ or zero for a constant window. The [earlier calculation](../optimal-31/Repeated.md) gives $d_R=p^{2w}+e(1+p^w)$. Expanding the two terms involving $e$ to total degree $2w$ with factors of $p+e=1$ gives, for $h\ge1$,

$$
R_h=C_h(R)=\binom{2w-1}{h-1}+\binom{w-1}{h-1}.
$$

Rule S uses up to the first three switch positions $i,j,\ell$ in the window. Apply the following tests in order.

1. With no switch return zero.
2. If $i\ge w$ or $j$ is absent, return $i\bmod w$.
3. If $j-i\ge w$, return $j-w$.
4. If $\ell$ exists and $\ell-i\le w$, return $i$.
5. Otherwise return $i-1$.

All values are in range. To verify forwardness and count, now let the switch positions refer to the **whole context**.

* With no switch or first switch at $w$ or $L$, both rules pay since their old offset is zero. For $w<i<L$ both offsets decrease by one.
* For $1<i<w$, the chosen offset decreases by one unless a second switch enters at $L$. An entering third switch is too far away to change the test. An entering second switch makes the new S offset $w-1$. This adds a cost compared with R for exactly the two-switch contexts with $2\le i\le w-1$ and $j=L$.
* When $i=1$ and $j\le w+1$ or $j$ is absent or equal to $L$, the old S offset is at most one. With $w+2\le j<L$, the offset $j-w$ decreases by one and saves a move compared with R. All these cases are forward.
* Still with $i=1$, both rules are free when $j$ is absent or $j=w+1$, and both pay for $j=L$. For $2\le j\le w$ rule R pays. S is free exactly if $j=2$, there is a third switch in $3,\ldots,w+1$ and no fourth through $w+2$. Indeed its old offset must be one, which requires that third switch, and the new offset must be zero. With that third switch present the latter requires $j-1=1$ and failure of the new three-switch test.

For the saving with $w+2\le j<L$ the probability at fixed $j$ is $e^2p^{j-2}$. Each added cost has probability $e^2p^{2w-2}$. The final saving fixes three switches through position $w+2$, with $w-1$ possible third positions. Therefore

$$
d_R-d_S=e^2\sum_{v=w}^{2w-3}(p^v-p^{2w-2})+(w-1)e^3p^{w-1}.
$$

This is positive for $0<p<1$, including $w=2$ when the sum is empty. The first three coefficients agree. For $h\ge3$ expanding with $p+e=1$ and summing the binomial coefficients over $v$ gives

$$
R_h-C_h(S)=\binom{w-1}{h-1}+(w-1)\binom{w-2}{h-3}.
$$

In particular S has leading coefficients $(1,2,3w-2,2(w-1)^2)$.

## 3. A sharp lower bound through three switches

**Theorem.** Among switch-only forward rules, the lexicographically least possible vector $(C_0,C_1,C_2,C_3)$ is $(1,2,3w-2,2(w-1)^2)$.

Section 2 proves attainability. We minimize each successive coefficient subject to equality at all earlier ones.

### One switch

The sum of advances is $2w$, so $C_1\ge2$. Equality forces two advances of $w$ and the rest zero. Write $c=F(\varnothing)$. Follow one switch as it enters, moves left across the window and exits. At every step the offset decreases by one modulo $w$. Thus $F(\{i\})=(i+c)\bmod w$. With switches at both 1 and $L$, an interior value $1\le c\le w-2$ gives old and new offsets $c+1,c-1$, violating forwardness. Hence $c=0$ or $w-1$. Reversing the window and complementing its offset to $w-1$ preserves forwardness and every count because it reverses the pair of windows as well. We may assume $c=0$.

### Two switches

Fix a spacing $1\le s<L$. At integer time $s\le v\le L$ write

$$
Y_s(v)=v+F(\{L-v,L+s-v\}\cap\{1,\ldots,L-1\}).
$$

Successive differences are advances. From time $s$ to $L$ these edges run through each two-switch context of spacing $s$ once. The endpoints use one switch each, giving

$$
Y_s(s)=w\lceil s/w\rceil,\qquad Y_s(L)=L+(s\bmod w).
$$

Dividing the net advance by $w$ and rounding up requires at least $2-\lfloor s/w\rfloor$ moves. Summing gives $C_2\ge3w-2$. For equality every spacing has exactly this many moves. Let $A_s(v)$ be $\lceil s/w\rceil$ plus the number of moves from time $s$ to $v$, and put

$$
D_s(v)=wA_s(v)-Y_s(v),\qquad
\delta_s=w\lceil s/w\rceil-s.
$$

The unused advance on a paid step is nonnegative. Hence $D_s$ is nondecreasing from zero to $\delta_s$. Write $d_{s,t}=D_s(s+t)$ whenever $s,t>0$ and $s+t<L$.

### Three switches

Take consecutive spacings $s,t>0$ with $s+t<L$ and put $u=L-s-t$. At time $v$ the three positions are $L-v,L+s-v,L+s+t-v$, keeping only positions internal to the window. As $v$ goes from $s+t$ to $L$, the absolute selected position starts at $Y_s(s+t)$ and ends at $s+Y_t(t+u)$. Each triple of switch positions occurs on exactly one such path. Its number of moves is bounded below by the ceiling of net distance divided by $w$, namely

$$
A_t(t+u)-A_s(s+t)+
\left\lceil\frac{s+d_{s,t}-d_{t,u}}{w}\right\rceil .
$$

Summing over ordered positive triples $(s,t,u)$ of sum $L$, the A terms cancel under cyclic rotation. The sum of $\lceil s/w\rceil$ is $\binom{2w-1}2+\binom{w-1}2=R_3$. Since $0\le d_{s,t}\le\delta_s<w$, the displayed ceiling is either $\lceil s/w\rceil$ or one less. A saving of one requires and suffices that

$$
a=s\bmod w>0,\qquad d_{t,u}\ge d_{s,t}+a.
$$

In particular $b=t\bmod w>0$ and $a+b\le w$. Any triple with a possible saving has exactly one gap at least $w$. Indeed if all gaps are smaller, the first two sum to more than $w$. Rotate so that the large gap comes last and write the triple as $(a,b,w+c)$ with $a,b>0$, $c\ge0$, $a+b+c=w$. Here the letters $a,b$ denote the first two gaps after rotation.

Set $x=d_{a,b}$, $y=d_{b,w+c}$, $z=d_{w+c,a}$. The bounds are $x\le b+c$, $y\le a+c$. When $c>0$, the large spacing has just one paid edge, so $z$ is either zero or $a+b$. For this case the three possible savings in cyclic order are

$$
\text{I}\ \ y\ge x+a,\qquad
\text{II}\ \ z\ge y+b,\qquad
\text{III}\ \ x\ge z+c.
$$

There is a useful restriction on $x$. If there was no move by time $a+b$, it is zero. Otherwise $A_a(a+b)\ge2$ and $Y_a(a+b)\le a+b+w-1$, so $x\ge c+1$. Thus I and III cannot coexist, since they would require $c\le x\le c$. II and III would force $z=a+b$ and $x\ge w$, also impossible. I and II together require $y=a$. If $c=0$, the spacing $w$ has zero unused advance, so only I can save, again requiring $y=a$.

Allow one saving for each positive triple $a+b+c=w$ and one extra whenever $y=a$, including the boundary $c=0$ in the extra count only. For fixed $b$, the value $y=D_b(b+w+c)$ is nondecreasing in $c$, while $a=w-b-c$ strictly decreases. Equality occurs at most once per $b$. The total saving is therefore at most

$$
\binom{w-1}2+(w-1)=\binom w2.
$$

Subtracting from $R_3$ gives $C_3\ge2(w-1)^2$. This proves the theorem. For fixed $w$ there are finitely many switch-only rules, so agreement through these four coefficients also gives agreement with their optimum through cubic order in $1-p$ at $p=1$.

## 4. The ordered scan

Rule O takes the first strict descent modulo $w$, falling back to the last switch modulo $w$ and then to zero. Each position is the index of the letter after the change. Fix the run labels and let $i_1<\cdots<i_h$ be the switch positions in the context. For $h\ge2$, let $j$ be the rank of the first descent or $h$ if absent. If $j=1$, let $r$ be the first descent rank after 1, again falling back to $h$.

If the chosen switch persists in both windows, it moves one slot left. The offset decreases by one except at position $w$, where it wraps and incurs a charge. For $j\ge2$ the only other case is $i_j=L$, necessarily $j=h$. The new offset is $w-1$, always legal and charged. For $j=1$ the only other case is $i_1=1$. The old offset is one and the new offset is $(i_r-1)\bmod w$, so this is legal and free exactly at $i_r=w+1$. These observations prove forwardness. For $h=1$ the rule is R on both windows.

For fixed run labels the following counts result. For $j\ge2$ count placements with $i_j=w$ and add those with $i_j=L$ when possible.

$$
N_j=\binom{w-1}{j-1}\binom w{h-j}
+\mathbf{1}_{j=h}\binom{2w-1}{h-1}.
$$

For $j=1$, count $i_1=w$ and $i_1=1$, subtracting the free placements with $i_r=w+1$.

$$
N_{1,r}=\binom w{h-1}+\binom{2w-1}{h-1}
-\binom{w-1}{r-2}\binom{w-1}{h-r}.
$$

For $h=2$ both counts equal $3w-2$. For $h=3$ the only improvement relative to R is $j=2$, with saving $(w-1)(3w-4)/2$. The first two switches must go up and then down. Conditioning on the middle run label gives the probability

$$
\rho=\frac{\sum_{i=0}^{q-1} i^2}{q(q-1)^2}=\frac{2q-1}{6(q-1)}.
$$

Thus $C_3(O)=R_3-\rho(w-1)(3w-4)/2$. This is below the optimum third coefficient from Section 3 exactly when $3w>8q-4$, since S saves $w(w-1)/2$ at that coefficient. The first three coefficients of O agree with S. Finiteness now gives a strict advantage over **all** switch-only rules for $p<1$ sufficiently close to one whenever this inequality holds.

## 5. Comparison with S on the full interval

**Theorem.** If $3w>8q-4$, then $C_h(O)<C_h(S)$ for every $3\le h\le2w$. Thus $d_O(p)<d_S(p)$ for all $0\le p<1$.

For $j=1$, the product in the subtraction is at least $\binom{w-1}{h-2}$, by splitting each subset of size $h-2$ after its first $r-2$ elements. Hence $N_{1,r}\le R_h$ by Pascal's identity. For $j=h\ge2$ we have equality with $R_h$. For $2\le j<h$ the product in $N_j$ is at most $\binom{2w-1}{h-1}$ by Vandermonde's identity.

Section 4 handles $h=3$. For $h\ge4$, $j=2$ still occurs with probability $\rho$. Put

$$
B=\binom{w-1}{h-1},\qquad H=(w-1)\binom{w-2}{h-3}.
$$

On that event the saving relative to R satisfies

$$
R_h-(w-1)\binom w{h-2}
\ge 2B+\binom{w-1}2\binom w{h-3}
\ge 2B+\frac w2 H.
$$

For the first inequality expand $\binom{2w-1}{h-1}$ by splitting the ground set into sizes $w-1$ and $w$. The term using one from the first part cancels. Keep the terms using zero and two, with $\binom w{h-1}\ge B$. For the second inequality the ratio of $\binom w{h-3}$ to $\binom{w-2}{h-3}$ is at least $w/(w-2)$ when its denominator is positive. If $H=0$ then $h\ge w+2$ and $B=0$. The saving is still positive because the Vandermonde term using $w-1$ from the first part is positive and distinct from the canceled term.

For $H>0$, $B/H=(w-h+1)/((h-1)(h-2))\le(w-3)/6$. Here the hypothesis implies $w\ge5$. Consequently

$$
2B+\frac w2 H\ge (3-4/w)(B+H),
$$

since $w/2-(3-4/w)-(1-4/w)(w-3)/6=(2w-3)(w-4)/(6w)\ge0$. Multiply by $\rho$, use $\rho(3-4/w)>1$ and recall that $B+H$ is exactly the saving of S. Other run labels cannot increase cost above R, so this proves the coefficient claim. At $p=0$ use the last coefficient. At $p=1$ both rules cost one.

## 6. Explicit intervals for width 15 and four letters

The [rational calculation](rules.py) obtains every $C_h(O)$ by counting lists of run labels grouped by last letter and the descent ranks needed above. An [independent counting method](enumerate_rates.py) tracks each window's first descent or provisional last switch as it reads one letter at a time. Its state also records the current letter and switch count. Multiplicities of equal states add. It checks forwardness and obtains the same integer counts after multiplying $C_h(O)$ by $4\cdot3^h$. In particular $C_3(O)=6937/18$, compared with $392$ for S and $497$ for R.

### Against every switch-only rule

Take $z=(1-p)/p$. Divide the density by $p^{30}$ to obtain an ordinary polynomial in $z$. Section 3 and integrality split all possible switch-only coefficient lists into three cases. Lower bounds on their initial entries are respectively

$$
(1,3),\qquad(1,2,44),\qquad(1,2,43,392).
$$

The first case has $C_1\ge3$. The second has $C_1=2$ and $C_2\ge44$. The third attains the minima at one and two switches. Complete each lower vector with $\lceil\binom{30}h/15\rceil$ for every remaining $h$. Subtract the coefficients of O from each vector to form a difference $g$. The first nonzero index $i$ is respectively 1, 2 or 3. For $0<z\le 3/497$, a lower bound on the difference polynomial divided by $z^i$ is

$$
g_i+\sum_{h>i}\min(0,g_h)(3/497)^{h-i}.
$$

The [three verified values](rates.txt) exceed 0.91, 0.27 and 0.95 respectively. This proves a strict advantage on $497/500\le p<1$.

### Against the particular table optimal at uniform independent input

Let $T$ be the table from the [exact width-15 certificate](../evidence-15-16/). Its [histogram](../optimal-31/markov.py) counts charged contexts by equal adjacent pairs. Dividing the entry at $30-h$ by $4\cdot3^h$ gives $C_h(T)$. Write $b_h=C_h(O)-C_h(T)$ and $P(z)=\sum_h b_hz^h$. The first four entries are $(0,-1/2,7/18,-94/9)$ and every later entry is positive. For $z>0$,

$$
z^4\frac{d}{dz}\left(\frac{P(z)}{z^4}\right)
\ge \frac32-\frac79z+\frac{94}9z^2>0.
$$

The last quadratic has negative discriminant and positive leading coefficient. There is exactly one crossing in the open interval because $P(z)/z^4$ goes from negative infinity to positive infinity. Exact signs at two rational endpoints place the crossing at

$$
0.904316284819217 < p_* < 0.904316284819218.
$$

T wins for $0\le p<p_*$ and O wins for $p_*<p<1$. They tie at $p_*$ and 1. The result concerns this specific table, which is optimal at $p=1/4$. It does not establish an optimum for this correlated source.

## 7. An exact small case

For $w=3$, [small.py](small.py) finds the lexicographically least full switch-only vector $(1,2,7,8,7,3,1)$. Its [printed witness](small.txt) is indexed by the five switch bits in increasing binary order, most significant bit first. The first digit is the offset on a constant window.

Section 3 fixes the leading four entries of a lexicographic optimum and permits orientation $F(\varnothing)=0$. Thus all entries on windows with at most one switch are known. To extend the table for each $h=2,\ldots,6$, group contexts with $h$ switches by their successive spacings. Each group is a path starting with the last switch entering at position 6 and ending with the first switch leaving at position 1. The two endpoint windows each have $h-1$ switches and are already assigned. Every window with $h$ switches is internal to exactly one such path, determined by its spacings. The program checks this partition directly.

For each path it tries every assignment to its interior and discards negative advances. It combines all path choices, enforcing only the proven costs at $h=2,3$. On every completed table it checks all 64 contexts again, obtaining 4,840 tables in 22 coefficient classes. This accounts for every lexicographic minimizer up to reversal.

For any different vector, its first difference from the minimum at some index $i$ is at least one in the positive direction. Each later entry is at least $\lceil\binom6h/3\rceil$. Applying the same negative-term estimate as in Section 6 with $z\le1/5$ gives positive margins for all six choices of $i$. Thus the printed table is optimal among switch-only rules for $5/6\le p<1$. At 1 all tables tie.

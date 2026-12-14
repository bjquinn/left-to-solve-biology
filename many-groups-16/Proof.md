# Proof for a partition of any finite alphabet

Use the [notation and model](README.md). Assume first that all groups are still present. We will apply the same reasoning to the smaller alphabet after each choice, omitting empty groups.

## Contributions to the weighted count

The full matrix of pair weights acts on vectors constant within each group by the group matrix $M$, and vanishes on vectors summing to zero in each group. Thus $Z$ counts oriented closed walks of length 17. Each constant word contributes one move. Every nonconstant word has 17 distinct rotations. Advances $1+v-u$ between successive offsets are nonnegative, sum to 17 over a turn, and are at most 16. This gives the baseline $B$, with two positive advances for each nonconstant rotation class.

As in the [two-group proof](../two-groups-16/Proof.md), charge each nonconstant class to its earliest letter in priority order. For this stage encode that letter by zero and the rest by one. Except when a sole zero is hidden the binary mask determines the decision. Complete the all-ones entry of the table by the cheapest actual filling for that single-zero circle. This preserves forwardness and lower-bounds the cost of every filling. Each extra positive advance beyond two now costs the total weight of fillings of one orientation of the mask.

Put $y=h^2$. With $N$ letters available, including the letter being tested, let $i$ be its group's current size. Its isolated-one price parameter is

$$x_i=i-1+(N-i)y.$$

Indeed an isolated one can be filled by $i-1$ same-group letters at weight one or $N-i$ other letters at weight $y$. Thus a mask with $l$ isolated ones and no other ones has filling weight $x_i^l$. For $N\ge3$, tables A, P and Q attain $\Phi(x_i)$ as an upper bound at this stage. They charge only masks of this type and combine with any forward rule for the suffix. Their two boundary offsets 0 and 15 make both shifts around a hidden sole zero positive for any continuation.

When $i\ge2$, the [identical-partner argument](../two-groups-16/Proof.md#a-letter-with-an-identical-partner) proves this price is minimal. For $N=2$ use the [exact binary formula](../alternation-16/) $\Psi(x_i)$. When just one group remains the model is uniform. If all groups contain one letter each the result is the [uniform change-weight theorem](../unequal-16/Priority.md), and all orders have the same optimum. This also handles any partition at $h=1$.

## Testing a letter alone in its group

Suppose $i=1$ and $r=N-1\ge2$. Call the remaining $r$-letter weight matrix $W$. All its entries are either 1 or $h$, and it is symmetric. A run of $d$ ones in the mask has filling weight

$$R_d=y\,\mathbf{1}^{\mathsf T}W^{d-1}\mathbf{1},\qquad R_1=x=ry.$$

The end transitions give $y$, and distinct runs fill independently. Write $s$ for the largest number of nonneighboring ones in a mask. If $R_d\ge x^{\lceil d/2\rceil}$ for every $d$ and $x\ge1$, the [separated-position lemma](../two-groups-16/Proof.md#a-binary-lower-bound-using-separated-positions) gives the lower bound $\Phi(x)$.

For $h\le1$ each row sum of $W$ is at least $z=1+(r-1)h$. Thus $R_d\ge xz^{d-1}$, with $z\ge1$ and $z\ge rh\ge\sqrt{x}$. For $x\ge1$ this suffices. For $x<1$ a mask with $l$ runs weighs at least $x^l$. The binary change-weight theorem therefore gives $\Psi(x)=x^7=\Phi(x)$. This completes the singleton estimate when $h\le1$.

Now suppose $h>1$. Each row sum is at least $r$, so $y\le r$ suffices by $r\ge\sqrt{x}$. Even when $y>r$, dropping all internal edge factors gives $R_d\ge x$, and hence the general lower bound $\Psi(x)$ by the same run-count theorem.

### A bound from splitting the remaining alphabet

Suppose the remaining letters can be split into two unions of groups with sizes $a,b\ge2$, $a+b=r$. This is possible whenever there is a group with size between 2 and $r-2$. Define $T_k=\|W^k\mathbf{1}\|^2$. Symmetry of $W$ and Cauchy–Schwarz give $T_k^2\le T_{k-1}T_{k+1}$. Since $T_0=r$ and all terms are positive, $T_k\ge r(T_1/r)^k$.

Each row from one union has all its entries into the opposite union equal to $h$. Thus

$$T_1\ge a(bh)^2+b(ah)^2=abry\ge r^2 y,$$

using $ab\ge a+b$ for $a,b\ge2$. It follows that $R_{2k+1}=yT_k\ge x^{k+1}$. Also $R_{2k+2}\ge R_{2k+1}$ by appending the same last letter, at no change in weight. We have proved the required price lower bound at every run length.

### A large group and two singletons

If the remaining letters are all in one group, the starting alphabet had only two groups, already covered by the [two-group theorem](../two-groups-16/). If they are all singletons, use the uniform change-weight theorem. The remaining case after the split argument has one group of size $r-1$ and one singleton besides the letter being tested, with $r\ge3$ and $y>r$.

For $r=3$ and $h\le2$, the smallest row sum is $2+h\ge\sqrt{3}h=\sqrt{x}$, so the same bound $\Phi(x)$ holds. In the other cases we show directly that starting with a singleton is strictly worse than an available order. Its first stage alone costs at least $\Psi(ry)\ge 2(ry)^5$, since $ry>r^2$. In comparison, use the large group first, then the final pair. This has attainable cost

$$\Psi(y)+\sum_{k=0}^{r-2}\Phi(2y+k).$$

This is just an upper bound on one competing order, which need not be optimal. Put $Q(t)=4t^5+5t^4+3t^3$.

* If $r\ge4$, all $r$ terms are at most $Q((3-2/r)y)$. At this argument $t>10$, so $Q(t)<5t^5$. For $r=4$ use $5(5/2)^5<2\cdot4^4$. For $r\ge5$ use $5\cdot3^5<2\cdot5^4\le2r^4$.
* If $r=3$ and $h>2$, then $y>4$ and $2y+1<(9/4)y$. We have $\Psi(y)\le Q(y)<6y^5$ and $Q(t)<5t^5$ for $t\ge8$. The competitor costs less than $\big(6+5(2^5+(9/4)^5)\big)y^5<2(3y)^5$.

This rules out the singleton in both cases, without assuming its individual optimum is $\Phi(x)$.

## The exchange that determines the order

Induct on $N$. We may assume $h\ne1$, there are at least three groups and at least one has two or more letters. The other cases were settled above. In particular $N\ge4$, so the first two choices both precede the final binary stage.

Suppose the first group chosen has size $i$ and violates the rule in the statement. Take a preferred group, of size $j$. It can be put first in an optimal order of the suffix. Indeed, when $y<1$, removing from a larger group leaves a smallest group still smallest or tied. When $y>1$, removing from a smaller group leaves a largest group still largest. This uses the induction hypothesis including all ties.

Any first choice already ruled out by the preceding cost comparison can be discarded. In the remaining cases its contribution is at least $\Phi(x_i)$, independently of the suffix. The best suffix can use the preferred group first at cost $\Phi(x_j-y)$, followed by the optimum on the remaining alphabet. Here $x_j=j-1+(N-j)y$ is measured before either choice. The subtraction accounts for one letter in another group disappearing. Conversely the reverse order can achieve contributions $\Phi(x_j)$ and $\Phi(x_i-y)$ followed by that same optimum, since the upper tables combine freely. The difference between the lower bound on the original order and this attainable cost is

$$\delta(x_i-y)-\delta(x_j-y),\qquad\delta(t)=\Phi(t+y)-\Phi(t).$$

The first argument exceeds the second by $(i-j)(1-y)>0$. Either $y\ge1/2$ or this difference exceeds $1/2$. The [increment comparison](../two-groups-16/Proof.md#an-inequality-for-exchanging-two-choices) makes the difference in costs strictly positive.

Every wrong choice is therefore excluded. All groups tied at the preferred size have equal optimum by symmetry. A preferred choice has exact price $\Phi(x_i)$ and allows any optimal suffix. For $h>1$ it has a partner unless all groups are singletons, and for $h<1$ the singleton estimate always holds. This proves both the formula and the characterization of all ties by induction.

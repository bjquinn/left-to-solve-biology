# Which letter should take priority when repeats are favored?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A rule picks one position in a window of 16 letters. It can see the first letter in a fixed priority list that occurs in the window, and every position of that letter. It may use a different table for each such letter, and may pick any position. When the window slides, the chosen absolute position must stay put or move right.

**Sort the letters by increasing weight.** This order minimizes the expected move rate in this family for every finite alphabet and every repeat factor $L\ge1$ in the following circular model. Three binary tables suffice, regardless of the size of the alphabet. The proof allows a rule to choose its order and use arbitrary forward decisions with the stated information.

## Model and formula

Give each letter a positive weight $p_i$. Give a word of length 17 weight equal to the product of its letter weights times $L$ for each equal adjacent pair, including the pair from the last letter to the first. The probability of the word is proportional to this weight. At $L=1$ the letters are independent. At larger $L$ the weights need not equal the marginal frequencies.

Let $Z$ be the sum of word weights. It is the trace of $W^{17}$ for $W_{ij}=p_j L^{[i=j]}$. Let $K=\sum_i(Lp_i)^{17}$, the weight of the constants. The baseline move probability from counting rotations is

$$B=\frac{K+2(Z-K)/17}{Z}.$$

Use the function from [Pricing neighboring letters](Prices.md),

$$\Phi(x)=\min\{x^7,x^6,4x^5+5x^4+3x^3\},\qquad F(p,s)=(Lp)^{17}\Phi\left(\frac{s}{p L^2}\right).$$

Number the letters in nondecreasing order of weight, and put $s_i=\sum_{j>i}p_j$. The minimum move probability in the priority family is

$$B+\frac{1}{Z}\sum_i F(p_i,s_i).$$

At letter $i$ mark its positions by zeros and the rest by ones. Use the binary table indicated in [the price table](Prices.md#model-and-answer) with $x=s_i/(p_iL^2)$. At the last letter the window is constant, so any fixed offset works.

For unrestricted rules a lower bound is $B+Z^{-1}\sum_{i<j} F(p_i,p_j)$. This follows from the two-letter theorem by counting the disjoint nonconstant classes on each pair. At $L=1$ these statements recover the [independent-letter results](../threshold-16/).

## Example with four equally weighted letters

Take each letter weight to be 1. Let $b$ count the letters after the current one. Here $Z=(L+3)^{17}+3(L-1)^{17}$. Each entry below identifies a table by the representative of its sole exceptional binary circle.

| Repeat factor | $b=3$ | $b=2$ | $b=1$ |
|---|---:|---:|---:|
| $1\le L\le\sqrt2$ | 18725 | 18725 | 21141 |
| $\sqrt2\le L\le\sqrt3$ | 18725 | 21141 | 21141 |
| $L\ge\sqrt3$ | 21141 | 21141 | 21141 |

At the thresholds either displayed choice works. For $b=1$ at $L=1$ both work as well. The exact unnormalized priority excess is

$$\sum_{b=1}^3\min(b^6 L^5,b^7 L^3).$$

At $L=1$ this gives the original 794 extra moves. At $L=2$ this gives 18,528 extra weighted moves, compared with 25,408 using only table 18725. Dividing the difference of 6,880 by $Z=762{,}939{,}453{,}128$ gives a reduction of about 0.009 moves per million shifts. This is a model calculation. No speed improvement on a data set has been established.

For fixed letter weights on any alphabet of at least two symbols, the **unrestricted** minimum excess probability is of order $L^{-14}$ as $L$ grows. Indeed, eventually every term of both bounds uses $x^7$ and scales as $L^3$. The normalization scales as $L^{17}$ because of the constants. The leading coefficients of the two bounds need not agree.

## How a layer reduces to two symbols

Take one letter of weight $p$ followed by a set $S$ of other letters, with weight sum $s$. Consider nonconstant circles in which this letter is the first present in priority order. Call it the anchor. Each nonconstant mask represents the fillings of its one-bits by letters of $S$.

For a binary table $T$, let $E_T(p,S)$ be the total excess of its nonconstant mask circles, pricing each extra move by the summed weight of all fillings of **one orientation** of its mask. Each filling represents a distinct circle because a nonconstant mask has period 17. Let $G(p,S)$ be the minimum of $E_T(p,S)$ over all forward binary tables. Set it to zero for empty $S$.

Every priority rule pays at least $G(p,S)$ on this layer. Only a unique anchor can disappear behind the hole. There is only one such binary circle. Choose the all-ones offset from a filling of this circle with the fewest moves. All other offsets on it are determined by the masks. This completes a forward binary table and charges no more than any actual filling. Every other nonconstant mask circle sees the anchor at every hole. Thus the sum of the layer minima is a lower bound, without needing a simultaneous choice of the hypothetical all-ones offsets.

Conversely, all three proposed tables have $T[32767]=0$ and $T[65534]=15$. On a circle with a unique zero the steps entering and leaving the all-ones window are forward and charged whatever offset replaces its entry. Consequently these tables can be combined independently over the layers.

Suppose the mask has $r$ ones in $j$ runs. The anchor contributes $p^{17-r}L^{17-r-j}$. Each run of length $h$ contributes the sum of products of its $h$ letter weights times the internal repeat factors. If every letter of $S$ has weight at least $m$, its first letter has total weight $s$ and each further letter has total weight at least $s+(L-1)m$, regardless of the preceding symbol. A lower bound on the full weight is

$$p^{17-r} L^{17-r-j} s^j \big(s+(L-1)m\big)^{r-j}. \tag{1}$$

This is an equality for isolated ones, meaning $r=j$. All extra moves of the three proposed tables are on masks with isolated ones. Thus $G(p,S)\le F(p,s)$ for every order. If the anchor is no heavier than each letter of $S$, take $m=p$. After dividing (1) by $(pL)^{17}$ we obtain $x^j z^{r-j}$ with

$$x=\frac{s}{pL^2},\qquad z=\frac{s+(L-1)p}{pL}\ge\max(1,x).$$

The [binary price theorem](Prices.md) gives $G(p,S)\ge F(p,s)$. Hence equality holds for all layers of the ascending order.

## Why no other order can cost less

Move a lightest letter leftward one step at a time. Each swap changes just two terms of the sum of $G$, because each term depends on the **set** of later letters. Divide all letter weights by that of the lightest letter. This scales all costs by the same factor. Denote this letter by $A$ with weight 1 and the letter just before it by $D$ with weight $t\ge1$. Let $C$ be the set after both, of total weight $c$. All letters of $C$ have weight at least 1.

We must prove

$$G(t,\{A\}\cup C)-G(t,C)\ \ge\ F(1,t+c)-F(1,c). \tag{2}$$

This is exactly the comparison of the two orders because both terms for $A$ attain the formula. Divide costs below by $L^{17}$ and write

$$u=1+c/L,\qquad X=(t+c)/L^2,\qquad Y=c/L^2.$$

The right side of (2) in these units is $\Phi(X)-\Phi(Y)$.

### Case 1. The preceding weight satisfies $t\le u$

Apply (1) with $p=t$, $s=1+c$, $m=1$. The two parameters after dividing by $(tL)^{17}$ are $(1+c)/(tL^2)$ and $u/t$. The second is at least one and at least the first. The binary theorem lower bounds the positive term of (2). Upper bound the subtracted term by $F(t,c)$. It suffices to show

$$t^{17}\left[\Phi\left(\frac{1+c}{tL^2}\right)-\Phi\left(\frac{c}{tL^2}\right)\right]\ge\Phi(X)-\Phi(Y).$$

The ratio $\Phi'(v)/v^6$ is nonincreasing on $v>0$ away from the two breakpoints, with downward jumps there. This follows directly from the three pieces. For $0<h<1$, the ratio of $(c+th)/L^2$ to $(c+h)/(tL^2)$ lies between $t$ and $t^2$. The derivative in $h$ of the right-hand increment is therefore at most $t^{13}\Phi'((c+h)/(tL^2))/L^2$. The derivative of the left increment is $t^{16}\Phi'((c+h)/(tL^2))/L^2$. Integrate from 0 to 1, splitting at the breakpoints.

### Case 2. The preceding weight satisfies $t>u$

For any fixed binary table the difference of its two costs on the left of (2) counts exactly the fillings that use $A$. A lower bound valid for every such difference also bounds the difference of the minima. Take a minimizer for the positive term, then use the same table for the subtracted term.

**If $X\le1/2$**, choose an exceptional circle of that table with $j\le7$ using the [alternating exclusion](Prices.md#check-the-calculation). Require every run of ones to be constant, with at least one run using $A$. Each run letter has weight at least one. Counting its weight once gives a lower bound. Including the repeat factors and dividing by $L^{17}$ yields at least

$$t^{17-r}\frac{(1+c)^j-c^j}{L^{2j}}
\ \ge\ \frac{(t+c)^j-c^j}{L^{2j}}=X^j-Y^j.$$

The inequality follows by expanding and using $17-r\ge j$. On $[0,1/2]$ one has $jv^{j-1}\ge7v^6$ for $1\le j\le7$. Integration gives $X^j-Y^j\ge X^7-Y^7$, as needed.

**If $X>1/2$**, require $A$ just at the first position of one fixed run on each mask. This retains a fraction $1/(1+c)$ of the lower estimate (1), since the remaining steps still have the same lower bound. Before taking this fraction, the normalized estimate is

$$t^{17-r}u^{r-j}\left(\frac{1+c}{L^2}\right)^j
=u^{17}\left(\frac{t(1+c)}{u^2L^2}\right)^j
\left(\frac{t}{u}\right)^{17-r-j}.$$

Interchange the binary names. The last exponent now counts adjacent ones. The two parameters are $t(1+c)/(u^2L^2)$ and $t/u$ with the second at least one and at least the first. Put $R=t(1+c)/(t+c)\ge1$. The binary theorem gives the lower bound

$$\frac{u^{17}\Phi(RX/u^2)}{1+c}
\ \ge\ \frac{(uR)^3}{1+c}\Phi(X).$$

For each monomial of degree $h$ in the three expressions defining $\Phi$, the multiplier before division is $u^{17-2h} R^h$. Both exponents are at least three.

It remains to check $(uR)^3\ge1+c$. If $u^3\ge1+c$ this holds. Otherwise $L>3$ by expansion of $(1+c/L)^3$. Also $c<L^2/4$, since $c\ge L^2/4$ would give $u\ge1+\sqrt c/2$ and $(1+\sqrt c/2)^3\ge1+c$. Now $X>1/2$ forces $t>L^2/4>\max(2,c)$. For $c\ge2$ this implies $R\ge(1+c)/2$ and $R^3\ge1+c$. For $0\le c\le2$ use $R\ge(1+c)/(1+c/2)$ and $(1+c)^2\ge(1+c/2)^3$. Thus the estimate even covers $\Phi(X)$.

This proves (2) in every case. Move a lightest letter to the front, then repeat on the remaining list. The three tables with the specified boundary offsets attain the sum of layer minima in ascending order, proving optimality in the stated family.

## Checks

[Python](priority.py) counts by masks and transitions. [JavaScript](priority.mjs) tracks the first and last concrete letters to include the closing edge. [Swap tests](swaps.py) use exact rational arithmetic on examples in every case. The inequalities above prove the ordering claim for real weights. The [binary results](Prices.md) specify the finite proofs on which it depends.

    python -I -B priority.py
    node priority.mjs
    python -I -B swaps.py

[Recorded output](checks.txt). This research supplement used extensive OpenAI Codex assistance. Independent review is pending.

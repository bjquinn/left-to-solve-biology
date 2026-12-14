# The exact cost of alternation in a circular binary string

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

Suppose each change of letter around a 17-bit circle gets a multiplier $h>0$. Repeats get weight one. A rule sees sixteen consecutive bits and picks one position. The selected position must stay fixed or move forward on every shift. Which rule minimizes the chance of moving?

**Three fixed tables suffice for all $h$.** When changes are more than about 2.124 times as heavily weighted as repeats, a new table wins. For instance, at $h=3$ it saves about **4.84 moves per million shifts** compared with the best of the [previous tables](../six-exceptions/Prices.md). This answers a case left open there. The previous theorem on its stated domain stands.

[New table](runs.bin) · [Selector and exact bounds](scores.py) · [Direct enumeration](direct.mjs) · [Reproduction log](checks.txt)

## The formula

Draw an oriented word of length 17 with probability proportional to the product of its edge weights, **including the edge from the last bit back to the first**. Compare the selected positions in its first and last sixteen bits. The closing edge matters. This distribution differs from a linear sample of a Markov chain.

Put $x=h^2$. A circle with $j$ runs of ones also has $j$ runs of zeros if it is nonconstant, so each orientation has weight $x^j$. Define

$$Z=(1+h)^{17}+(1-h)^{17},\quad R(x)=2x^5+10x^4+6x^3.$$

Let $\tau$ be the unique positive root of $\tau^3=2\tau^2+10\tau+6$. Its value is about 4.511405. The minimum move probability over **all deterministic forward rules** is

$$\frac{2+2(Z-2)/17+\min\{x^7,x^6,R(x)\}}{Z}.$$

The sum of the word weights is the trace of the seventeenth power of the matrix with diagonal entries 1 and off-diagonal entries $h$. Its eigenvalues are $1+h$ and $1-h$, giving $Z$. Every nonconstant rotation class has 17 orientations because 17 is prime. It costs at least two moves, as explained below. The constants cost one each. This gives the first two terms of the numerator. The last term is the **weighted excess**, the weighted sum of all moves above those minimum counts.

| Change multiplier | One optimal table | Weighted excess |
|---|---|---|
| $0<h\le1$ | [21141](../six-exceptions/21141.bin) | $x^7$ |
| $1\le h\le\sqrt{\tau}$ | [18725](../six-exceptions/18725.bin) | $x^6$ |
| $h\ge\sqrt{\tau}$ | [New table](runs.bin) | $R(x)$ |

Either displayed choice works at a tie. The entries are zero-based offsets indexed by the 16-bit window with the oldest bit most significant. At $h=3$ the four tables in the direct check have the following scores.

| Table | Weighted excess |
|---|---:|
| 21141 | 4,782,969 |
| 18725 | 531,441 |
| [Earlier large-bias table](../threshold-16/offsets.bin) | 271,188 |
| New table | **188,082** |

The baseline is 2,021,145,662 and $Z=17{,}179{,}738{,}112$. The saving is $83{,}106/Z$ in probability. It cuts this excess by about 30.65%. Most moves are in the baseline, so the saving in the full rate is small. No speedup on real data is claimed.

As $h$ grows the minimum excess **probability** is asymptotic to $1/(17h^6)$. Indeed $Z$ has leading term $34h^{16}$ and the new numerator for the excess has leading term $2h^{10}$. The previous large-bias table has twice that leading coefficient.

## Proof by run counts

For a binary table $T$ the advance at the shift from window $u$ to $v$ is $1+T[v]-T[u]$. It must be nonnegative. Over a full turn the advances sum to 17, and none exceeds 16. There are at least two positive advances. They visit exactly as many distinct positions as there are moves because the partial sums between the first and final visit to the starting position are strictly between 0 and 17 at the intervening moves.

Let $E_j$ count all extra moves on nonconstant circles with $j$ runs of ones. The excess is $\sum_{j=1}^8 E_j x^j$. [Two direct checks](#reproduction) verify the upper bounds by exhibiting tables with these costs. For $0<x\le1$ the [alternating exclusion](../six-exceptions/Prices.md#check-the-calculation) proves that at least one extra move is on a circle with $j\le7$. This gives $x^7$ as a lower bound. Now suppose $x\ge1$. If any circle with at least six runs has an extra move, the total excess is at least $x^6$.

Assume henceforth that $E_6=E_7=E_8=0$. The following six rows give **impossible** simultaneous upper bounds. A dash leaves the count unrestricted.

| Case | $E_5$ at most | $E_4$ at most | $E_3$ at most | Data |
|---|---:|---:|---:|---|
| 1 | 1 | – | – | [Mask](1-used.gz) · [Proof](1-proof.gz) |
| 2-9 | 2 | 9 | – | [Mask](2-9-used.gz) · [Proof](2-9-proof.gz) |
| 2-10-5 | 2 | 10 | 5 | [Mask](2-10-5-used.gz) · [Proof](2-10-5-proof.gz) |
| 2-11-1 | 2 | 11 | 1 | [Mask](2-11-1-used.gz) · [Proof](2-11-1-proof.gz) |
| 3-7 | 3 | 7 | – | [Mask](3-7-used.gz) · [Proof](3-7-proof.gz) |
| 4-4 | 4 | 4 | – | [Mask](4-4-used.gz) · [Proof](4-4-proof.gz) |

Thus $E_5$ is at least two. The rest of the proof uses only this table. For $x\ge\tau$ compare each surviving possibility with $R(x)$. The last column subtracts $R(x)$ from the displayed bound and divides by $x^3$.

| Possibility | Lower bound on excess | Difference divided by $x^3$ |
|---|---|---|
| $E_5=2$, $E_4=10$ | $2x^5+10x^4+6x^3$ | $0$ |
| $E_5=2$, $E_4=11$ | $2x^5+11x^4+2x^3$ | $x-4$ |
| $E_5=2$, $E_4\ge12$ | $2x^5+12x^4$ | $2x-6$ |
| $E_5=3$ | $3x^5+8x^4$ | $x^2-2x-6$ |
| $E_5=4$ | $4x^5+5x^4$ | $2x^2-5x-6$ |
| $E_5\ge5$ | $5x^5$ | $3x^2-10x-6$ |

Each entry in the last column is nonnegative for $x\ge 9/2$. The function $R(x)/x^6=2/x+10/x^2+6/x^3$ decreases strictly from infinity to zero, and exceeds one at $9/2$. Hence $\tau>9/2$ and all the comparisons hold at and above $\tau$.

For $1\le x\le\tau$, divide each lower bound by $x^6$. Each ratio decreases as $x$ increases, so it is at least its value at $\tau$, which is at least one by the comparison just made. This completes the proof of the minimum. In particular, the coefficients 2, 10 and 6 in the new table are jointly attainable. A rule with no extras above five runs must pay at least two at five runs. Paying just those two requires at least ten at four runs. Meeting both counts requires at least six at three runs.

## Unequal edge weights

Use the [earlier notation](../six-exceptions/Prices.md). Give 00, 01, 10 and 11 positive weights $a,b,c,d$ and exchange the names of the letters if necessary so $a\le d$. Put $x=bc/a^2$ and $z=d/a$. A circle with $j$ runs of ones and $\ell$ edges of type 11 has weight per rotation $a^{17}x^jz^\ell$. Divide the weighted excess by $a^{17}$, and call its minimum $D(x,z)$.

**For every $z\ge1$ and $0<x\le\tau$, the exact answer is $\min(x^7,x^6)$.** Also, for $z=1$ the formula in the first section holds for every $x$, even if $b\ne c$. Indeed, multiplying every term by $z^\ell$ can only increase the cost relative to $z=1$. The tables for $x\le\tau$ pay only on circles with $\ell=0$.

For $x>\tau$ the following bounds hold.

$$R(x)\ \le\ D(x,z)\ \le\ \min\{x^6,4x^5+5x^4+3x^3,U(x,z)\},$$

$$U(x,z)=2x^5+(6+z+z^2+z^3+z^4)x^4+(4+z^6+z^7)x^3.$$

The last polynomial is the cost of [the new table](runs.bin). It follows by enumerating the extra moves by both counts. The earlier [threshold comparison](../six-exceptions/Prices.md#why-it-works) gives the exact answer when $x\le z$. For fixed $z$, the new lower and upper bounds agree to leading order as $x$ tends to infinity. In fact $D(x,z)/(2x^5)$ tends to one even for $z=o(x^{1/4})$, by dividing the two bounds by $2x^5$. A [later supplement](../unequal-16/) gives additional exact regions, including $x\le z^2$, and a uniform estimate for large $x$. It also extends the [priority formula](../unequal-16/Priority.md) below to every $h>0$. The exact answer at some finite inputs with $1<z<x$ remains open.

For the probability, take $Z$ to be the trace of the seventeenth power of the edge weight matrix and $K=a^{17}+d^{17}$. Add $a^{17}D(x,z)$ to $K+2(Z-K)/17$ and divide by $Z$.

## A consequence for four letters

Give every equal pair weight one and every change weight $h\ge1$. On $q\ge2$ equally weighted letters the total mass is

$$Z_q=(1+(q-1)h)^{17}+(q-1)(1-h)^{17}.$$

For an unrestricted rule, restricting to every pair gives a lower bound of

$$\binom q2 \min\{h^{14},h^{12},R(h^2)\}$$

on the unnormalized excess. Nonconstant circles on distinct pairs are disjoint.

For the [priority family](../six-exceptions/Priority.md), a rule sees the first letter present in a fixed order and its positions. If $(q-1)h^2\le\tau$ the **exact priority excess** is

$$h^{12}\sum_{m=1}^{q-1} m^6.$$

Here is the reduction. At a letter with $m$ later letters in the order, mark that letter by 0 and all later letters by 1. For each run of ones the first position has $m$ choices. Each additional position has total weight $1+(m-1)h$ and entering and leaving the run contributes a factor $h^2$. Thus summing over fillings gives exactly $x^jz^\ell$ with $x=mh^2$ and $z=1+(m-1)h$. As in the [layer argument](../six-exceptions/Priority.md#how-a-layer-reduces-to-two-symbols), the window that hides the sole zero can use the offset of a cheapest filling. This gives a binary lower bound for the layer. Here $1\le x\le\tau$, so that bound is $x^6$. Table 18725 attains it and its entries at 32767 and 65534 are 0 and 15. These boundary entries let all layers be joined. Every order gives the same sum by symmetry.

In particular for four letters this covers $1\le h\le\sqrt{\tau/3}$, approximately 1 through 1.2263. The minimum priority probability is

$$\frac{4+2(Z_4-4)/17+794h^{12}}{Z_4}.$$

At $h=1$ this recovers the previous priority optimum. The gap of 788 moves for unrestricted uniform four-letter rules remains open.

## What the six proofs establish

The finite claims are contradictions for constraints on binary sampling rules. This uses the [counter construction for frequency bounds](../threshold-16/README.md#2-four-finite-exclusions), grouping circles by **runs** in place of the total number of ones. Here is enough detail to reconstruct the reduction.

1. For each 16-bit window $u$ introduce nested flags $X(u,i)$ for $T[u]\ge i$, $1\le i\le15$. On each shift from $u$ to $v$ impose $X(u,i)\Rightarrow X(v,i-1)$ for $2\le i\le15$. These are exactly the forward inequalities. The constant self-loops satisfy them automatically.
2. On each nonconstant circle the visible window at a hole consists of the other sixteen positions. At hole $h$ it begins immediately after $h$. Selecting offset $i$ visits position $h+1+i$ modulo 17. For each position $p$ introduce a flag indicating a visit. The two threshold tests defining the offset force the flag of the chosen position. Endpoint offsets need only one test.
3. When exactly two positions are visited, hiding either forces the choice of the other. Thus, for distinct $h,p$, the two visit flags imply that the offset at hole $h$ selects $p$. Use these implications on every circle with at least six runs. For a group with a budget, disable them on a circle when its first overflow flag is true. Below the last group being tested retain only the forward inequalities and threshold nesting.
4. For a group with cap $c$, count visited positions on each circle in order. Create flags for reaching each of 1 through $c+2$ after each of the first 16 positions. A visited position forces the first flag. Reached counts carry forward and a visit increases a reached count by one. Forbid a visit after reaching $c+2$. At the last position keep just the $c$ overflow flags for reaching 3 through $c+2$. If the circle has $d$ extra moves it forces at least its first $d$ overflow flags. Impose one more prefix counter of capacity $c$ across all these flags in the group.

Any rule within the indicated budgets would satisfy the constraints by taking actual offsets, visited positions and counts. This direction is sufficient. Only a subset of the clauses is needed for a contradiction. The mask has a byte per generated clause and selects that subset. For each proof line negate its literals temporarily, then propagate forced literals until a conflict is obtained. This justifies adding the line as a deduction. A conflict with no assumptions left refutes the original claim. No search result is trusted without the replay.

## Reproduction

Run these commands in this directory after obtaining the research archive or checking out the research branch. The score checks need the earlier table files in the neighboring directories. Python 3.10 or newer with assertions enabled and Node.js with built-in modules suffice.

    python -I -B scores.py
    node direct.mjs
    node four.mjs

[Python](scores.py) checks every rotation class and evaluates rational bounds. [JavaScript](direct.mjs) sums the weights of 131,072 strings directly on nine test cases, including an exchange of the letter names. The [four-letter check](four.mjs) tracks both endpoints of each partial filling so it can weight the closing edge. It evaluates the priority construction at $h=1$, $6/5$ and $613/500$.

For a 16-bit window index u, use the following from Python in this directory.

    from scores import bounds, selector
    result = bounds(1, 3, 3, 1)
    assert result.lower == result.upper
    choose = selector(1, 3, 3, 1)
    offset = choose(12345)

The arguments are the four edge weights. Use integers or exact fractions. If the bounds differ, the selected rule achieves the reported upper bound.

Replay each of the six finite exclusions with [Node.js](replay.mjs) or [Python](verify.py).

    node replay.mjs 1
    node replay.mjs 2-9
    node replay.mjs 2-10-5
    node replay.mjs 2-11-1
    node replay.mjs 3-7
    node replay.mjs 4-4

For example, the Python alternative for the third case is `python -I -B verify.py 2-10-5`. For the optional faster check install `python-sat==1.9.dev27` in a virtual environment and append `--native`. The [recorded replays](checks.txt) use Node.js and Python with MiniSat 2.2 propagation. The readers regenerate clauses separately using strings and integers. The $x\le1$ proof remains in the [previous supplement](../six-exceptions/Prices.md#check-the-calculation).

This supplement is separate from draft 5.2. Glucose found the certificates. OpenAI Codex assisted extensively with the mathematics, search, implementations, tests and writing. Checks are local. Independent review is pending.

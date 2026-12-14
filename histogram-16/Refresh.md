# What does counting adjacent repeats tell us?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

Two strings can have the same letter counts and all the same positions of A and B, yet require different choices for the lowest expected move rate.

| Word | Adjacent equal pairs | Required offset |
|---|---:|---:|
| AAAABBBBCCCCDDDD | 12 | 3 |
| AAAABBBBCDCDCDCD | 6 | 0 |

This example uses two possible sources. Choose one with equal probability **once per string**, then let each symbol repeat with probability either $1/5$ or $4/5$, according to the source. Start uniformly on four letters. When changing, pick one of the three other letters uniformly. The rule sees the window, without being told which source produced it.

**Scope.** Throughout we optimize within the [family of changes](Switches.md) to the [width-16 table](../binary-optimum/). For every concrete word its chosen offset, if used as the only change, must preserve forwardness and the uniform score. Combined choices must still be forward everywhere. All optimality and necessity claims below refer to this family with a fixed letter order. The unrestricted optimum remains open.

## A common rule for unequal frequencies

Use any finite ordered alphabet with at least two symbols. Write $\pi$ for a probability distribution on it. Start in $\pi$ and use the transition probabilities

$$P_{xy}=\rho[x=y]+(1-\rho)\pi_y.$$

Allow any real $\rho$ for which the entries are nonnegative. For $0\le\rho\le1$ this means copying the current letter with probability $\rho$ and drawing afresh from $\pi$ otherwise. Negative values discourage repeats. The chain is stationary and reversible since $\pi_xP_{xy}=\pi_yP_{yx}$.

**Claim.** Use the [same nine masks](Repeat.md) for every such distribution. If $\rho<0$, switch masks 23, 31, 191, 343, 351, 1367, 4095 and 5461 to offset 0. If $\rho>0$, switch mask 5463 to 12. At zero keep the reference. These choices minimize the expected move rate. Here each zero bit marks an occurrence of the minimum, with the first symbol at the most significant bit.

**Why the finite tests suffice.** Let $b$ count the symbols above the minimum. For $b\ge1$, the forward comparisons for a single replacement are independent of $b$. Outside symbols below the minimum always force a move. For a nonconstant mask away from the two unique-minimum boundary cases in [the classification](Switches.md), the uniform cost difference is $c_0+b c_1$. Each $c_i$ is in $\{-1,0,1\}$, since increasing the offset can only add incoming charges and remove outgoing ones, with the signs reversed for a decrease. The same argument holds for constants with the loop counted separately. The checks at $b=1,2$ give nonnegative costs and identical sets of ties. Thus $c_1$ cannot be negative, and no new ties or improvements occur at larger $b$. The boundary and greatest-constant arguments hold for every alphabet. The binary interaction tests are unchanged.

For a changeable nonconstant word $U$, let $d_0,d_1$ denote the incoming charge differences for outside letters equal to or greater than its minimum. The outgoing differences are their negatives. Given the window, the preceding and following symbols use the transition law from the first and last symbols, respectively. The terms involving $\pi$ cancel. With $f,e$ the first and last mask bits, the cost of changing this word alone is

$$\Pr(U)\rho(d_f-d_e).$$

For zero-probability words the cost is zero. The constants also give zero by reversibility. The [nine entries](Repeat.md) are exactly those with nonzero $d_f-d_e$. A check of both successors of each mask shows that **no pair in the entire set of nine can be consecutive**. This strengthens the separate checks for each sign. Since every legal interaction correction is nonnegative, taking every negative change together attains the minimum.

For a selected mask with $k$ ones in $j$ runs and minimum $m$, set $a=\pi_m$, $b'=\sum_{y>m}\pi_y$, $x=(1-\rho)a$, $y=(1-\rho)b'$. Its probability with this minimum is

$$a(\rho+x)^{16-k-j}y^j x^{j-1}(\rho+y)^{k-j}.$$

Indeed, each step within the larger-letter group stays there with probability $\rho+y$, irrespective of its current symbol. All nine masks begin with zero and end with one. The other factors count the initial minimum, repeated minima, entries to larger letters and returns to the minimum. Sum over selected masks and minima with at least one larger symbol, then multiply by $|\rho|$ for the reduction. A zero exponent means a factor of one.

## When the source is unknown

The same rule works for any mixture whose components all have the same sign of $\rho$. More generally, let component $i$ have weight $w_i$ and window probability $P_i(U)$. The single-change cost is

$$(d_f-d_e)\sum_i w_i\rho_i P_i(U).$$

The formula follows by linearity. Even with mixed signs the negative changes never interfere, because they use only the nine masks. A strictly negative change is therefore forced in every optimum, and a strictly positive one is excluded. This conclusion holds even when the rule can distinguish all concrete words.

For symmetric four-letter chains, if $s$ counts the equal adjacent pairs among the fifteen steps of $U$, then $P_i(U)=p_i^s h_i^{15-s}/4$, where $h_i=(1-p_i)/3$ and $\rho_i=p_i-h_i$. The mask and the single statistic $s$ suffice for an optimum. For the two sources at the start, the sum above becomes

$$\frac{11\cdot 4^s-4^{15-s}}{120\cdot 5^s\cdot 15^{15-s}}.$$

It is negative through $s=6$ and positive from $s=7$. Both displayed words have mask 4095 with $d_f-d_e=1$, old offset 3 and alternate offset 0. This proves the two forced choices.

### Even two designated letters can miss the difference

Suppose the rule sees all counts and all positions of any two designated letters, fixed for that count vector. All witnesses have four copies of each letter.

* If the pair includes A, rename the other three letters in the opening example to place the other designated letter in the B positions. The same two offsets are forced.
* Otherwise, call the two designated letters X and Y, and call the remaining non-A letter Z. Compare four copies each of A, Z, X, Y in that order with four copies each of Z, A, X, Y. The first word again requires 3. The second has mask 61695 with reference 4 and no alternative.

Thus none of the six pairs suffices, even if chosen after seeing the counts. This is a strict separation for the two-source example within the stated family.

## How big is the difference?

| Available information | Best reduction from the reference per million shifts |
|---|---:|
| Minimum letter and its positions | 0.038907871 |
| Minimum positions and the number of adjacent repeats | 1.101122597 |
| Entire window | 1.101122597 |

For the first row, add the single-change costs over all fillings of a mask at a fixed minimum before taking the negative part. For the last row take the negative part first. The nine masks do not interact, so both bounds are attained. The middle row attains the last by the formula. The absolute differences are small and refer only to this mathematical model.

[Python](refresh.py) checks all six witnesses, computes the two exact rational gains by counting prefixes and verifies the unequal-frequency formula on two, four and six letters. [JavaScript](refresh.mjs) enumerates all 552,788 concrete four-letter words on the nine masks and computes the costs from incoming and outgoing comparisons with integer arithmetic.

    python -I -B refresh.py
    node refresh.mjs

[Recorded output](checks.txt) · [Repeat model](Repeat.md). Developed with extensive OpenAI Codex assistance. Independent review is pending.

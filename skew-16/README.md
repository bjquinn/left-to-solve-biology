# The cost of forward sampling when one letter dominates

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · Research supplement to [Draft 4](../Forward-Sampling.pdf) · Independent review pending

[Proof checker](obstruction.py) · [Second replay](audit.py) · [New table](offsets.bin) · [Selector and counts](measure.py) · [Direct count](direct.mjs) · [Local results](checks.txt)

**Question.** Pick one letter from each window of sixteen. As the window slides one position, the chosen absolute position must stay put or move forward. What happens to the minimum probability of a move when a single letter becomes overwhelmingly frequent?

**Result.** For independent letters with one probability H tending to one, the minimum excess above the weighted necklace bound is asymptotic to **four times the sum of the twelfth powers of the remaining probabilities**. This covers all forward rules on a fixed finite alphabet. We allow the rule to depend on the distribution. The construction uses only two 64 KiB tables. The proof combines a binary impossibility certificate with a matching leading term from one of the tables.

This is a result for a probability model. For instance, give one letter probability 0.7 and each of three others probability 0.1. Our two-table rule saves about 40.13% of the excess of the earlier construction. The actual decrease in the probability of a move is only 0.00000000000365718, about one fewer move per 273 billion shifts. These calculations provide no evidence of faster searches on real DNA. For equally likely DNA letters the rule keeps the old table, and the [unrestricted gap of 788](../binary-optimum/) is unchanged.

## 1. The weighted problem

Use the forward sampling model of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) at (w,k) = (16,1). Suppose the letters are independent and identically distributed with positive probabilities $p_i$. Zero-probability letters can be removed from the model. Write $d_*$ for the minimum probability of a move. Put

$$L=\sum_i p_i^{17}+\frac{2}{17}\left(1-\sum_i p_i^{17}\right),\qquad E_*=d_*-L.$$

To see the bound, group the length-17 words under rotation. A constant costs one charge. On each nonconstant circle all 17 rotations are different since 17 is prime. With successive offsets $u,v$ the absolute advance is $1+v-u$, between 0 and 16. The 17 advances sum to 17, so at least two must be positive. All rotations have the same probability. Each charge beyond two thus adds the probability of **one** rotation to the excess.

For positive numbers $a\le b$ define

$$B(a,b)=\min(a^{11}b^6,4a^{12}b^5),\qquad P(a,b)=a^{11}b^6,$$
$$Q(a,b)=a^{16}b+3a^{15}b^2+12a^{14}b^3+7a^{13}b^4+4a^{12}b^5.$$

List the probabilities in ascending order and write $s_i=\sum_{j>i}p_j$. We prove the finite bounds

$$\boxed{\sum_{i<j} B(p_i,p_j)\ \le\ E_*\ \le\ \sum_{i<q}\min(P(p_i,s_i),Q(p_i,s_i))}$$

with indices starting at 1. The upper bound is a construction. We claim no optimality for the chosen order at an arbitrary fixed distribution.

## 2. A binary obstruction with a count of moves

**Finite lemma.** Mark the more frequent of two letters by 1. For every binary forward rule, either some nonconstant circle with six or more ones costs extra, or the circles with exactly five ones have at least four extra moves **in total**. Two circles can supply all four. The distinction between the number of exceptional circles and the number of moves matters here.

**Reduction.** For a window $u$ use nested threshold variables for $f(u)\ge j$, $1\le j\le15$. For each transition from $u$ to $v$ impose $f(u)\ge j\Rightarrow f(v)\ge j-1$ for $2\le j\le15$. For a circle with at least five ones, use 17 indicators for which absolute positions are ever selected. Index an indicator by the binary rotation beginning at that position. Each exact choice at a hole forces the corresponding indicator.

On a nonconstant circle the number of selected positions equals the number of positive advances. Indeed, the positive advances form one turn of length 17 with all intermediate partial sums strictly between 0 and 17. No position can be revisited after leaving it until the turn is complete. With exactly two selected positions, if the hidden letter is at one of them then the choice must be the other. Impose these implications on all circles with at least six ones. On a five-one circle, let a flag for three or more positions disable the implications. This is the [two-target formulation](../counterexample-16-1/) with an explicit budget.

There are $\binom{17}{5}/17=364$ circles with five ones. On each one, count selected indicators in rotation order. The first sixteen prefixes each have five threshold variables. A selected indicator forces the first threshold. Carry each threshold forward and, when a selected indicator arrives, also force the next threshold. Forbid overflow past five. The final update only needs to record reaching three, four and five positions, with the same overflow check. These three flags represent one extra move each. A second prefix counter allows at most three true flags across all 364 circles.

If the lemma were false, assign the actual thresholds, actual selected positions and exact prefix counts. No circle counted by the local counters would need more than five positions. The true flags would total at most three. This witnesses every required clause, including those around the hidden position. Only this direction is needed.

**Finite contradiction.** The formula has 1,147,598 variables and 8,704,516 clauses. The [retention mask](used.gz) keeps 233,335 clauses. Removing clauses cannot invalidate a satisfying assignment. For each addition in the [proof](proof.gz), assume its literals false and propagate forced literals until a contradiction. The two replay programs agree on an unconditional contradiction at deduction 7,669. The trace also contains a final empty clause at line 7,670. The replay uses no prescribed endpoint values and no assumptions on the number of moves for circles below weight five.

**Consequence.** For two letter masses $a\le b$, a circle with $r$ ones contributes $a^{17-r}b^r$ per excess charge. The lemma forces at least $B(a,b)$ excess. For a larger alphabet, restrict the rule in turn to every pair. The nonconstant circles on different pairs are disjoint. The other circles have nonnegative excess, proving the lower bound in Section 1. The masses are left unnormalized when considering one pair.

## 3. Two tables and one rule

The tables map a sixteen-bit mask to an offset in 0 through 15. The first visible bit is most significant. The following are the total extra moves, grouped by the number of ones in the circle.

| Table | 1 | 2 | 3 | 4 | 5 | 6 | 7 to 16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Earlier](../binary-optimum/offsets.bin) | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| [New](offsets.bin) | 1 | 3 | 12 | 7 | 4 | 0 | 0 |

[measure.py](measure.py) checks every rotation class. On the new table the weight-five exceptions have least rotations encoded by the integers 4681 and 9289. They cost five and three moves respectively, hence three plus one extra. [direct.mjs](direct.mjs) checks all 131,072 binary transitions separately and subtracts the baseline by weight. Both tables are forward and both return 0 and 15 at indices 32767 and 65534 respectively.

**Use on any alphabet.** For each letter rank $i$ choose the earlier table if $P(p_i,s_i)\le Q(p_i,s_i)$ and the new table otherwise. Use the earlier table at the last rank. In the visible window find its least rank $i$. Mark that letter's occurrences by zero, all others by one. Return the chosen table entry. The function `choose(word, masses)` in [measure.py](measure.py) takes integer labels in increasing order of probability and their unnormalized integer masses.

On a nonconstant circle where the least letter appears at least twice, every window sees it and every comparison agrees with the corresponding binary table. With just one copy, the windows before and after it disappears have offsets 0 and 15 by the endpoint checks. Whatever offset $x$ the intervening window gives, both advances $1+x$ and $16-x$ are positive. The charge count and forwardness therefore still agree with the binary calculation.

Each nonconstant circle has a unique least present rank $i$. Summing one oriented mask's probability over all its fillings gives $p_i^{17-r}s_i^r$. Reading off the two rows yields the polynomials P and Q and proves the upper bound. The construction draws on the minimum-mask method of [sobrien032](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/46).

## 4. A sharp limit for unrestricted rules

Let $H=p_q$, $e=1-H$ and $S=\sum_{i<q}p_i^{12}$. Assume $H\ge4e$ and $e>0$. The pair bound against the last letter alone gives $E_*\ge4H^5 S$. In the upper bound use Q on every layer. Since $s_i\le1$ and $p_i\le e$ for $i<q$, we have

$$4H^5\ \le\ E_*/S\ \le\ 4+7e+12e^2+3e^3+e^4.$$

Both ends tend to 4 as $H$ tends to 1. No condition on the relative sizes of the rare probabilities is needed. The hybrid rule has the same leading term. The statement concerns the excess above L. The density itself tends to one, because constant strings dominate.

| Integer masses | Pair lower bound | Earlier excess | Hybrid excess | Common denominator |
|---|---:|---:|---:|---:|
| 1, 1, 1, 1 | 6 | 794 | 794 | $4^{17}$ |
| 1, 1, 1, 7 | 201,687 | 911,234 | 545,516 | $10^{17}$ |
| 1, 1, 1, 97 | 103,048,083,087 | 2,660,294,535,194 | 110,517,551,486 | $100^{17}$ |
| 1, 99 | 38,039,601,996 | 941,480,149,401 | 38,723,692,293 | $100^{17}$ |

## 5. Uniform alphabets with a priority order

Here restrict the rule to seeing only the first present letter in a fixed order and all its positions. It may use different tables for different letters. Count excess charges out of $q^{17}$ possible inputs. Write $b$ for the number of later letters.

In a layer with $b\ge1$, the rule defines a binary table except at the all-ones mask. Choose the missing entry from the actual fillings of the unique-zero circle to minimize its cost. The two adjacent comparisons then come from a genuine forward run and all other comparisons are fixed. The constant binary comparison is forward too. The completed table is forward and gives a lower bound on this layer's cost, as in the [earlier argument](../binary-optimum/). The finite lemma therefore gives the lower bound below on the priority family's optimal excess $E_{\rm pr}$ in counts.

$$\sum_{b=1}^{q-1}\min(b^6,4b^5)\ \le\ E_{\rm pr}\ \le\ \sum_{b=1}^{q-1}\min(b^6,4b^5+7b^4+12b^3+3b^2+b).$$

The sums are both asymptotic to $2q^6/3$ as $q$ grows, by summing the leading fifth powers. The previous construction had excess asymptotic to $q^7/7$. The new table saves moves whenever $b\ge6$. Divide its cost by $b^6$ to get a decreasing function of b, less than one at 6 and greater than one at 5. Thus the hybrid strictly improves the earlier count for every uniform alphabet of at least seven letters.

| Alphabet size | Priority lower bound | Hybrid excess | Earlier excess |
|---|---:|---:|---:|
| 4 | 794 | 794 | 794 |
| 6 | 17,390 | 20,515 | 20,515 |
| 7 | 48,494 | 63,397 | 67,171 |
| 20 | 36,532,890 | 40,905,744 | 152,455,810 |
| 256 | 185,458,119,474,890 | 186,995,243,655,290 | 10,153,754,270,080,640 |

This section's lower bound requires the priority restriction. In particular the unrestricted four-letter lower bound is six excess charges. The unrestricted optimum at a fixed nondegenerate distribution is generally unresolved here.

## 6. Reproduce the calculations

From the root of the research archive, with Python 3.12 and assertions enabled, use the first two commands. The other two checks use Node.js and an optional Python environment with `python-sat==1.9.dev27` respectively.

    python -I -B skew-16/obstruction.py
    python -I -B skew-16/measure.py
    node skew-16/direct.mjs
    python -I -B skew-16/audit.py

The first checker needs only the standard library. The second also reads the neighboring earlier table. The alternate proof replay uses strings to rebuild all the clauses and MiniSat for propagation. The verification reads the published table directly. Discovery used Glucose, proof trimming, bounded searches with selected masks fixed and local changes to reduce lower-weight costs. The lower-order coefficients of Q are achieved values without an optimality claim. The separate [weighted supplement](../weighted-16/) remains valid in its stated range.

Prepared using OpenAI Codex (GPT-6) for reasoning, searches, code, checking and drafting. Both implementations are author checks. No external verification, publication priority or formal settlement is claimed.

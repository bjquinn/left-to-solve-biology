# Exact sampling at (15,16) and what happens when letters repeat

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research note · 13 December 2026. The result has been published for independent review. It has no maintainer verdict yet.

## What changed

The [standalone certificate](../evidence-15-16/) supplies a rule for selecting one of fifteen overlapping 16-letter samples. It makes **446,292,195,331,682,704 moves** over all 4³¹ DNA contexts, attaining the [Kille et al. bound](https://doi.org/10.1093/bioinformatics/btae736). This resolves the 31 exceptional binary circles in our [earlier calculation](../length-31/). The new table also changes choices on some circles that already had the correct cost. The [public review branch](https://github.com/bjquinn/left-to-solve-biology/tree/9cd97bf5ecad5838eeabe361ffec2ee609e02096/evidence/minimizer-density-lower-bound-dna/bjquinn-8) is candidate #6841 on [Left to Solve](https://lefttosolve.com/biology/p/minimizer-density-lower-bound-dna). Review of the equivalence-class enumeration is pending. We keep the [width-16 counterexample](../counterexample-16-1/) separate.

The earlier table was a starting point. We reopened the choices at windows with tied two-letter tokens preceded by two singletons. There were 218,166 candidate masks in this part of the search. Each mask belongs to two circles, one per closing bit. We started with the bad circles and imposed their direction and move-count constraints. We kept choices on the boundary fixed until a conflict required opening more circles. The final repair changed 17,000 mask offsets in this stage. Those edits touch 14,015 binary circles. The [table comparison](delta.py) enumerates all differing leaves and checks each affected circle before and after the change. See [the counts](delta.txt). Verification only needs the resulting table.

## Check the result

Run from this directory with Python 3.12 and Node.js. Both use only built-in modules. The Node.js program needs room for a 1 GiB buffer.

    python -I -B ../evidence-15-16/run.py
    node direct.mjs
    python -I -B markov.py
    python -I -B repeated.py
    python -I -B delta.py

The first program reads its own embedded witness as a tree and counts transitions by the number of one-bits. [The second](direct.mjs) reads the data as text, expands all 1,073,741,824 offsets, and enumerates the least rotations of all 69,273,666 nonconstant binary circles of length 31. Every advance is nonnegative and every circle costs exactly three. Two constant masks contribute one move each. The analysis programs read the same witness. Compare the [standalone log](python.txt), [circle traversal](node.txt), [correlated counts](markov.txt) and [repetition analysis](repeated.txt).

## All alphabets and unequal frequencies

The proof of the two endpoint checks in the certificate applies to **any finite ordered alphabet**. A nonconstant full word always gives a nonconstant minimum mask. Each of its 31 rotations has the same charge as the corresponding rotation of that mask. Thus the sampler is optimal separately on every rotation class. For an alphabet other than DNA use the same mask rule and the function `offset` in the certificate. The convenience wrapper `f` checks for A, C, G, T.

Consequently it minimizes expected moves for **every distribution on length-31 words invariant under cyclic rotation**. The probability is constant on each orbit, so we can minimize each orbit's contribution separately. If C is the probability that all 31 symbols agree, the answer is

$$
d_{\min}=C+\frac{3}{31}(1-C).
$$

For independent letters drawn from the same distribution with frequencies $p_i$, we have $C=\sum_i p_i^{31}$. This includes nonuniform frequencies and arbitrary alphabet sizes. Independence alone with position-dependent frequencies would not justify rotation invariance.

## A correlated source

Now take four symbols, start uniformly and repeat the previous symbol with probability p. Otherwise choose uniformly among the other three. Let $H_s$ count the length-31 words on which the selector moves and exactly s of the 30 adjacent pairs agree. The exact rate of this particular rule is

$$
D(p)=\frac14\sum_{s=0}^{30}H_s p^s\left(\frac{1-p}{3}\right)^{30-s}.
$$

The full vector appears in both [node.txt](node.txt) and [markov.txt](markov.txt). Two calculations agree coefficient by coefficient.

* In [markov.py](markov.py), fix a minimum with b larger letters. Traverse the prefix and suffix trees together, reading the word backwards. Give each equal adjacent pair a factor z. A zero-bit followed by zero contributes z, zero followed by one contributes b, one followed by zero contributes 1, and one followed by one contributes $z+b-1$. These last two transitions apply after fixing the previous larger letter. The initial multiplicities are 1 and b. Remove the all-one assignments $b(z+b-1)^{30}$ since the minimum must occur. The binary rule always charges a constant mask. The packed polynomial arithmetic uses $z=2^{64}$ and arbitrary-precision integers. At each step the total number of words at any one minimum is at most $4^{31}$, and even the temporary sum before subtracting impossible assignments stays below $2^{64}$ per coefficient. The total polynomial must be $4(z+3)^{30}$.
* In [direct.mjs](direct.mjs), classify each charged mask by the number r of ones, the number a of adjacent 11 pairs and the number c of adjacent 00 pairs. There are r−a runs of ones. Each starts with b choices and every later one has the same-letter polynomial $z+b-1$. The polynomial per mask is $b^{r-a}z^c(z+b-1)^a$. Ignore all ones and sum over b. Integer arithmetic recovers the same 31 coefficients.

### Two lower bounds that allow dependence

These bounds concern **every** forward selector. For a rotation class of period t, let the weights be the probabilities of its t distinct rotations. At least $\lceil t/w\rceil$ rotations must pay, so the sum of the cheapest that many weights is a lower bound. Sum this over all classes.

For a second bound assume only that the two overlapping window distributions coincide, as in a stationary source. Write J for the advance. The offsets cancel in expectation, so $E[J]=1$. The nonnegative quantity $w[J>0]-J$ sums to at least $w\lceil t/w\rceil-t$ on the class. Write $m_R$ for the smallest rotation probability in class R. Then

$$
d\ \ge\ \frac{1+\sum_R m_R (w\lceil t_R/w\rceil-t_R)}{w}.
$$

At (15,16) the factor in parentheses is 14 for both possible periods. These two bounds can differ sharply. The displayed lower rate in the Markov log takes their maximum, rounding up to the lattice of attainable integer weights before normalization.

To count nonconstant circles by their r unequal cyclic edges, choose the r edges and color the resulting runs. Adjacent runs, including last and first, must differ. There are $3^r+3(-1)^r$ colorings, the trace of the r-th power of the four-symbol adjacency matrix with zeros on the diagonal and ones elsewhere. Its eigenvalues are 3 and three copies of −1. Divide the count of oriented words by 31. For each such circle, cutting at one of the r unequal edges leaves 31−r equal pairs in the linear word. Cutting at one of the other edges leaves 30−r. Four constants are handled separately.

## Where a simpler rule wins

The [first-run rule and its proof](Repeated.md) apply at every width and all positive sample lengths congruent to 1 modulo that width. For this pair the rule returns the length of the initial run of equal letters in the 30-letter window, reduced modulo 15. It moves with probability $R(p)=p^{30}+(1-p)(1+p^{15})$.

There is exactly one crossing of D and R in the open interval (0,1). Put $x=3p/(1-p)$ and multiply the difference by $4(x+3)^{30}$. This gives the polynomial

$$
\sum_s H_s x^s-4\left(x^{30}+3(x+3)^{29}+3x^{15}(x+3)^{14}\right).
$$

Its degree-30 coefficient vanishes, its degree-29 coefficient is 6, and all lower coefficients are strictly negative. Dividing by $x^{29}$ gives a strictly increasing function on the positive axis from negative infinity to 6. [repeated.py](repeated.py) checks the signs and brackets the crossing by exact integer evaluation. It occurs strictly between **0.953425634111456** and **0.953425634111457**. The certified table wins below the crossing, the first-run rule above it, and they tie at p = 1.

| Repeat probability | Lower bound for any rule | First-run rule | Exact-at-uniform rule |
|---:|---:|---:|---:|
| 0.98 | 0.577011 | 0.580256 | 0.585114 |
| 0.99 | 0.757833 | 0.758301 | 0.761919 |
| 0.999 | 0.972416 | 0.972416 | 0.972901 |

These entries are rounded for comparison. At 0.999 the gap between the first two entries is about $4.33\times 10^{-7}$. The crossing compares two specific rules. The exact optimum at intermediate repeat rates is open here. These are results on a model source. They provide no real-genome speed, accuracy or index-size measurement.

OpenAI Codex assisted with the research and writing. The model for this supplement was gpt-6.3-astra.

# Which letter should take priority?

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · Research supplement · Independent review pending

Suppose the four DNA letters are drawn independently, each with probability at least 20%. We can choose a fixed priority order. On each sixteen-letter window we see only the highest-priority letter present and the positions where it occurs. The output can be any position and can depend on both pieces of information.

**Give rarer letters priority.** Among all orders and all forward rules using this information, an optimum is obtained by putting the letters in nondecreasing probability order and using the same [64 KiB table](../binary-optimum/offsets.bin) as in the uniform problem. Ties may be broken arbitrarily. This is a theorem about a probability model and a restricted family of rules. It does not establish the optimum for a sampler that sees the whole DNA window.

As another consequence the table is exact for **five equally frequent symbols** in the same family, with 89,757,587,615 changes in 762,939,453,125 contexts.

## Example

If A and T each have probability 0.30 and C and G each have probability 0.20, use C and G before A and T. Here are the best possible results for two fixed orders. The first column of numbers measures the excess above the weighted necklace bound. The second includes that bound.

| Priority | Excess per $10^{17}$ | Total per $10^{17}$ |
|---|---:|---:|
| C G A T | 761,562,563 | 11,764,706,872,041,213 |
| A T C G | 21,566,892,587 | 11,764,727,677,371,237 |

The difference in total density is about 0.000000208. That is roughly one fewer change per 4.8 million shifts in this model. The benefit of this example is that we can prove which order wins, even when the difference is tiny. Independence and known letter frequencies are assumptions. A real reference sequence also contains repeats and correlations.

## Proof

Index the letters in priority order and let their probabilities be $p_i$. Write $a=p_i$ and $c=\sum_{j>i}p_j$ in layer $i$, the set of nonconstant circles with first present letter $i$. The weighted necklace lower bound is

$$L=\sum_i p_i^{17}+\frac{2}{17}\left(1-\sum_i p_i^{17}\right).$$

This follows because rotations of a word have equal probability in an independent, identically distributed sequence. Constants cost one and the nonconstant circles have 17 rotations and cost at least two. The result uses the [forward sampling model of Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) and the [binary table and lifting proof](../binary-optimum/).

### A weighted obstruction

Call a binary circle exceptional when it is nonconstant and costs more than two. Let $E_j$ be the number of exceptional rotation classes with $j$ ones. For every binary forward rule on width 16, at least one of these holds.

* Some exceptional class has at least six ones.
* $E_3+4 E_4+16 E_5\ge64$.

The finite proof is included. It uses the same threshold, selection and hidden-position clauses as the [binary obstruction](../binary-optimum/). Keep forwardness everywhere. Omit the selection constraints for fewer than three ones. Make the hidden-position clauses mandatory for six or more ones. For each class with three, four or five ones, an escape flag can disable its hidden-position clauses. There are 40, 140 and 364 such flags, respectively.

To negate the second alternative use a prefix sum capped at 63. A true flag contributes its weight $d=1,4,16$ according to the three categories. Force all prefix thresholds up to $d$ on that flag, propagate each preceding threshold unchanged, and if the flag is true also raise the previous threshold $j$ to $j+d$, forbidding overflow. Actual prefix sums witness feasibility whenever the total is at most 63. A table violating both alternatives could therefore satisfy all 8,849,508 clauses by setting the flags on exactly its exceptional classes in these categories. The included checker derives a contradiction from a subset by reverse unit propagation.

### Lower bound for one layer

Mark the first present letter by zero and the others by one. In a binary rotation class with $r$ ones the total probability of all fillings of **one oriented mask** is $a^{17-r}c^r$. For at least two zeros the entire layer rule induces the binary rule exactly. With a unique zero choose the all-ones offset that gives the least cost among the actual fillings. The argument in [the binary proof](../binary-optimum/) shows that the resulting binary rule is forward and every filling costs at least its binary cost. Thus any exceptional class contributes at least $a^{17-r}c^r$ of weighted excess.

We can interchange the binary labels when applying the obstruction. Let $h=\max(a,c)$, $l=\min(a,c)$ and $b=h/l$. Label the heavier side one. If there is an exceptional class with at least six ones its excess is at least $l^{17}b^6$. Otherwise the second alternative gives a lower bound of

$$l^{17}(E_3 b^3+E_4 b^4+E_5 b^5)
\ \ge\ l^{17}\cdot64\min(b^3,b^4/4,b^5/16).$$

For $1\le b\le4$ the right side is $4l^{17}b^5\ge l^{17}b^6$. This proves the lower bound $l^{11}h^6$ for all such ratios. More generally the calculation gives the valid lower bound $\min(l^{11}h^6,64l^{14}h^3)$ even for ratios above four.

### Attainment and order

For four probabilities each at least 0.20, none is above 0.40. In either of the first two layers $a\le c\le4a$, regardless of priority. Our table has just one extra charge, on a mask with six ones. The endpoint values allow the remaining letters to use any rule when the unique zero disappears. Thus these layers pay exactly $a^{11}c^6$ each. The final pair is a binary problem, with ratio at most two. Orient the rarer symbol as zero and the more frequent as one in this pair. This is allowed because the priority letter and its positions determine the entire final binary window. This achieves the lower bound in every layer. For five uniform symbols the successive ratios are 4, 3, 2 and 1, giving the same conclusion.

For any order of the four letters, sort the last pair for free. Now consider the expression $L+\sum_i p_i^{11}(\sum_{j>i} p_j)^6$. An adjacent pair of probabilities $a\le b$ with remaining mass $c$ costs no more in ascending order since

$$a^{11}((b+c)^6-c^6)\le b^{11}((a+c)^6-c^6).$$

Expand both sides. At powers $j=1,\ldots,6$ the comparison is $a^{11}b^j\le b^{11}a^j$. Other terms in the total are unchanged. Sorting decreases or preserves this expression. It equals the optimum of the starting order with its last pair sorted, and it equals the achieved cost of the completely sorted order. This proves the claim.

## Check the proof

From this folder with Python 3.10 or newer, assertions enabled, and the neighboring binary-optimum directory present, run these commands.

    python -I ../binary-optimum/verify.py
    python -I obstruction.py
    python -I weights.py

The checker rebuilds the clauses and replays [proof.gz](proof.gz) on the subset marked by [used.gz](used.gz). The code for weights uses integer arithmetic, enumerates all 131,072 mask comparisons and compares against the formula. See [checks.txt](checks.txt). The function `rule(window, order)` accepts a priority list from rarest to most frequent. Use `flip_last=True` when evaluating a fixed order that puts the more common of the last two letters first.

Developed with extensive OpenAI Codex (GPT-6) assistance in the mathematics, search, proof verification, code and exposition. These are local checks, with no claim of external acceptance or priority.

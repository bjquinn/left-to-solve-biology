# How many decisions can a forward sampler make independently?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

Supplement to [When the necklace bound fails for forward sampling](../Forward-Sampling.pdf), Sections 7–9 and 14. The counting argument and the application below are separate from the eight Left to Solve certificates.

## Result

A window offers w positions for a fragment of length k. It contains m = w + k − 1 letters. A rule picks one position. As the window slides, the chosen absolute position can stay in place or advance. A move costs one, regardless of distance.

For some windows two positions are available. Can we choose independently at each such window, leaving the other decisions fixed, so that **every combination** is forward and has the minimum uniform move rate? Some choices can conflict even though each works in a different rule.

**Theorem 1.** The last column is the exact maximum number of independent decisions within each supplied list family, even if choices may use the entire concrete word. Each maximum F gives at least 2^F distinct optimal rules. Each count uses four ordered letters.

| w | k | Windows with two allowed positions | Maximum independent decisions |
|---:|---:|---:|---:|
| 8 | 9 | 578,573,784 | **416,557,636** |
| 3 | 16 | 4,629,989,432 | **3,414,006,972** |
| 11 | 12 | 3,983,568,979,374 | **1,412,138,047,264** |
| 14 | 15 | 16,369,199,201,791,832 | **4,912,798,942,627,122** |
| 15 | 16 | 264,876,140,311,232,056 | **75,498,918,114,901,232** |

The three examples on page 9 used one common offset level. Their counts were 321,091,678, 2,933,666,758 and 734,406,335,048. The new construction uses the ends of chains, which can lie on different levels. At width 14 [the earlier local switches](../length-29/) give **4,913,547,064,593,932** independent decisions by allowing changes outside these fixed target lists. That larger number illustrates why the restriction matters.

## What the files specify

Replace each occurrence of the window minimum by 0, and each other symbol by 1. At mask u the allowed offsets are A(u) and B(u), with 0 ≤ A ≤ B < w. A mask is flexible when A < B. At a flexible mask write η = 0 for the lower offset and η = 1 for the higher. Set η = 0 at singletons. The rule may choose differently on two different words with the same mask. Repeated visits to an identical word must always give the same answer.

The first four tables come from the [fixed-target score study](../score-optimal/Proof.md). For the fifth, [width15.mjs](width15.mjs) expands the [width-15 seed](../evidence-15-16/), marks every target it visits in each circular context, and intersects the allowed positions for the two possible appended bits. It pins the unique minimum at the two ends to offsets 0 and w−1 respectively and removes unsupported offsets until stable. [pack15.mjs](pack15.mjs) encodes the resulting billion bytes in a [3,734,884-byte dictionary](choice-15-16.dat). The proof can start with the resulting lists alone.

## Local checks

For consecutive masks u and v put a = A(u), b = B(u), c = A(v), d = B(v). On a binary shift the two constant masks can shift to themselves. In such a self-loop the decision is the same at both ends. The checks establish the following facts.

1. The two extremal rules are forward, so a ≤ 1+c and b ≤ 1+d. Thus the only possible forbidden pair of decisions is high at u and low at v.
2. Draw an arrow u → v for **distinct** masks if b > 1+c. Both endpoints are flexible, a = 1+c and b = 1+d. At every flexible mask either both appended bits give arrows or neither does. Call a flexible mask with no outgoing arrows terminal.
3. On each allowed pair of offsets x at u and y at v, the cost equals

$$
[1+y-x>0] = [1+c-a>0] + [y\ne c] - [x\ne a].
$$

For a self-loop both sides are one. The all-ones mask is a singleton and serves only as a placeholder. All five tables also have the pinned endpoints described above. These properties are verified for these files. The two-successor property in item 2 is a hypothesis for the chain argument, with no claim that arbitrary lists possess it.

### Why the lists preserve uniform optimality

Write n = w+k. All five values of n are prime. The checker counts exactly 2 + (2^n−2)⌈n/w⌉/n moves for the lower binary choices. Nonconstant binary rotation classes have length n and cost at least ⌈n/w⌉ by the sum of advances around a circle. Constants cost one each. Thus every class has its minimum. Item 3 telescopes around a circle.

A nonconstant circle on any finite ordered alphabet gives a nonconstant binary circle when its **global** minimum is marked by zero. Its period is also n. If the global minimum disappears from one window, it occurs just once in the circle. The preceding window picks offset zero and the following one picks w−1. Every offset in between makes both moves positive. Temporarily using the all-ones placeholder there leaves both costs unchanged. This proves optimality on every circle, hence for all input distributions invariant under rotation. This uses the [necklace bound of Kille et al.](https://doi.org/10.1093/bioinformatics/btae736).

### A path cover with an equal-sized construction

Fix every nonterminal word to its lower choice. Leave both choices free on terminal words. An arrow can never start at a word using its higher choice, and an edge changing the minimum has a pinned endpoint. Thus **all** the decisions left free are independent.

For an upper bound, rotate every flexible nonterminal **word** one letter to the left, appending the discarded letter. By item 2 this follows an arrow. The upper offset falls by exactly one. Rotation is injective, so these arrows give disjoint paths through the flexible words, including one-vertex paths. Each path ends at exactly one terminal word. Along it a high choice forces every subsequent choice high. Two independently variable vertices on the same path are impossible since one could choose high upstream and low downstream. There can be at most one free decision per path. The construction attains this bound.

A terminal mask with r ones gives ∑ b^r concrete words, summing b from 0 to q−1 on q letters, with 0^0 = 1. Fix the minimum and let b count larger symbols. Applying this formula to the histograms in [max.txt](max.txt) gives the table. The same construction maximizes the total weight of independent windows for **any nonnegative weights constant on rotations of the m-letter windows**, since every path has constant weight. This last assertion is about which windows are free, a different weighting from the n-letter contexts used to count moves.

## A second result for correlated strings

**Theorem 2.** For any stationary input process, let U denote a random window, L the preceding letter and R the following letter. Write d(A) for the expected move rate using the lower offsets. For a forward rule f from the full lists, including linked choices,

$$
d(f)-d(A)=\mathbb E\left[\eta(U)\left([R<\min U]-[L<\min U]\right)\right].
$$

To see this, shift from U to V. When the minimum stays the same, item 3 makes the change of cost η(V)−η(U). When it decreases, the newly arrived letter is uniquely minimal and the new choice is pinned high in position, with η(V) = 0. Both rules pay a move. Add η(U) to cancel the spurious difference. Similarly, when the minimum increases, the departing letter was uniquely minimal and η(U) = 0. Subtract η(V). Taking expectations cancels the uncorrected difference by stationarity. The corrections give the displayed formula.

Within the independent family, choose high on a terminal word exactly when a smaller letter is more likely immediately before the word than immediately after it. Ties can go either way. This minimizes the expected rate in that family by optimizing each term separately.

### A case with an exact answer even for the linked choices

Take symbols 0, 1, 2, 3 in cyclic order with uniform initial letter. At each step repeat with probability p, otherwise advance by one modulo four. This is a synthetic stationary source. Given a window with minimum zero, neither adjoining letter can be smaller. If its minimum is positive, no wrap occurred inside it, so the first letter is the minimum. The predecessor is smaller with probability 1−p. The successor is smaller with that probability if the last letter is 3, and with probability zero otherwise. Every coefficient of η is therefore nonpositive. **Taking the upper offset everywhere is optimal among all forward rules in the lists** for every p.

A gain is possible only on words made of 1 and 2 with no decrease. The nonconstant patterns therefore have a block of 1s followed by 2s. The program checks every one of those masks and finds only singletons. The two constant words are flexible terminals in all except the width-8 table. Consequently the improvement over the lower rule is exactly $(1-p)p^{m-1}/2$ for those four tables and zero at width 8. The independent family already attains the full gain. No unrestricted optimality is claimed for this source.

| w | k | Saved moves per million shifts at p = 0.5 | At p = 0.95 |
|---:|---:|---:|---:|
| 8 | 9 | 0 | 0 |
| 3 | 16 | 1.907349 | 10,453.008380 |
| 11 | 12 | 0.119209 | 8,514.040657 |
| 14 | 15 | 0.001863 | 6,258.602244 |
| 15 | 16 | 0.000466 | 5,648.388525 |

These numbers compare the two specified rules. They measure no real-world speed or storage change. The [exact numerators](cyclic.txt) are in order of width, fragment length, denominator of 1−p, lower rule, independent upper rule, all upper rule and common denominator, followed by rounded savings.

## Checks and use

Run from this folder with Python 3.12 and Node.js. No external packages are required.

    python -I -B symbolic.py
    node max.mjs
    python -I -B cyclic.py --direct

Or run all three and compare the recorded outputs with **python -I -B check.py**. Use the first command for a quick check of both the upper and lower bounds on the number of free decisions.

* [symbolic.py](symbolic.py) follows three dictionary lookups in parallel for aX, X0 and X1. Reading the shared suffix X in reverse, it merges equal triples and retains exact multiplicities by number of ones. The base 2^32 digits cannot carry, since the largest calculation covers 2^31 transitions. Both leading bits a are checked at the final step. The program checks each local identity and counts binary moves and terminal masks. [Results](symbolic.txt).
* [max.mjs](max.mjs) expands all bytes, checks their digests, scans all shifts and follows the rotation paths. It needs room for several large arrays. The [path histograms](max.txt) count paths of each length in vertices, starting at index zero. The end histograms count terminals by number of one bits.
* [cyclic.py](cyclic.py) computes whole source rates by summing integer path weights with endpoint information. It separately checks the closed formula. The optional direct test also visits all 262,144 and 1,048,576 source paths with their initial symbols at widths 8 and 3 respectively, comparing all three rules. Import **options(w, word)** for the independent offset choices on an ordered word. Pass **linked=True** for the complete pair, where choices across words must respect the arrows.

The first four compressed tables are in [score-optimal](../score-optimal/). To separately reconstruct the fifth from the original checker’s data, run these commands with room for several GiB of memory and one GiB of scratch space. The [recorded build](build.txt) gives both hashes. The full table uses low-bit-first mask indexing. In all compressed dictionaries read the last symbol first.

    node width15.mjs ../evidence-15-16/run.py full-table.bin
    node pack15.mjs full-table.bin rebuilt.dat

This working note uses extensive OpenAI Codex assistance for reasoning, code, checks and writing. The checks are local and have not received independent review. No priority claim is made.

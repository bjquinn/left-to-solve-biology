# A forward sampler for fifteen overlapping 16-mers

**Update.** The [exact table](../evidence-15-16/) now resolves all 31 exceptions. The [comparison](../optimal-31/) checks every affected circle. This note preserves the earlier calculation.

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research note · 13 December 2026. Independent review is pending.

If we slide one letter along a DNA sequence, how often must a rule choose a new fragment? We give an explicit rule whose density on uniformly random DNA falls within **3.68 × 10⁻¹³** of the [Kille et al. lower bound](https://doi.org/10.1093/bioinformatics/btae736). We leave exact attainment open at this pair. Our [counterexample at (16,1)](../counterexample-16-1/) concerns different parameters.

| Quantity | Exact count |
|---|---:|
| Length-31 DNA strings | 4,611,686,018,427,387,904 |
| Lower bound on moves | 446,292,195,331,682,704 |
| Moves under our rule | 446,292,195,333,379,444 |
| Gap to the lower bound | 1,696,740 |

The density of this rule is **111573048833344861 / 1152921504606846976**. The optimum lies between the two move counts divided by the total number of strings. The interval in [claim.json](claim.json) gives the density of the particular sampler. This is a uniform-source calculation. It supplies no real-genome performance measurement.

## Replay

Run these commands from this directory.

    python -I -B run.py
    node direct.mjs

The [Python program](run.py) is a standalone selector and proof. It uses only the standard library and contains the entire witness. The [second program](direct.mjs) reads its data as text, expands the table and takes a different route through all the transitions. It uses Node.js built-ins and needs room for a 1 GiB buffer. Compare [the Python log](python.txt) and [the Node.js log](node.txt). Search tools and prior certificates play no role in either verification.

## The rule and why two symbols suffice

In a window of 30 letters, let the smallest letter in A, C, G, T order have bit zero at every occurrence. Give every other letter bit one. Use the 30 bits as an integer index, with the first letter at bit zero. The table returns the starting offset of a 16-letter sample, from 0 to 14. The callable function is `f(window)`. The use of a mask for the minimum builds on [PR #46](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/46) and [PR #407](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/407).

On an input of length 31, take a mask using the minimum over all 31 letters. Let the prefix and suffix offsets in this mask be x and y. The check proves that 1+y−x is nonnegative. A positive value counts as one move. These offsets equal the two actual choices when both windows contain the global minimum.

If only the first letter realizes the minimum, x is 0 by an explicit endpoint check. Any actual suffix offset gives a positive advance. If only the last letter realizes it, y is 14 by the other endpoint check. Every actual prefix offset gives a positive advance. This proves that direction and the move count transfer to DNA, even if one window has a new minimum.

## Exact enumeration without a billion table lookups

The table is a binary tree with equal subtrees shared. Its leaves are offsets. A block of height h has length 2^h and splits into its two equal halves. The embedded data are base64 and zlib. The first layer stores blocks of 64 bytes. Each later layer stores child indices in byte planes, all left children first and then all right children, low bytes first. The decoder checks all ranges and constructs the lower layers of the tree from the blocks of 64. The final layer has one root. Reading a word backwards follows the tree from its most significant index bit.

Write a binary context as a U b where U has length 29. The joint traversal keeps a prefix node with a still undecided and two suffix nodes with b fixed to 0 and 1. For each successive bit of U, read backwards, split all three nodes along the same branch. If two partial inputs reach the same triple of nodes then their possible remaining offsets are identical. Add their multiplicities. At the end test all four endpoint pairs. Thus all 2³¹ contexts enter the check, including the two constants.

For each triple, a polynomial counts partial strings by their number of ones. A zero branch preserves the polynomial and a one branch multiplies it by its variable. Python stores these polynomials evaluated at 2³². Every coefficient is nonnegative and at most 2³¹, so the additions and shifts are exact with no carry between coefficients. The program checks that the total polynomial is (1+X)³¹.

## Circular check and a formula for any alphabet size

Because 31 is prime, every nonconstant circular word has 31 distinct rotations. Their advances sum to 31 by cancellation. Each advance is at most 15, so at least three are positive. A constant word pays once. Thus the lower bound for an alphabet of size q is q + 3(q³¹−q)/31 moves. The second check visits all 69,273,666 nonconstant binary circles, tests every advance, and tallies the move costs. For each exceptional circle the last 31 lines in [node.txt](node.txt) give one mask in reading order, the number of ones, the cost and the number of DNA circles represented.

For a mask with r ones and at least one zero, let S(r,q) be the sum of b^r over integers b from 0 through q−1, using 0⁰ = 1. This counts assignments for each possible minimum, with b larger letters available independently at every one. An all-one mask has multiplicity zero. Every nonconstant mask here has a unique orientation matching any chosen representative since its period is 31. The same multiplicity therefore counts represented circles.

| Ones r | Exceptional binary circles | Total excess moves on them | S(r,4) |
|---:|---:|---:|---:|
| 8 | 1 | 2 | 6,818 |
| 9 | 12 | 18 | 20,196 |
| 10 | 16 | 16 | 60,074 |
| 11 | 2 | 2 | 179,196 |

For **every finite ordered alphabet** the rule exceeds the circular lower count by exactly

    2 S(8,q) + 18 S(9,q) + 16 S(10,q) + 2 S(11,q).

At q = 4 this gives 1,696,740 extra moves on 1,568,746 exceptional DNA circles. Dividing the general formula by q³¹ gives a density gap of order q⁻¹⁹ as q grows, since the highest power sum has degree 12. This is a property of this fixed rule and does not establish an optimal rate. The 31 exceptional circles may change if the table is altered.

OpenAI Codex (GPT-6) assisted with the construction, verification programs and writing.

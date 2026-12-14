# An exact bound for overlapping five-letter words

Let A be any set of length-five words on b symbols. Join the prefix of each length-six word to its suffix. Write E(A) for the number of directed arcs internal to A, including loops. The [five-letter construction](README.md) uses

    F(A) = (b−1)|A| − E(A).

The maxima are **12 for b=2** and **199 for b=3**. The supplied [binary](words-2.json) and [ternary](words-3.json) examples attain these values. [sampler.py](sampler.py) counts them directly. This is a finite statement about overlapping words.

## Binary alphabet

If there is an internal arc, remove one of its endpoints. The objective cannot decrease. This leaves a set with no internal arcs. Neither constant word is allowed. The remaining 30 words form six rotation cycles of length five, and consecutive words on each cycle overlap. Each cycle contributes at most two, giving the bound 12.

## Ternary alphabet

Take a maximizer with the fewest members. View each selected five-letter word as a directed edge from its length-four prefix to its length-four suffix. At a four-letter word v write i(v), o(v) for the numbers of selected incoming and outgoing edges. We have

    F = 2|A| − sum over v of i(v)o(v).

Deleting a nonloop edge u to v decreases the first term by two and decreases the penalty by i(u)+o(v). Hence i(u)+o(v) ≤ 1 for each selected nonloop edge. Otherwise deletion would improve F or preserve it with a smaller set. For a selected loop at v the decrease in penalty is i(v)+o(v)−1. It follows that i(v)=o(v)=1 and the loop is isolated.

Classify the 81 four-letter words as follows.

| Color | Meaning |
|---|---|
| P | No selected incoming edge. Include unused vertices here. |
| N | At least one selected incoming edge and no outgoing edge. |
| M | Both kinds of edge, without a selected loop. |
| L | An isolated selected loop. Only constant words qualify. |

Every possible P to N edge is selected. Adding one would contribute two at no penalty. Each M has exactly one selected incoming edge from P and one selected outgoing edge to N. This follows by applying the deletion inequality to its incoming and outgoing edges. Two M vertices cannot be joined by a selected edge.

In fact each M has **exactly one possible P predecessor and one possible N successor**, counting all overlaps. If it had two P predecessors, delete its two selected edges and add the edges from those two predecessors instead. The old pair contributed three after the penalty at M. The replacement contributes four with zero penalty. The same argument works for two N successors. An L has no P predecessor and no N successor. Replacing its isolated loop by either such edge would increase the contribution from one to two.

Consequently, writing Z for the total number of P to N overlaps, m for the number of M and l for the number of L, we have

    F = 2 Z + 3 m + l.

### Reducing to 27 local groups

For each length-three word t group the three words ending in t and the three words starting in t. Write a for the number of P in the first list and d for the number of N in the second. These lists give a d edges from P to N. Each P appears once in the first lists, and each N once in the second lists. Thus

    243 − F = sum over t of [3(a+d) − 2ad] + 2l.

The bracket counts pairs of slots that disagree on two indicators, namely membership in P on the left and in N on the right. It is nonnegative. A local cost of zero requires a=d=0 or a=d=3. The constraints below exclude M or L at zero cost. Only two colorings can have zero cost, all P on one side and all N on the other.

For each t check these necessary conditions.

* An M in the first list requires d=1. An M in the second requires a=1.
* An L occurs at the common constant word in both lists. It requires a=d=0 and contributes two extra units. The other slots cannot be M in this case.
* The two occurrences of a common vertex have the same color, within and across groups.

### Exhaustive integer check

It suffices to exclude a total cost of 43 or less. The programs minimize over the local conditions, so even a coloring satisfying them without coming from an actual set A is allowed in the exclusion.

[optimum.mjs](optimum.mjs) tabulates the minimum local cost of every partial six-slot coloring by extending one blank at a time. A special block distinguishes a constant word, treating its shared color as M or L according to its neighbors. The supplied ternary set gives a positive check with cost 44. [alternate.py](alternate.py) enumerates complete colorings first, with L as a distinct symbol, and computes partial costs with a cache. The two programs use integer arithmetic and search independently.

In each search, sum the local minima. A sum above 43 excludes the partial coloring. Choose an unfilled group that could still have cost zero. Branch on each possible zero coloring and on requiring strictly positive cost there. Those cases are exhaustive. Once all zero groups have been resolved, branch on the remaining four-letter words, trying every color that keeps the lower bound within budget. No complete coloring has cost at most 43. The [replay](checks.txt) gives the resulting bound 243−44=199.

The result bounds the original optimum by necessity of the coloring constraints. Attainment is witnessed by the explicit words. No appeal to a floating-point solver is needed.

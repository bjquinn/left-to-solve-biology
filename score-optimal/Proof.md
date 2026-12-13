# Choosing a best-scoring fragment at every window

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Working supplement · 13 December 2026. The numerical results in [README.md](README.md) use two applications of the following argument. No claim of priority or external verification is made.

## 1. Fixed targets, arbitrary context length

Let $w\ge2$, $k\ge1$ and $n=w+k$. On a length-$(n-1)$ word $U$, a selector returns an index $x$ between 0 and $w-1$, identifying a length-$k$ substring. Call that substring a sample. On consecutive windows $U,V$ the advance is $1+f(V)-f(U)$. A forward rule requires nonnegative advances. A charge is a strictly positive advance. An absolute position selected on many consecutive windows incurs one charge on entry.

On each length-$n$ rotation class of least period $p$, choose a rotation-consistent set of $\lceil p/w\rceil$ target positions modulo $p$. The cyclic gaps must be at most $w$. Extend periodically. For each window intersect the offsets that are targets in every completion by one more letter. These are the allowed lists. One may impose further restrictions by deleting entries. Assume at least one forward rule takes values in the lists.

**Theorem 1.** For any fixed score of a length-$k$ word with values in a totally ordered set, there is a forward rule minimizing this score separately at every window among all forward rules in these lists. It attains the [necklace lower bound](https://doi.org/10.1093/bioinformatics/btae736). The same rule minimizes the sum of scores under any nonnegative window weights when the scores are real.

**Proof.** In one period, the advances sum to $p$. Each advance is at most $w$, so at least $\lceil p/w\rceil$ are positive. The number of positive advances equals the number of distinct selected residues, because the nondecreasing absolute positions advance by exactly one period overall. Using only targets therefore gives equality.

At each window look at all offsets actually realized by some forward rule in the lists. Choose a minimum-score sample among these, with smaller offset preferred on a tie. Suppose the chosen offsets $x,y$ violate forwardness on $U\to V$, so $x>1+y$. Measure all positions relative to $U$. A witness for $x$ chooses a position at least $x$ on $V$. A witness for $y$ chooses one at most $1+y$ on $U$.

If the shared circle has $p>w$, a block of $w$ consecutive positions contains at most two targets. Otherwise two consecutive gaps fit in $w-1$ steps, leaving at most $\lceil p/w\rceil-2$ gaps of length at most $w$, insufficient for a full period. This argument uses the periodically repeated targets and also covers two targets per period. Both $x$ and $1+y$ are in both blocks. The two witnesses are thus forced to use these same two positions on both windows. The samples agree on the overlap, so the score with leftmost ties orders them identically. The two opposite preferences are impossible.

If $p\le w$, every admissible position on this circle has the same residue modulo $p$. All candidate samples are identical, so the leftmost realized position wins. The witness for $y$ gives a position at most $1+y$ on $U$, contradicting the choice of $x$. This proves forwardness in all cases. The remaining claims follow by pointwise minimization. $\square$

**Computing the available choices.** There is a general finite procedure even for short periods. On every directed edge delete values with no supporting value at the opposite endpoint under the inequality $x\le1+y$. Specifically, remove $x$ larger than one plus the current maximum at the head, and $y$ smaller than the current minimum at the tail minus one. Repeat until stable. No feasible value is deleted. An empty list proves infeasibility. Otherwise all surviving minima together form a forward rule, and so do all surviving maxima. To see this, apply the two support tests to the head minimum and tail maximum respectively.

For alphabets of size at least two, each starting list contains at most two values. Every window has a primitive completion. Indeed, if two distinct completions differing at the hole $h$ both had proper periods $p,q$ dividing $n$, then $p+q\le n$. Equality implies both are $n/2$ and the symbol opposite the hole forces equality. For strict inequality, compare the three common positions $h+p,h+p+q,h+q$ modulo $n$. The first is equal to the first completion's missing letter, the second agrees with the first by period $q$ and with the third by period $p$, and the third equals the second completion's missing letter. This again contradicts distinctness. A primitive completion has at most two targets in a block, proving the claim. Hence the two extremal rules together realize every surviving value. Repeated support tests avoid searching over any short-period patterns.

This theorem is conditional on the targets. It does not find an optimal target set for all $w,k$, and it provides no optimality statement over selectors using different targets.

## 2. Lifting the test to DNA

Here $n$ is prime. Use the targets of an optimal binary seed, recovered by rotating every length-$n$ binary word so that the seed's selected position comes first. Two constant words cost one charge each. For all other words the lower bound is $\lceil n/w\rceil$ per class. The code verifies the seed sum and direction of motion over all edges. Pin the single-zero masks with zero at the first and last positions of the window to offsets $0,w-1$ respectively. Intersect both possible completions and prune as above. Write $A,B$ for the smallest and largest surviving offsets.

In a DNA window map all occurrences of the minimum to zero, everything larger to one. The family studied here allows any deterministic choice between $A$ and $B$ at that mask, subject to forwardness. The score can inspect the actual fragment. A different word with the same mask can therefore get a different choice.

For a nonconstant DNA circle the mask of the full minimum is nonconstant and has period $n$. Where both windows see that minimum the two-target proof above applies directly. On an edge with $B(U)>1+A(V)$ it forces
$$
A(U)=1+A(V),\qquad B(U)=1+B(V).
$$
Both pairs thus compare the very same actual DNA substrings. The script also checks these equalities directly on the binary edges with distinct endpoints.

If the full minimum is hidden in one window it occurs exactly once. The neighboring windows have pinned offsets $0$ and $w-1$ in time order. Any choice in the hidden window gives two strictly positive advances. To count charges, temporarily use an allowed offset on the all-one mask in this window. Its adjacent charges are unchanged. Every selection is now at a marked binary target and hence the count is exact. Constant DNA circles contribute one per period. This gives $4+(4^n-4)\lceil n/w\rceil/n$ charged DNA contexts.

The following table sizes concern windows where the extreme offsets differ. Each such mask with $r$ ones represents $\sum_{b=0}^3 b^r$ DNA words, with $0^0=1$, excluding the all-one mask. The offsets are **linked** across windows. Counting these windows does not give a count of independent switches.

| $(w,k)$ | Two options after pruning | DNA windows with a choice | Potential conflict edges |
|---|---:|---:|---:|
| (8,9) | 13,686 | 578,573,784 | 10,756 |
| (3,16) | 19,233 | 4,629,989,432 | 9,280 |
| (11,12) | 738,728 | 3,983,568,979,374 | 774,292 |
| (14,15) | 43,418,006 | 16,369,199,201,791,832 | 49,283,596 |

## 3. Changes of position and their cancellation

**Theorem 2.** For any two forward DNA rules in the stated binary family, let $g(U)$ be the score of the first selected sample minus the score of the second in window $U$. Count the score of a sample on entry only, meaning the advance to that position is positive. Over all length-$n$ DNA strings the total entry score for the first rule minus that for the second is exactly
$$
\sum_{U\in\Sigma^{n-1}}\#\{a\in\Sigma:a<\min(U)\}\,g(U).
$$
In particular the rule in Theorem 1 minimizes the entry score as well. The total is over the uniform model. For any rotation-invariant weighting of the length-$n$ strings the same proof applies with the summand weighted by each corresponding completion $Ua$.

**Proof.** On each nonconstant circle, charging only on entry counts each distinct selected position once. If no minimum is hidden, both rules select exactly the same target residues and hence have identical totals for that circle. If the minimum occurs once, replacing the answer in the hidden window by the same allowed all-one offset for both rules preserves both incident charges. With that replacement the target totals coincide. Undoing it changes only the sample charged on entry into the hidden window. Its contribution to the difference is exactly $g(U)$. Each pair $(U,a)$ with $a<\min(U)$ gives one such circle, with a unique rotation placing the minimum last. Constant circles contribute equal totals. Summing proves the formula. $\square$

This observation also shows why the practical change can be much smaller than the change in the window count. For example, an improved window already containing A has no strictly smaller completing letter. It contributes nothing to the summed difference in entry counts.

### A direct check of the entry count

Use score zero for an unflagged sample and one for a flagged sample, with ties left. On an edge entering a window whose revised answer is flagged, **both** its extreme samples are flagged. It therefore chooses the left offset. The edge has the same charge bit as for the all-left selector $A$.

Indeed if a preceding right option goes beyond the current left option in absolute coordinates, the conflict equalities give two aligned pairs. Both words of the preceding pair are flagged too, so the preceding left option is chosen. Otherwise the preceding right position is no later than the current left one. If equal, that right sample is flagged, so the preceding left still wins. If strictly earlier, either choice incurs a charge. An edge adjacent to a hidden minimum is always charged.

Write $b$ for the number of letters larger than a window's minimum. For a particular window with mask $u$ and original offset $t$, consider the four possible prepended letters. The $3-b$ smaller letters always incur a charge. For the equal letter and the $b$ greater letters, form the preceding masks $v_0,v_1$ by prepending a bit to $u$ and dropping the final bit. The respective indicators are $[T(v_i)\ne t+1]$. These indicators still work if the previous minimum was hidden because the current right endpoint is pinned to $w-1$. Use the analogous expression with $A$ for revised flagged windows. This is the direct calculation in entries.mjs. The independent calculation in automaton.mjs uses the original charge count and Theorem 2 to obtain the revised entry count.

## 4. Exact counting of five-letter runs

The mask and its minimum determine which positions are forced to be that minimum. At each one-bit there are $b$ possible letters. A length-five run event is certain on five zero-bits, impossible on mixed bits and an equality constraint on five one-bits. For either sample or their union, the inclusion-exclusion method counts the assignments meeting at least one event.

If all candidate events are five one-bits, a first event enforces four distinct equalities between adjacent letters. A later event starting $d$ positions after the previous one adds $\min(4,d)$ equalities. The graph is a subgraph of a line, so each distinct equality removes one free choice. Group the signed terms by last event index $j$. For $r$ one-bits and $b\ge1$, the signed subtotal ending at $j$ is
$$
D_j=b^{r-4}-\sum_{i<j}D_i/b^{\min(4,j-i)}.
$$
Here the indices range only over possible event starts. Every division is exact by the equality count above. Summing the subtotals gives the desired union. For $b=0$ only the all-zero mask contributes. The revised rule flags precisely the intersection of failures of its two options. Compute this as the two counts minus the union. All totals are kept as exact integers. Larger denominators are printed via BigInt.

A second implementation tracks the length of the current equal-letter run, capped at four. At every position that can end a forbidden five-letter block it disallows continuing a run already at four. The number of improvements is the count of assignments clean at the alternative minus the count clean at both. This check uses no equality-event recurrence.

| $(w,k)$ | Original flagged windows | Revised flagged windows | Original flagged entries | Revised flagged entries |
|---|---:|---:|---:|---:|
| (8,9) | 78,992,294 | 71,193,872 | 56,753,376 | 56,490,282 |
| (3,16) | 2,461,216,614 | 2,442,754,598 | 3,634,687,068 | 3,634,375,550 |
| (11,12) | 530,863,997,374 | 448,827,042,590 | 270,074,305,176 | 269,664,800,084 |
| (14,15) | 2,797,902,454,524,144 | 2,371,084,879,474,136 | 1,112,453,203,972,290 | 1,112,096,882,252,542 |

Window counts have denominator $4^{n-1}$. For entry rates per transition use $4^n$. To measure the fraction of newly selected positions that are flagged, divide by the common total number of charged contexts given in Section 2. All relative decreases in the accompanying table divide by the original count of the same type. These are local computational results awaiting independent review.

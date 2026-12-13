# Width 13 on DNA with 28 exceptional necklaces

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research draft · 13 December 2026. Independent review pending. This improves our previous construction at the same parameters. It leaves the exact minimum open.

For 13 adjacent DNA 14-mers, a window has 26 letters. The [new selector](rule27b.mjs) is forward. It attains the [necklace bound of Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) on every rotation class except [28 primitive classes](exceptions27.txt). Those classes each cost five changes instead of three. On uniform DNA this gives the following enclosure for the best possible density.

$$
\frac{2\,001\,599\,834\,386\,904}{4^{27}}
\ \le\ d_{\rm opt}\ \le\
\frac{2\,001\,599\,834\,386\,960}{4^{27}}.
$$

The width of the enclosure is $56/4^{27}$, about $3.11$ parts in $10^{15}$. The earlier construction had 148 exceptional classes and an excess of 296. No observation about performance on real sequences is implied.

## The change

Represent the letters in increasing order by 0, 1, 2, 3. Use the base token rule and cost calculation in the [width-12 evidence](../evidence-12-13/README.md), including its appendices. Set $n=27$, $w=13$. Here is the exact width-13 specialization.

Split a window at its visible minimum, ignoring any prefix before the first minimum. Tokens start with that minimum, and the last ends at the end of the window. Compare tokens by length then lexicographically, larger better. At each token $A$ of length $m$, form $B$ by concatenating earlier tokens from nearest to farthest, in their own natural order. Stop before any token at least as large as $A$ or before exceeding $m$ letters, with allowance three instead when $m=2$. Write $q=m+|B|$. Compare pairs by $A$ and then $B$, using length then lexicographic order for $B$ unless $m=2$. For this exception let $S$ be a singleton and $C$ a two-letter token strictly below $A$. The ranks in increasing order are

$$
\varnothing,\ S,\ SC,\ SS,\ SSS,\ C,\ CS.
$$

All choices of $C$ in the same rank are tied. Tied ranks have the same length. Extending any allowed backwards list strictly improves its rank.

Let $J$ list the starts of the maximal pairs. If $m=2$, $|B|=1$ and there are at least two such starts, use [the tie table](direct27.json). The lookup key is the last-letter bit, the correction mask, the first visible minimum index, then the entries of $J$, in comma-separated decimal. The last-letter bit records whether the last visible letter exceeds the minimum. Bit $j$ of the mask is set exactly when $J_j\ge13$ and a two-letter token starts at $J_j-12$. Use the stored answer as is.

In every other case, give the first maximal pair height zero. Add the following weights between consecutive maximal pairs at distance $d$. Choose the earliest occurrence of greatest height. For $q=5,m=2$ let $B_0,B_1$ be the actual backwards words at the two ends of the gap, in that order. The new weights, in priority order, are

1. $+16$ if $B_0<B_1$ in lexicographic order.
2. $+4$ if $d=11$.
3. $-8$ if $B_0>B_1$.
4. $-1$ if $d$ is 5 or 6, and $+4$ otherwise.

The earlier rule used only the distance for these ties. The other weights are unchanged. In the two rows below, omitted distances have weight zero.

| Case | Pairs of distance and weight |
|---|---|
| $q=4$ | (4,1), (5,-27), (6,1), (7,-27), (8,1), (9,-27), (10,1), (11,-27), (12,1), (13,-1), (14,1), (15,-1), (16,1), (17,-1), (19,-1) |
| $q=5,m>2$ | (5,1), (7,-27), (8,1), (9,-1), (10,1), (12,-1), (14,-1), (15,1), (17,-1) |

Otherwise use the indicator of $d>q$. For a winning index $i$, start with $i\bmod 13$. When $i\ge13$, consider earlier tokens at $j<i$ satisfying $0\le z=13-i+j<\text{length of token at }j$. Add $z$ of the largest such token, taking the earliest tie, or zero if none exists. All indices start at zero.

## Proof of coverage

Write the offset after a hole at $h$ as $x_h$. The advance is $1+x_{h+1}-x_h$. A positive advance costs one. For a full circle of least period $p$, the target in one turn is $(27/p)\lceil p/13\rceil$.

**Table cases.** The representative argument in Section 2 of the [width-12 proof](../evidence-12-13/README.md) depends on whether a list is empty, is $S$, or exceeds $S$. This ordering has been preserved. The last-letter bit is also preserved by its representative substitution. In the presence of a superior token there is at most one superior occurrence, and when it ties the ordinary marked starts the list is $S$. No weight depending on two different $C$ texts enters that reduction. The families at length 27 are the 351 ordered compositions into odd parts $d\ge3$ with pieces $(02)^{(d-1)/2}0$, and the 815,993 boundary representatives of the form

$$X\,(02\text{ or }002)^*\,(0\text{ or }01)^*.$$

The middle part contains at least one $002$ piece. At length two $X$ is 02 or 03. At each length 3 through 24 it starts with 0, then one of 1, 2, 3, then all ones. The checker evaluates the actual selector at every rotation in a least period of every representative. A single full minimum can disappear at one hole. In that case the adjacent offsets are 0 and 12 and every answer works at that hole. Filling the hole with the window's own minimum justifies the lookup if one is needed.

**Other cases.** Apply the cumulative-height and correction argument in Appendix A of the same proof. Supports of greatest occurrences are disjoint. Both endpoint texts are visible whenever two intact occurrences are compared. When a unique greatest list shortens to a tie, its tied text is fixed throughout the tie. Hence the cumulative-height proof applies to the revised weights just as for the two-endpoint weights at length 25.

There is one transition to check separately. For a two-letter first word and a three-letter list the required correction could reach two. With the outgoing start at 0 the only possible geometry is a switch to start 11 when the hole moves from $-4$ to $-3$. Indeed $27-P-13-1=2$ or $13-D=2$ gives this same distance, in the notation of the earlier proof. Both starts are visible in that order and the incoming list is fixed. Loss of the final backwards token lowers the outgoing rank by exactly one level, so the incoming rank would have to tie the old or shortened rank.

- On an old-rank tie, a direct distance 11 has positive weight. If there is an intervening tied start, the two distances must be 5 and 6 in some order. To beat the intervening start after the loss, the last weight must be strictly positive. This requires $+16$, whereas the preceding weight is at least $-8$. Thus 11 would already have beaten 0 before the loss.
- On a shortened tie of length two the distances from 0 to 11 are $11$, $4+7$, $7+4$, $5+6$ or $6+5$. Each sum is strictly negative under the $q=4$ weights. A shortened tie at $S$ is covered by the separate table test.

This excludes the missing correction. The remaining transitions are forward and their full-turn cost is the sum of $\lceil D/13\rceil$ over the distances between kept starts. With positive total weight, keep starts whose every nonempty proper incoming stretch has strictly positive sum. Otherwise keep those whose every nonempty proper outgoing stretch has nonpositive sum. This is the record test of Appendix A.

**Enumerating distances.** If all tokens coincide, the distinct token starts repeat at the token length, the smallest period. All starts are kept and the cost is exact. Otherwise some maximal first word has a smaller predecessor, so the best list is nonempty. After the separate table-family analysis, its support has length at least four. There can be at most six tied starts. The repetition count divides their number and 27, leaving only 1 and 3, both with target three. One or two kept starts already cost three. For three or more greatest starts their distances are at least $q$ and $q\le9$. Distance 5 cannot occur at $q=4$, and distance 6 cannot occur at $q=5,m>2$, since the extra singleton would have extended the list.

At $q=5,m=2$, there are at most two possible backwards texts of any one rank for a fixed $A$ on DNA. Indeed a smaller two-letter $C$ can use only a letter strictly between the minimum and the other letter of $A$. Enumerate every binary labeling of the starts, including impossible labelings. The two checkers use separate algorithms for the kept positions. Of the 3,128 ordered labeled lists, 3,108 cost three. The other 20 are precisely the ten orders of $5,5,5,6,6$ with a constant label, all costing five. The JavaScript checker verifies the other support lengths as well.

**Counting actual failures.** Up to rotation the two distance orders are $5,5,5,6,6$ and $5,5,6,5,6$. The extra token in a distance of six has one letter. Each five-letter support contains $A=ab$ with $a<b$ and a fixed backwards text $SSS,SC$ or $CS$. There are six choices of $a,b$ for $SSS$, and four choices of $a<c<b$ for each of the other two forms. The texts must be constant around the circle. Thus there are exactly $2(6+4+4)=28$ primitive classes. The checks also evaluate the actual offsets for all 148 old failures. None of the 120 mixed-label cases still fails.

Constants, period-three classes, period-nine classes and primitive classes respectively give the target count

$$4+(4^3-4)/3+(4^9-4^3)/9+3(4^{27}-4^9)/27.$$

Add two for each of the 28 exceptional classes. This counts all labeled inputs by an exact partition. It does not enumerate $4^{27}$ strings individually.

## Replay

Run these in this folder using Node.js and Python 3.12. No third-party modules are needed.

    node check27b.mjs
    python -I audit27b.py

The JavaScript checker also runs 50,000 seeded comparisons. Those are supplemental. The proof uses the exhaustive families and the transition argument. The Python audit independently recomputes the labeled gap costs by trying each possible cut of the cumulative-height list, checks the switch inequalities, and reconstructs the 148 former exceptions. Its explicit selector is restricted to those inputs.

The general proof and both implementations need independent review. No claim of optimality on all DNA or of research priority is made.

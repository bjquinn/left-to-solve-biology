# Fewer rotation comparisons at width 16

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026**

A forward sampler picks a position in a window of 16 letters. A slide of one letter may leave the selected position fixed or move it to the right. We count moves over all length-17 strings with equal weight.

**The 12-letter comparison can be dropped entirely.** We can also remove many comparisons at lengths 8 through 11. Under the condition below the minimum is **2,021,161,878 moves** on four letters and **15,193,028** on three. The [earlier simple condition](README.md#a-simple-sufficient-condition) already allowed many uses of order. Here even a rule that fails every one of the earlier six-block schedules can attain the certified minimum.

For a fixed choice of anchors on four letters, the number of equality checks using one representative per group drops by 80,967,432, about 43.75%. The new comparisons touch 2.96% of the $4^{16}$ possible windows. Forwardness is still required on **all** slides. The unrestricted gap stays at 788 moves.

| Rotation condition | Windows in comparisons | Pair comparisons |
|---|---:|---:|
| Earlier simple condition | 209,069,488 | 185,066,928 |
| This result | 127,159,296 | 104,099,496 |

These totals cover all four exact three-letter sets and the four-letter set. The [checker](screen.mjs) can try different anchors. Trying more than one may require additional comparisons. This measures the work of testing an information condition. It gives no timing claim about building a DNA index.

## Which outputs have to agree?

For each exact set of three or four letters present, choose one as the anchor. Compare only windows with that same letter set and the same anchor positions. Remove all copies of the anchor. Call the remaining list length $k$.

* At $3\le k\le6$, require equal outputs for rotations of the list.
* At $7\le k\le11$, let $m=k-5$. A qualifying run is a maximal circular run of at least $m$ equal letters. If there are at least two such runs, compare all rotations. If there is none, no comparison is needed.
* With **one** qualifying run, put $m$ consecutive copies of its letter first, and read the rest of the circular list in order. Do this for each possible placement of the block within the run. For each resulting spelling require equality only among the left rotations in the table. Rotation zero keeps the spelling unchanged.
* At all other lengths there are no comparisons.

| Length $k$ | Equal copies $m$ | Rotation amounts $R_k$ |
|---:|---:|---|
| 7 | 2 | 0, 1, 2, 3, 4, 5, 6 |
| 8 | 3 | 0, 1, 3, 4, 6 |
| 9 | 4 | 0, 1, 4, 6 |
| 10 | 5 | 0, 1, 4 |
| 11 | 6 | 0, 1, 6 |

For example, with A removed, CCCCCGGTGT has just one run of five. Compare CCCCCGGTGT, CCCCGGTGTC and CGGTGTCCCC. At this length the test leaves the other seven rotations of that spelling free. For a longer run, successive placements of the five-letter block have a common tested spelling, since both 0 and 1 are in the table.

## A single changed window

Use the [reference table](../binary-optimum/offsets.bin) with the order A, C, G, T. For each window index the table by the binary number with zeros at the smallest letter and ones elsewhere. Change just **AAAACCCCCCCCGGGG** from offset 3 to 0, selecting the first letter instead of the fourth.

The [example check](one-edit.py) tests all eight incident slides. All are forward, with five moves before and after. The new condition holds with the minimum as anchor because the only edit is at remaining length 12.

For each possible anchor on ACG there is a pair of windows violating the earlier rotation agreement.

| Anchor | Remaining length | Second window | Its offset |
|---|---:|---|---:|
| A | 12 | AAAACCCCCCCGGGGC | 3 |
| C | 8 | AAAGCCCCCCCCGGGA | 15 |
| G | 12 | AAACCCCCCCCAGGGG | 11 |

The first window in each pair is the edited window with offset 0. Removing the anchor leaves a two-run circle with one run of length four. At the indicated length any six positive block lengths summing to the length allow this circle. Indeed the six block boundaries must contain two separated by four slots. At length eight the boundaries are drawn from four opposite pairs. At length twelve the slots form four triples under addition of four. At most four boundaries can avoid a difference of four in either case. Place the four-letter run between such boundaries and fill the other blocks with the second letter. Thus every earlier schedule fails, including those that grow different blocks at successive steps. The program checks all 462, 21 and 462 ordered length patterns directly.

## Proof

We retain the [binary inequalities and downward flow](README.md#a-binary-inequality). The changes are in the construction above six and in the last layer. We give the details because choosing a starting point separately at every hole would not in general preserve a single binary rule.

### What the earlier argument supplies

Fix an exact set of $b+1$ letters, $b=2$ or $3$. Write the anchor as zero, the others as one. On a 17-circle each hole reveals the following 16 letters. The absolute selected positions go once around the circle, since successive advances lie in $[0,16]$ and sum to 17. Each selected position therefore occupies one consecutive block of holes cyclically. The excess is the number of distinct selected positions beyond two.

Test binary circles with 3 through 12 ones. The earlier proof starts with one unit for each spelling $u=xY$ using all $b$ other letters, where $x$ is one letter and $Y$ is a list of five. Total mass is $T=62$ or $540$. Each unit is split among shorter paths and cost tables. For every path a single forward assignment on the tested masks costs at least 90. The original argument already bounds the mass-weighted costs through six ones by 90 times the actual excess on those circles.

Above six, every path costs 90 on a circle visiting at least three positions and zero otherwise. The choices here depend only on $u$, so we need to show that each exceptional starting spelling can be charged one unit of actual excess on this binary circle. For each circle we work with one fixed orientation of its binary mask. Distinct fillings are distinct concrete circles, since the nonconstant mask of prime length 17 has no shorter period.

### One assignment per path

At each visible mask with $6\le k\le11$ ones, use the actual rule with the remaining letters

$$W_k(u)=x^{k-5}Y$$

in slot order. All these windows have the full support. Use the same $u$ across masks. At six this agrees with the earlier construction, which allows any rotation. The choices at lower lengths are unchanged.

On a circle with $7\le r\le11$ ones, a zero hole sees $W_r$ and a one hole sees $W_{r-1}$, with a fresh start at each window. Each step is forward. Two adjacent zero holes see the same spelling. For a mixed pair put the first copy of the repeated block at the one hole. A neighboring zero hole sees rotation 0 or 1, and the one hole sees rotation 0 of the shorter spelling. For adjacent one holes put the first two copies there. The shorter rotations are 0 and 1. Each of these comparisons is allowed. A different physical filling may witness each step.

A visible mask with 12 ones can occur in the tested circles only by hiding a zero on a 12-one circle. Prepending zero recovers the unique circle and hole. We may set those entries individually. The one holes already have their prescribed 11-letter choices. We describe the completion below.

### The placement test

Number the $r$ one slots cyclically. Place the start of the repeated block of $W_r(u)$ at slot $t$. The virtual choices are realized at the following holes, with indices relative to $t$ taken modulo $r$.

* For a zero hole, let $j$ be the index of the next one slot. Rotation $j$ is seen, so the decision agrees when $j\in R_r$.
* For a one hole at index $j<r-5$, deleting its copy leaves rotation $j$ of the shorter spelling. The decision agrees when $j\in R_{r-1}$.

Use $R_6=\{0,1,2,3,4,5\}$. At twelve put $R_{12}=\varnothing$ and consider only the twelve one holes. The one-hole index sets are respectively $\{0,1\}$, $\{0,1,2\}$, $\{0,1,3\}$, $\{0,1,4\}$, $\{0,1,4\}$ and $\{0,1,6\}$.

**Finite coverage statement.** For $7\le r\le11$, divide the 17 holes into three nonempty consecutive arcs in any way. There is a placement $t$ realizing at least one decision in **each** arc. At $r=12$ the same statement holds for three consecutive arcs of the twelve one holes.

[cover.mjs](cover.mjs) tests every 17-bit mask at the five indicated weights, and all $\binom{17}{3}$ cuts per mask. For each hole it stores a bit set of placements agreeing by the two rules above. Within each arc it takes the union, then checks that the three unions have nonempty intersection. The 67,926,560 partitions all pass. At twelve it checks all 220 partitions of the one holes.

[placements.py](placements.py) checks the same claim by recording just the number of ones per arc and the gaps containing required zeros. If every arc has a one, retain any one zero and its location. Otherwise retain one zero per arc without ones. The next one slot of each retained zero stays the same, and restoring deleted zeros cannot destroy coverage.

For the last layer there is also a short direct check. Of the three arcs on twelve slots, pick a longest one. Take the last slot of the arc following it as slot 0. Slot 1 lies in the third arc. Each of the two shorter arcs has length at most five, so slot 6 is in the chosen longest arc.

### Completing the 12-one circles

Lift each prescribed position at a one hole $h$ to the interval $[h+1,h+16]$ on the integer line. Between consecutive one holes these lifts are nondecreasing. Indeed we can place the first two copies of $W_{12}$ at those two slots, with any intervening zeros. Both endpoint decisions are realized because 0 and 1 belong to $R_{11}$. Forwardness on that actual stretch gives the assertion. Across a full turn the lift increases by 17.

Translate a gap to holes $0$ and $d$ with prescribed lifts $p,q$. The gap length is at most six. When $0\le q-p\le16$, use $p$ through hole $\max(0,q-17)$ and $q$ thereafter. The last hole using the first value is before $d$ and before $p$. All offsets are valid and no additional position is used.

If $q-p=17$, all other gaps have zero increase. The prescribed choices are a single position modulo 17. Here $0<p<d$. Use $p$ before hole $p$, use $p+1$ at that hole and use $q$ afterwards. This introduces just one other position. [The gap check](placements.py) verifies all 1,076 local cases.

Consequently the completed assignment is exceptional exactly when at least three distinct positions already occur at the one holes. No actual 12-letter decision has been assumed constant under any rotation.

### Charging the realized positions

Group starting spellings by the circular class of $W_r$. Different groups produce disjoint actual fillings. At a **fixed** placement the map from a starting spelling to a filling is injective. Read the letter at that slot and then read the five letters following the prescribed block. This recovers $xY$ even if the run extends beyond the block.

**Only one qualifying run.** Every starting spelling in this group induces the same binary choices on this circle through length eleven. For twelve the assertion concerns just the one holes. To see this, mark a possible start of the repeated block in the long run. All possible starts form a consecutive interval within it. Moving the start by one slot rotates the displayed spelling by one. The shorter spelling obtained by deleting the first copy also rotates by one, since the two adjacent starts use identical letters. Rotations 0 and 1 agree at both lengths where needed. The equality therefore propagates along the whole interval.

If the common assignment is exceptional, partition its successive blocks of selected positions into three nonempty consecutive groups. The sets of positions in different groups are disjoint, as the total advance makes just one turn. At twelve do this on the one holes only. By the placement test, a single placement realizes at least one position from each group for every starting spelling in this class. Each resulting filling pays at least one excess. Injectivity at that placement covers all the starting spellings.

**More than one qualifying run.** This is possible here only through length ten. We have required full rotation agreement on the longer class. The positions selected at zero holes form the same set $S$ for every actual spelling. If there are at least three, the fixed-placement injection suffices. Otherwise use the following step for each exceptional starting spelling.

* With one position in $S$, take a change between distinct positions outside $S$. There is one entry into and one exit from the single position in $S$, so the remaining number of changes is exactly the excess.
* With two positions in $S$, take a positive arrival outside $S$. There is one such arrival for each extra position.

The step has at least one one hole. If both holes are ones, put the repeated block at the first. Otherwise put it at the sole one hole. The two shorter rotations needed are among 0 and 1. This realizes the step and preserves $S$. At a given step the placement depends only on the mask and the step, so injectivity prevents double charging. Distinct eligible steps in the same filling are counted by its excess. This also covers cases where enlarging either of two different runs can produce the same longer class.

### Conclusion

The cost comparison holds at every tested level. The [earlier binary certificates](README.md#checking-the-binary-inequality) therefore still force $T$ excess on each exact three- or four-letter set. Each two-letter set forces an additional one. Adding these to the baseline gives the claimed totals. The unchanged reference table attains both. No additional search certificate is required.

## Checking a proposed rule

Run the following commands from this directory. They use Python 3.10+ and Node.js 18+ with no additional packages. See the [recorded results](placement-checks.txt) and the [underlying certificate commands](README.md#reproduction).

    python -I -B placements.py
    node cover.mjs
    python -I -B one-edit.py
    node screen.mjs --demo

[screen.mjs](screen.mjs) exports two functions. Give them a deterministic callback returning a zero-based offset from 0 through 15. Its input is an unsigned 32-bit number encoding the sixteen letters, two bits per letter with A, C, G, T mapped to 0, 1, 2, 3 and the first letter in the high bits.

* `testSupport(rule, 'ACG', 'A')` tests one exact set and anchor. List the letters of the set in ACGT order.
* `screen(rule)` tries every anchor as needed. It stops at the first failing support and returns the conflicting pairs, or returns a passing anchor for each support. A pass proves the lower bound **provided forwardness is checked separately**. A failure means the rule escapes this test. The score could still be worse than the reference.

The demo tests the one-window edit, detects a deliberately unequal pair and checks two forward rules with offsets 0 or 1. One selects offset 1 when the last letter is C. The other selects offset 1 when the last two letters agree. The first requires an alternative anchor on ACG and the second fails on ACG for every anchor.

The comparison counts in the opening table come from two enumerations. Python generates the six-letter starts, expands their first letters and joins overlapping test groups. JavaScript enumerates the lists themselves, locates qualifying runs, and compares each group of $n$ spellings with one representative using $n-1$ comparisons. For each $k$ multiply by $\binom{16}{k}$ anchor patterns. The four-letter alphabet has four three-letter supports and one four-letter support.

OpenAI Codex contributed substantially to the mathematics, implementation, verification and writing. These results concern the uniform forward-sampling model of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). The checks are local. No independent review, acceptance or priority is claimed.

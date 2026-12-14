# How much of the order can a forward sampler use?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026**

A rule picks a position in each window of 16 letters. Slide the window by one. The chosen position may stay or advance. How often must it advance, counting each string of length 17 once?

We get the exact minimum for a larger family of rules. They may distinguish **all circular orders** of the other letters after a chosen letter is removed. For many lists they can even use the starting point. The [previous result](https://github.com/bjquinn/left-to-solve-biology/tree/c452628b33552f408de15556c39298825800b67e/cyclic-order-16/) required extra agreements on lists of length four and five. Both are removed here.

| Letters | Inputs | Minimum moves under the condition below |
|---:|---:|---:|
| 2 | 131,072 | 15,423 |
| 3 | 129,140,163 | 15,193,028 |
| 4 | 17,179,869,184 | 2,021,161,878 |

This rules out a way of saving moves in the uniform model. The unrestricted four-letter interval still runs from 2,021,161,090 to 2,021,161,878. No measured speedup in a DNA index is claimed.

**Further result.** The [shorter rotation test](Placements.md) removes the length-twelve requirement in the simple condition below and reduces the checks at lengths eight through eleven. Its [screening program](screen.mjs) tests a proposed rule and its [single-window example](one-edit.py) lies outside every six-block schedule below.

## A simple sufficient condition

For each exact set of three or four letters present in a window, pick one of them as the anchor. Compare only windows having exactly that letter set and the same anchor positions. Remove the anchor and read the remaining $k$ letters in order.

Require equal offsets for two lists that are rotations of one another in these cases only.

* For $3\le k\le6$, compare all rotations.
* For $7\le k\le12$, compare rotations if at least $k-5$ consecutive letters in the circular list are identical. A run may wrap around.

For example, at length four CCGG and CGCG can give different answers. At length twelve, even CCCCGGGGTTTT and CCCGGGGTTTTC can give different answers. Neither list has seven consecutive equal letters. On all other inputs we require only forward motion, including across changes of the letter set.

### More general condition

Start with six blocks of length one. At each length from seven through twelve increase the length of one specified block by one. Fix this schedule for the given letter set. At these lengths it suffices to compare rotations of lists that can be split around the circle into those six blocks in the prescribed cyclic order, each block filled with copies of a single letter. Adjacent blocks may have the same letter. At lengths three through six keep the previous rotation condition.

Enlarging the first block six times gives the simple condition above. Enlarging each block once gives another choice. At length twelve this second choice only tests lists of six equal-letter pairs, up to rotation. The proof works for **any one** schedule per letter set. Thus a better sampler must have some exact set on which every anchor and every schedule fails.

### An optimal rule outside the previous condition

Start with the [reference table](../binary-optimum/offsets.bin) in the order A, C, G, T. Take the minimum letter of each window as zero, all others as one, and use that binary number to index the table from zero. Make the following edits. Zeros in each displayed mask are A. Fill the ones with the indicated list, reading left to right.

| Mask | List | Spellings edited | Old offset | New offset |
|---|---|---|---:|---:|
| 0000000001001110 | CCGG | all rotations | 10 | 15 |
| 0000010011111110 | CCCCGGGG | all rotations | 6 | 15 |
| 0000000001011110 | GCCTT | all rotations | 0 | 15 |
| 0011011111111110 | CCCCGGGGTTTT | just this spelling | 15 | 4 |

Choosing the minimum as anchor still works under the simple condition. The only edit to an incomplete rotation class is outside the required comparisons. The [example](example.py) checks the 18 edited windows and all 144 affected shifts. The rule stays forward, with 72 moves before and after.

For anchor A the first and third edits distinguish CCGG from CGCG and GCCTT from GCTCT respectively. Each pair was grouped by one of the old short-list comparisons. The last edit even separates two rotations with only three circular letter changes. For every other possible anchor on ACG and ACGT, [the witnesses](checks.txt) exhibit differing offsets on rotations after removing that anchor, with its positions fixed and at most six circular changes. Choosing a different anchor therefore cannot recover the earlier hypothesis.

## Proof

### Counting on circles

Put 17 letters on a circle. A hole at position $h$ reveals the next 16 letters, in order. Record the chosen absolute position modulo 17. If successive offsets are $u,v$ the advance is $1+v-u$ between 0 and 16. These advances sum to 17 around the circle. Positive advances make exactly one turn, so there is one positive arrival and one positive departure per visited position. At least two positions are visited, since a hole cannot select itself. Call a circle **exceptional** if it visits more than two. Its **excess** is the number visited minus two.

Each nonconstant circle has 17 rotations since 17 is prime. Each constant word contributes one move. The baseline on $q$ letters is therefore $q+2(q^{17}-q)/17$. The actual count adds the excesses of nonconstant circles.

Fix an exact set of $b+1$ letters with $b=2$ or $3$. Encode the anchor by zero and every other letter by one. Take each binary circle with $3\le r\le12$ ones in its least rotation. Filling the one slots, in order, with any list that uses all $b$ other letters produces a circle on the exact set. Two different fillings give different circles because the binary mask has a unique least rotation. We prove excess at least $T$ on this exact set, where $T$ counts length-six lists using all $b$ letters. These counts are $2^6-2=62$ and $3^6-3\cdot2^6+3=540$.

### A binary inequality

Use a single offset for each 16-bit window and impose forwardness on the tested circles with 3 through 12 ones. Let $s$ count distinct absolute positions selected at holes hiding a zero. Assign zero cost to any circle visiting just two positions. On an exceptional circle use the following table. Each triple gives costs for $s=1,2,\ge3$ in that order.

| Ones $r$ | Table a | Table b | Table c |
|---:|---:|---:|---:|
| 3 | 1, 1, 1 | 1, 1, 1 | 1, 1, 1 |
| 4 | 0, 1, 6 | 1, 3, 6 | 1, 3, 6 |
| 5 | 4, 10, 25 | 0, 4, 24 | 0, 25, 30 |
| 6 | 0, 15, 90 | 15, 30, 90 | 0, 30, 90 |
| 7 through 12 | 90, 90, 90 | 90, 90, 90 | 90, 90, 90 |

**One adjustment.** In table b with $s\ge4$, the costs at four and five ones are 12 and 48 respectively. Each filling then forces at least two extra positions.

For each table separately, every such binary assignment costs at least 90 in total. The [finite certificates](#checking-the-binary-inequality) establish this. In particular every exact two-letter set forces at least one extra move with no information condition at all.

### A family of paths

Give each length-six spelling unit mass. A path consists of a rotation class at each length 3 through 12 and a choice of one cost table for the whole path.

**Above six**, start with the spelling itself in six blocks. Enlarge blocks as scheduled, copying their letters. Take the resulting rotation class at each length.

**Below six**, use the [flow](flow.txt). Each row gives $b$, the table label, the least rotation $U$ of a list, a child $D$ obtained by deleting one occurrence while retaining the full alphabet, and the mass sent. Write $x_{j,D}$ for this mass at $U$ with table $j$. Missing entries are zero. For a class $U$ with $n$ distinct spellings the outgoing mass at length six is $n$. Split each starting spelling proportionally to these amounts. At lengths five and four the incoming mass equals the outgoing mass separately for each table. Split proportionally within the chosen table. Thus each path carries one table throughout and total mass is $T$.

### One binary assignment per path

Use the **same** path on all tested binary circles. For a visible mask with $3\le k\le12$ ones, place any spelling of the path's length-$k$ class into the one slots. Take the offset given by the actual rule. At least four anchors are visible and every other letter is present. The information condition makes this choice independent of the spelling.

At three ones on a circle, choose a filling from its path class with least actual excess. The zero-hole decisions already agree. Use this filling to define the decisions at one holes too. Any two-one visible mask there belongs to only one such circle and hole, obtained by prepending a one. The construction is consistent.

For $r\ge4$, zero holes see the length-$r$ class and one holes see the length-$(r-1)$ class. Each step is forward, as can be seen by realizing its two decisions in one actual filling.

* For two zero holes use any spelling of the longer class.
* For one of each, rotate the longer list to put a witnessing deletion at the one hole.
* For two consecutive one holes duplicate a letter of the shorter list at those two slots. Removing either copy recovers the shorter class. This step need only realize the two shorter decisions.

Thus every path costs at least 90. We show on each binary circle that the sum of costs weighted by path mass is at most 90 times the total actual excess of its fillings.

### Three through six ones

Fix the longer class $U$ on this circle. Its $n$ spellings all give the same zero-hole choices. At three ones, if the cheapest filling is exceptional then all $n$ are. Incoming mass is at most $90n$, which suffices.

For lengths four through six, the one-hole choices of a path depend only on its child $D$. Write $p_{j,1},p_{j,2},p_{j,3}$ for the three listed costs in the appropriate row. The following inequalities on the flow are checked exactly in [paths.py](paths.py).

**At least three zero-hole positions.** Every filling pays at least $s-2$. The path cost is at most $(s-2)p_{j,3}$, including the adjusted charges. The check is

$$\sum_{j,D}x_{j,D}p_{j,3}\le90n.$$

**Two zero-hole positions.** For each exceptional child, some one hole chooses outside those two positions. Let $h_D$ count spellings of $U$ yielding $D$ when a specified slot is deleted. Any slot gives the same count by rotation. At least $h_D$ actual fillings pay at that hole. If there are exceptional children, take the largest of their $h_D$ values, say $L$. We have at least $L$ paying fillings even if the witnesses overlap. For every possible threshold $L$ we check

$$\sum_{j,D:\ h_D\le L} x_{j,D}p_{j,2}\le90L.$$

**One zero-hole position.** Call it $p$. The excess equals the number of changes between distinct positions both different from $p$. Removing the unique positive arrival at $p$ and departure from $p$ removes exactly two moves. For each exceptional child pick one remaining change. Both holes are one holes. Let $t_D$ count spellings of $U$ with an equal pair at two prescribed consecutive slots for which deleting one copy yields $D$. By rotation this applies at the chosen step. These $t_D$ fillings realize the change. Two children cannot use the same step of the same spelling since deletion at a fixed slot has a unique result. Distinct steps count separately. The check for each child is

$$\sum_j x_{j,D}p_{j,1}\le90t_D.$$

[The second check](subsets.mjs) works in integer units of $1/200$ and tries every subset of exceptional children in the two-position case, including the empty set. It checks 116 subsets for two other letters and 1,508 for three. A linear programming search found the flow. Only the displayed rational witness and the inequalities matter for verification.

### Seven through twelve ones

Here the two relevant classes on a path depend only on its starting six-letter spelling. Thus each starting spelling has mass one, even though it was split among several shorter paths.

**Placing a prescribed pair.** Fix a pair of consecutive one slots in the circular list. For every starting spelling, form the longer list by the schedule. Rotate it to place the first two copies of the block just enlarged at the specified pair. Removing either gives the shorter class. This map from starting spellings to concrete fillings is injective. The rotation and all six block lengths are fixed in advance, so we can undo the rotation and read the first letter of each block. The map remains injective when neighboring blocks have identical letters.

For the given binary circle write $S$ for the zero-hole positions. This set depends only on the longer class. When $s\ge3$ every filling of that class pays. The placement at any fixed pair shows that there are at least as many fillings as starting spellings giving that class.

Otherwise, for each exceptional starting spelling select one step.

* When $s=1$, take a change between distinct positions both outside $S$.
* When $s=2$, take a positive arrival at a position outside $S$.

For a fixed actual filling the number of such steps equals its excess. Each selected step has at least one one hole. For two one holes place the prescribed pair at those holes. For just one, use that hole and the next one slot around the list. This realizes the selected step in a filling with exactly the same $S$. The placement depends only on the binary mask and the step, so injectivity prevents two starting spellings from charging the same step of the same filling. Summing over the steps proves the stated bound, since every exceptional path here costs exactly 90.

### Conclusion and equality

The total path mass is $T$, each path costs at least 90, and actual excess covers the integrated cost divided by 90. This proves at least 62 extra moves on each exact three-letter set and 540 on each exact four-letter set. Untested circles have nonnegative excess. For any alphabet of size $q$ satisfying the information condition on these sets, the excess is at least

$$\binom{q}{2}+62\binom{q}{3}+540\binom{q}{4}.$$

This is 65 and 794 for three and four letters respectively. On more than four letters the formula leaves larger supports uncounted.

The [binary table](../binary-optimum/offsets.bin) described above attains the bounds through four letters before any edits. The [direct count](../binary-optimum/crosscheck.mjs) enumerates all binary circles. On nonconstant masks it finds just one excess, a single extra on the class with least rotation 18725, which has six ones. On a circle with a unique minimum, one window hides it. The neighboring offsets are 0 and 15, so any replacement offset $h$ in that window gives advances $1+h$ and $16-h$, both positive. Thus using the minimum of each visible window preserves forwardness and the count. The exceptional mask has exactly 1, 62 or 540 fillings on each prescribed support of two, three or four letters. This proves equality.

**Partial information.** The proof also gives a bound if only some paths work. Fix any anchor and schedule. Discard every path containing a rotation class on which the required agreement fails at any anchor mask. Every remaining path still gives a valid assignment. Its charge is covered by the same inequalities since deleting paths only reduces the mass charged to each edge or starting spelling. The excess on the exact set is at least the surviving mass rounded up. In particular, if the tests through six all hold and only $d$ of the six-letter spellings ever reach a failed comparison above six, the excess is at least $T-d$.

### How much can failed comparisons cost?

Suppose the tests through six all hold for some anchor. For $7\le k\le12$ consider all rotation classes using the other letters of the exact set, with $\ell\le6$ changes around the circle. Count a class as failed if its spellings have different offsets for **any** one fixed pattern of anchor positions. Count the class only once even if several patterns fail. Give the class weight

$n\,\frac{\binom{6}{\ell}}{\binom{k}{\ell}},$

where $n$ is its number of distinct spellings. If the sum of failed weights is $B$, the excess on this set is at least $T-\lfloor B\rfloor$.

For example, suppose all failures among these lists occur at length 12 with exactly six changes. Each failed class then weighs at most $12/\binom{12}{6}=1/77$. **As many as 76 failed classes on each set still allow no saving.** This count concerns entire rotation classes across all anchor patterns. A [separate routing argument](Routing.md) improves 76 to 145 for three-letter sets and 191 for four-letter sets in this example. It also gives a test for failures confined to any one length above six with exactly six changes.

To see why, randomize the schedule by enlarging a block with probability proportional to its current length. Conditional on the current spelling and blocks this duplicates a uniformly chosen occurrence. Rotate the result uniformly for the purpose of counting spellings. This has the same distribution as rotating uniformly before duplication and choosing a uniform adjacent pair of output slots for the two copies. Both procedures choose a uniform occurrence and put its copies at a uniform circular location.

Every length-six spelling starts with mass one. At length $k$ a specified spelling with $\ell$ changes can be made at precisely $k-\ell$ out of $k$ sites, the equal adjacent pairs. Each valid site recovers a unique shorter spelling with the same number of changes. The new mass per spelling is the previous one times $(k-\ell)/k$. Iterating gives the stated weight after multiplying by $n$. The [weight check](weights.py) verifies it with exact fractions and counts the spellings independently by choosing change locations and assigning letters to runs.

The expected mass of paths discarded for any failure is at most $B$ by summing over failed classes. Some schedule loses at most that much. Apply the partial bound and round up. In particular this argument allows failures outside the selected schedule as well as occasional failures within it.

## Checking the binary inequality

We rule out a budget of 89 for each of the three tables. The [Python reader](obstruction.py) and [JavaScript reader](replay.mjs) reconstruct the clauses separately. The implication needed for the proof is that any forward assignment of cost at most 89 would satisfy them with suitable auxiliary values.

1. Give each binary window nested thresholds for offsets at least 1 through 15. On every tested step, threshold $j\ge2$ implies threshold $j-1$ in the next window. Exact offsets imply flags for visited positions. If positions $h$ and $p$ are visited and distinct, the window hiding $h$ must select $p$ whenever there are only two visited positions. Impose this implication unless the circle has its exception flag $G$ set. At seven through twelve ones no exception is possible under the budget.
2. At three through six ones set $G$ on exceptional circles and charge the first listed cost. At four through six ones set $H$ on exceptions with $s\ge2$ and add the difference between the second and first costs. At four and five ones set $P$ if $s\ge3$ and add the difference between the third and second costs. In table b only, at four and five ones set $Q$ if $s\ge4$ and add the entire third cost again. Each later flag implies the preceding one. At six ones, $s\ge3$ alone would cost at least 90.
3. At four through six ones use 17 marks to record the positions selected at zero holes. If the highest flag at four or five ones is set ($Q$ where available, otherwise $P$), the auxiliary marks may all be empty. Otherwise the exact selections force marks. For $0\le j\le14$, carry prefix flags for a mark through $j$ and two through $j+1$. A first flag and a mark at $j+1$ force the second. A second flag with $G$ forces $H$. Include pairs ending at 16 separately, using a mark at 15 or the first flag through 14. A second flag and a further mark at $j+2$ are forbidden except in the rows with $Q$. There they force $P$ and a third prefix flag through $j+2$. Carry that flag forward and forbid a fourth mark at $j+3$ when in range.
4. A weighted counter records thresholds 1 through 89 in each prefix of the items. Copy reached thresholds to the next row, add the item's cost when its flag is set and forbid overflow. Actual prefix costs satisfy these requirements under the proposed budget.

Each file ending in `-used.gz` contains one byte per original clause. The proof uses just the clauses marked 1. A contradiction from this subset also rules out all the original clauses together. Each corresponding proof file contains lines of signed literals ending in zero. The readers negate a proposed line, propagate forced choices and require a conflict. They can stop as soon as a permanent contradiction is reached. Glucose produced the search proofs. Replay needs no search.

| Table | Variables | Generated clauses | Retained | Proof lines |
|---|---:|---:|---:|---:|
| a | 1,442,734 | 9,475,642 | 933,528 | 40,203 |
| b | 1,495,654 | 9,607,662 | 707,685 | 16,917 |
| c | 1,442,734 | 9,488,382 | 386,370 | 13,005 |

## Reproduction

Run from this directory in the checkout or the circular-order download. Use Python 3.10+ and Node.js 18+. The first two checks verify the downward flow. The first program also checks every pair placement for two schedules. The weight and routing checks cover the additional failure bounds. The [encoding audit](audit.py) checks the generated costs, prefix clauses and zero-hole marks, including all nonempty subsets of the 17 positions before applying the cost limit. The example and the last command use the neighboring reference table.

    python -I -B paths.py
    node subsets.mjs
    python -I -B weights.py
    python -I -B routes.py
    python -I -B audit.py
    python -I -B example.py
    node replay.mjs a
    node replay.mjs b
    node replay.mjs c
    python -I -B obstruction.py a --native
    python -I -B obstruction.py b --native
    python -I -B obstruction.py c --native
    node ../binary-optimum/crosscheck.mjs

The faster Python option uses python-sat for propagation. Omit `--native` to use just the standard library. The readers are alternatives. See [checks.txt](checks.txt) for recorded runs.

This supplement concerns the forward sampling model of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). OpenAI Codex contributed substantially to the mathematics, search, implementation, verification and writing. These are local checks. No independent review, formal acceptance or priority is claimed.

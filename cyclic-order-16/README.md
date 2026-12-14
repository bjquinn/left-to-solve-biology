# What if the sampler sees the other letters in circular order?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

**Update.** The [later proof](../circular-16/) removes the two short-list comparisons and weakens the conditions at longer lengths. This earlier argument and its certificate remain available below.

Choose one position from every sixteen-letter window. As the window moves right one step, the selected position may stay still or move right. Count the shifts on which it moves. All length-17 inputs have equal weight.

[Earlier work](../histogram-16/) allowed all the positions of a designated letter and the counts of the others. Here a sampler can also use the order in which those other letters appear, under the comparisons below. For example, after deleting A the lists CCCCGGGG and CGCGCGCG have the same counts. The new condition allows the rule to distinguish them. It treats CCCCGGGG and CCGGGGCC alike if the positions of A agree.

**The minimum is still 2,021,161,878 moves on the $4^{17}$ possible DNA inputs.** On three letters the corresponding answer is 15,193,028. These results hold under the following condition. The [unrestricted four-letter interval](../README.md) still has width 788.

## Information available to the sampler

For each set of three or four letters choose an anchor in the set. Different sets may use different anchors. Compare only windows with exactly this set of letters and exactly the same positions of the anchor. Delete the anchor occurrences and read the remaining list left to right. Let $k$ be its length.

* Between 3 and 12 entries inclusive, if there are at most six changes of letter around the list, require equal outputs for lists that are rotations of each other. Count the edge back to the start.
* At length four require equal outputs whenever all letter counts agree.
* At length five there is one additional comparison on four-letter supports. Suppose one letter in the list occurs once and the other two occur twice each. If the two circular neighbors of the singleton are different, group together all such lists with the same singleton letter. Require equal outputs within this group.

On all other windows we need only forwardness. At lengths three through six the change-count limit is automatic. For example, at five entries with G the singleton, GCCTT and GCTCT are grouped together, while GCTTC remains in its own rotation class.

A better rule must therefore have some set on which **every** possible choice of anchor violates one of these comparisons.

### A rule the earlier theorem did not cover

Start with the [reference rule](../binary-optimum/) in the order A, C, G, T. On the mask 0000010011111110 use A for the zeros. Fill the ones with any rotation of CCCCGGGG. Change the answer on these eight windows from offset 6 to 15. Use the reference on all other windows.

The [example](example.py) checks every affected shift. No two changed windows are adjacent. Among the 64 distinct incident shifts there are 32 moves before and 32 after, all forward. Our condition holds by choosing the minimum as anchor for each set. The modification is constant on the whole rotation class. For each possible anchor on the set A, C, G the example finds two windows agreeing on the anchor positions and all letter counts, yet giving different offsets. See the [recorded witnesses](checks.txt).

## Proof

For each circular word of length 17, let the hole at position $h$ reveal the following sixteen letters in order. Write $g_h$ for the absolute position selected, reduced modulo 17. Consecutive offsets $u,v$ give an advance $1+v-u$ between 0 and 16. The advances add to 17. Positive advances complete a single turn, so each visited position is entered by exactly one positive advance. At least two positions are visited. Call the number beyond two the excess.

Nonconstant words have 17 different rotations because 17 is prime. A constant word contributes one move. The baseline on $q$ letters is therefore $q+2(q^{17}-q)/17$. On each two-letter set the [binary obstruction](../counterexample-16-1/) forces excess at least one.

Fix one exact support of size $b+1$ with $b=2$ or $3$. Mark its anchor by zero and all other letters by one. Use only binary circles with $3\le r\le12$ ones and take the least rotation of each. Filling the ones in order with a word containing all $b$ other letters produces one concrete circle. Different fillings give different circles. We will prove excess at least $T=62$ if $b=2$ and $T=540$ if $b=3$ on this support. Untested circles have nonnegative excess.

### A common path for all binary circles

Give unit mass to each length-six list containing all $b$ other letters. There are $T$ such lists. Regard each as a circular list up to rotation. A class therefore has mass equal to its number of distinct linear spellings. Starting from this distribution, build a random path of lists at lengths 3 through 12. All expectations below are multiplied by $T$.

**Going down**, take one deletion at each step. Use the classes from the comparisons above. At four entries each class is a count vector. At five, the extra grouping applies to lists such as GCCTT and GCTCT. All classes are closed under rotation. The [path calculation](paths.py) chooses how much mass to send along each deletion from length six to five. From lengths five and four it splits the mass equally between distinct child classes that can be obtained by deleting one of two identical consecutive letters. For two non-anchor letters at length five use only deletions of the majority letter. All deletions preserve the set of letters.

**Going up**, duplicate a uniformly chosen occurrence next to itself, retaining the circular order. Do this successively from length six through length twelve. The number of changes around the circle never increases.

Use one path for every binary mask at once. Assign an offset to each visible mask with $k$ ones between 3 and 12 using the actual rule with the path entry of length $k$. The assignment is well defined by the information condition. In particular every tested window with at least three ones can be filled with the whole support, since at least four copies of the anchor remain visible and the path entries use all other letters. When a binary circle has three ones, use a concrete filling of the prescribed rotation class with least excess for that circle. Its zero-hole choices already agree. Each two-one window at a one hole occurs only on the circle obtained by prepending a one to it, so this completes the assignment consistently.

On a tested circle with $r\ge4$ ones a hole at zero sees the path entry of length $r$, and a hole at one sees the entry of length $r-1$. Each step is forward. Indeed for two zero holes the same filling works. When one hole hides zero and the other hides one, rotate a witnessing list to put the deleted or duplicated occurrence at the one hole. For two adjacent one holes we can take any spelling of the shorter entry and duplicate an occurrence, placing the equal copies at these two holes. Removing either gives the same shorter entry up to rotation. This last filling need only realize these two windows.

### The finite binary bound

Let $s$ count the distinct positions selected at zero holes of the binary circle. If the binary assignment visits only two positions, charge zero. Otherwise use these costs.

| Ones $r$ | $s=1$ | $s=2$ | $s\ge3$ |
|---:|---:|---:|---:|
| 3 | 1 | 1 | 1 |
| 4 | 1 | 1 | 6 |
| 5 | 4 | 9 | 25 |
| 6 | 0 | 30 | 90 |
| 7 through 12 | 90 | 90 | 90 |

Every forward assignment on these circles has cost at least 90. The [certificate argument](#checking-the-certificate) below establishes this finite statement. In particular a six-one exception with just one position at zero holes is **free** in this test. We will compare expected cost divided by 90 with actual excess, separately on every binary circle.

### Three through six ones

For a list class $V$, let $n$ count its linear spellings, $m$ be its path mass and $x_D$ the mass sent to a child $D$. On the given binary circle place each spelling into the one slots in order. This gives $n$ concrete circles. Each zero-hole choice agrees across them, even if the cut starts at a different point on the list.

At three ones, the path takes a cheapest filling. If it is exceptional, all $n$ fillings pay. The check $m\le90n$ suffices. At four, five or six ones, when $s\ge3$ every filling pays. For these cases the bounds on $m/n$ are respectively $15,18/5,1$. Each bound times the corresponding table entry equals 90.

For $s=2$ an exceptional child $D$ selects a third position at some one hole. Let $h_D$ be the number of spellings in $V$ that yield $D$ on deleting a specified slot. The number does not depend on the slot, by rotation. At least $h_D$ circles realize the third choice and pay. We can take the maximum of these bounds over exceptional children.

* At lengths four and five the checks give $90h_D\ge m$ and $90h_D\ge9m$ respectively for every child used. A single exceptional child thus covers the full cost even if all children are exceptional.
* At six, call a deletion single if just one of the six slots in a representative spelling yields this child. It has $h_D=n/6$. All other child classes reached have $h_D\ge n/3$. The total mass on single deletions is at most $n/2$. If only single deletions are exceptional, their cost divided by 90 is at most $(30/90)(n/2)=n/6$. Otherwise $n/3$ suffices.

For $s=1$ the six-one cost is zero. At four or five ones let $p$ be the position selected by every zero hole. On any forward circle with this property the excess equals the number of steps changing between two different positions **both different from** $p$. Indeed, each visited position has exactly one arrival and one departure by a positive advance. Excluding the arrival at $p$ and departure from $p$ subtracts precisely two moves.

Consequently, on an exceptional path with child $D$ we can choose a step with distinct endpoints both different from $p$. The corresponding holes must be adjacent one holes because any zero hole would select $p$. Let $t_D$ count the spellings in $V$ with an equal pair at specified consecutive list slots whose deletion of either copy gives $D$. These $t_D$ fillings realize both decisions on the chosen step. Charges for different children add. Different steps count separately, and the same step in a fixed filling cannot realize two different child classes by deleting the same slot. The checks give $90t_D\ge x_D$ at four and $90t_D\ge4x_D$ at five. This accounts for every row through six.

### Checking the short paths

[paths.py](paths.py) works with whole classes, using integer and rational arithmetic. To obtain the six-to-five flow, connect a source to every six-class with capacity its number of spellings. Connect that class to all its possible five-classes by deleting one occurrence without losing a letter. Route all single deletions from it through one additional edge with capacity half its number of spellings rounded down. Connect each five-class to the sink with capacity $18/5$ times its number of spellings. Repeatedly augment along paths with positive residual capacity.

Divide outgoing amounts by the mass at each reached class to obtain its transition probabilities. Only the returned amounts matter. The program independently checks that all source mass is used, that each positive amount goes to an actual deletion, that the single-deletion limits hold and that every inequality above holds. The graph has 12 six-classes for two other letters and 91 for three. The flows send 62 and 540 units respectively. [Recorded results](checks.txt) give the counts at each stage.

### Seven through twelve ones

Here a path edge is a shorter circular word $D$ and its extension $W$ by duplication. Spread a class’s mass equally over its distinct spellings. Every spelling at length six has mass one.

**Fixed-site identity.** At any specified adjacent pair of slots in the longer list we can generate the same distribution of edges $(D,W)$ by taking a uniformly rotated spelling of $D$ and duplicating the letter at that prescribed site. Indeed a uniform rotation brings a uniform occurrence to the site, even for a periodic list. Removing one of the prescribed copies recovers the starting spelling, so no two starting spellings give the same output. If all starting spellings have mass at most one, the mass placed on any resulting spelling by this procedure is at most one. Averaging over sites gives the rotation-invariant distribution on the longer spellings. This proves the mass bound at each level by induction.

For a fixed binary circle, write $S$ for the positions selected at zero holes. The set depends on $W$ alone. If $s\ge3$, all actual fillings of this class pay, covering its entire mass. Otherwise take just one step for each exceptional edge.

* With $s=1$, take a change with both ends outside $S$, as above.
* With $s=2$, take a change arriving at a position outside $S$. There is one such arrival per extra position.

Each chosen step has at least one one hole. For two one holes put the duplicated pair there. With just one, put one copy at that hole and the other at the next one slot in circular list order. This realizes the step and its zero-hole set. For a fixed step the placement site depends only on the mask and the step. By the fixed-site identity, each actual spelling receives at most unit mass for this step, even after summing over the paths that chose it. For a fixed spelling the number of eligible steps equals its excess in either case. Summing over the steps bounds the total mass of exceptional edges by actual excess.

### Conclusion

Every path costs at least 90. Total mass is $T$, and the comparison bounds the integrated cost divided by 90 by the actual excess. This gives 62 extra moves per exact three-letter set and 540 per exact four-letter set. The four-letter lower bound above the baseline is

$$\binom42 + 62\binom43 + 540 = 794.$$

On three letters the excess is at least $3+62=65$. The [reference table](../binary-optimum/) attains both bounds by the [same count of fillings](../histogram-16/README.md#conclusion-and-equality). Its sole exceptional binary mask has six ones. Restricting to a fixed minimum and all other letters present gives exactly the required assignments.

## Checking the certificate

The [Python reader](obstruction.py) and [JavaScript reader](replay.mjs) build 9,459,122 clauses. The [mask](used.gz) retains 735,817 of them, and the [proof](proof.gz) contains 19,228 lines. For each deduction, assume its negation and propagate forced literals until a contradiction. The final contradiction excludes the proposed budget. Glucose found the proof. Neither reader needs Glucose to replay it.

The construction is a variant of the [letter-count certificate](../histogram-16/README.md#why-every-path-costs-at-least-90).

1. Use nested offset thresholds 1 through 15 on every sixteen-bit window. On each tested circle an offset at least $j\ge2$ implies at least $j-1$ in the next window. Exact offsets force visited-position flags. With only two positions visited, the hole hiding either must select the other. Impose those implications except on circles with an exception flag $G$. Seven through twelve ones never allow this flag under a budget of 89.
2. At three through six ones flag exceptional circles with $G$ at costs 1, 1, 4, 0 respectively. On exceptional five- and six-one circles with at least two positions at zero holes set $H$ at extra costs 5, 30. At four and five ones set $P$ if at least three positions occur at zero holes, adding 5, 16. At six ones three positions are already impossible under the budget. Require $H$ to imply $G$, and $P$ to imply $H$ where present or $G$ otherwise.
3. At four through six ones mark positions selected at zero holes, except that when $P$ is set all these auxiliary marks can be empty. For $j=0,\ldots,14$ prefix flags record at least one mark through $j$ and at least two through $j+1$. Carry the flags forward. A first flag and a mark at $j+1$ force the second. A second flag forbids a mark at $j+2$ and, together with $G$, forces $H$ where applicable. To include pairs ending at 16, also test a mark at 16 together with either a mark at 15 or the first flag through 14.
4. A weighted prefix counter tracks total cost up to 89, including the zero-cost flags. Each new row copies reached thresholds and adds the item's weight when the item is set. Overflow is forbidden. Actual selections and actual sums would satisfy all constraints under the hypothetical budget. This direction suffices for the contradiction.

## Reproduction

Run from this directory in a checkout or the full research package. Use Python 3.10+ and Node.js.

    python -I -B paths.py
    python -I -B example.py
    node replay.mjs
    python -I -B obstruction.py --native

The faster Python option uses python-sat for propagation. Omit `--native` to use the standard library alone. The reference binary file is needed for the example. See [checks.txt](checks.txt).

This supplement concerns the forward sampling model of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). No measured speedup on real data is claimed. OpenAI Codex contributed substantially to the mathematics, search, implementation, verification and writing. The checks are local. We claim no independent review, formal acceptance or priority.

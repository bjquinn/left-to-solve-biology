# Does counting every letter help at width 16?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

Research supplement to [When the necklace bound fails for forward sampling](../Forward-Sampling.pdf). The checks are local. This result is separate from the eight Left to Solve submissions.

A window covers 16 consecutive letters. Pick a position in it, then shift the window one step. The selected absolute position must stay put or move right. A move costs one, no matter how far it goes. The aim is to minimize moves when all 17-letter inputs are equally likely.

**Theorem.** A rule that sees the count of every letter and all positions of one designated letter cannot beat the [64 KiB table](../binary-optimum/). That table does not even need the additional counts. The designation can depend on the set of letters present. The precise, more general condition below allows unrestricted behavior on many windows.

| Letters | Lower bound from rotation classes | Exact minimum under the condition | Number of inputs |
|---:|---:|---:|---:|
| 2 | 15,422 | 15,423 | 131,072 |
| 3 | 15,192,963 | 15,193,028 | 129,140,163 |
| 4 | 2,021,161,084 | **2,021,161,878** | 17,179,869,184 |

For example, a rule can switch behavior according to whether there are more Cs than Gs, even if both are present and A is the designated letter. The [previous support result](../support-16/) required agreement even across changes of the counts on tested windows.

For unrestricted rules on four letters the possible saving is still **0 to 788 moves**. We obtain a necessary condition for any saving. For some set of three or four letters, **every** choice of designated letter must admit two windows having the same letter counts and the same positions of the designated letter, yet giving different offsets. The pair may differ with the designation. In other words, the arrangement of the other letters must sometimes matter even after fixing all the counts.

[A second result](Switches.md) finds the exact largest number of independent changes to the published table that preserve its score. It also gives [an example](Switches.md#a-small-example) using the counts in a way the earlier support test excludes.

The [circular-order supplement](../cyclic-order-16/) allows extra information about the ordering of the remaining letters. It includes an optimal example that fails the condition below for every anchor on one support.

## Precise condition

The support of a word is the set of letters in it. For each support S with at least three letters, choose a single anchor in S. Whenever two 16-letter windows

* have exactly this support and identical counts of each letter,
* contain the anchor between **4 and 13 times** inclusive, and
* place all its copies at the same positions,

require identical outputs. Elsewhere require only forwardness. No consistency between the anchor choices on different supports is needed.

## Counting circles

This is the forward model of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). On a circular word of length 17 let a hole at h reveal the next sixteen symbols in order. If consecutive offsets are u and v, the advance is $1+v-u$. Each advance is between 0 and 16. All 17 advances add to 17. The number of positive advances equals the number of distinct absolute positions selected, since successive positive advances make one turn without an earlier return. At least two are required. A circle paying more than two is exceptional.

Nonconstant circles have 17 distinct rotations. The constants each cost one in the count of distinct inputs. Thus for q letters the baseline is $q+2(q^{17}-q)/17$. Count any moves beyond this as excess. Separate the circles by their exact supports. On each two-letter support [the binary certificate](../counterexample-16-1/) forces at least one excess move.

Fix a larger support and put $b=|S|-1$. The goal is at least $T=62$ excess moves when b is 2 and $T=540$ when b is 3. Encode the anchor by 0 and all other letters by 1. A nonconstant mask circle with r ones has a unique least rotation. Fill those r slots with the b other letters, all present. For given positive counts $c=(c_1,\ldots,c_b)$ adding to r there are

$$N(c)=r!/\prod_j c_j!$$

distinct fillings in this orientation, all representing different circles. The same formula permits zero entries. We use only $3\le r\le12$ in the lower bound.

## A path of counts

One cannot simply assign an offset to a mask. Removing different letters can leave different counts. Instead, construct a random path of positive count vectors $C_3,\ldots,C_{12}$ where $C_r=C_{r-1}+e_j$ for a single letter j at each step. **Use the same path on all binary circles.** The randomness is for the proof alone.

1. At six slots sample a uniform filling that uses every other letter at least once. Its counts have probability $N(c)/T$, since there are exactly T such fillings.
2. Work downward to three. At counts c remove one copy of letter j with probability proportional to $c_j(c_j-1)$. For a permutation of (1,2,3) instead use weights (0,7,13) in the corresponding order.
3. Independently given $C_6$, work upward to twelve. Sample one of the current slots uniformly and duplicate its letter.

Call $m(c)=T\Pr(C_r=c)$ the mass of c, and put $x_j=T\Pr(C_r=c,C_{r-1}=c-e_j)$ when c is understood. Each positive flow has $c_j\ge2$. The masses at each level sum to T.

For a fixed path give every visible mask with k ones, $3\le k\le12$, the actual rule's offset on **any** filling with counts $C_k$. There are $16-k$ anchor copies, so the hypothesis makes this well-defined. At a zero hole on a circle with r ones use counts $C_r$ and at a one hole use $C_{r-1}$.

For $r\ge4$ these binary selections are forward. For each pair of adjacent holes realize the step by a filling with total counts $C_r$ putting the added letter j at each of these holes that is a one. There are at least two copies if both are ones. Different steps can use different fillings. When $r=3$, use a cheapest actual filling with counts $C_3$ for the entire circle. Its zero-hole choices agree with the assigned offsets. Each visible mask with only two ones occurs on just one tested circle, obtained by inserting a hidden one in front of it. No conflicting assignment can occur.

## How much a binary exception costs

Let s be the number of distinct absolute positions selected when the hole is at a zero. Give a nonexceptional circle cost zero. For an exceptional binary circle use these integer costs.

| Ones r | s = 1 | s = 2 | s ≥ 3 |
|---:|---:|---:|---:|
| 3 | 1 | 1 | 1 |
| 4 | 1 | 1 | 6 |
| 5 | 4 | 9 | 25 |
| 6 | 16 | 55 | 90 |
| 7 through 12 | 90 | 90 | 90 |

We show that on each mask circle the **expected** cost multiplied by $T/90$ is at most the actual excess over all its fillings. Fix counts c. At zero holes the chosen positions do not vary among these fillings.

* **Three slots.** If even the cheapest filling is exceptional, all $N(c)$ fillings pay. It suffices that $m(c)\le90N(c)$.
* **Three or more positions at zero holes.** Every filling pays. It suffices that the last column times $m(c)$ is at most $90N(c)$.
* **One or two positions at zero holes.** Let J be the set of increments j of positive flow that give an exceptional binary circle for these counts. The binary costs depend only on c and j. Fix one position p selected at a zero hole. For each j in J take two further selected positions, distinct from p and each other. At most two one holes need to be assigned letter j to reproduce those selections. To add these bounds over j, we need disjoint sets of paying fillings. The next paragraph explains how to get them.

When $s=1$, position p itself is a one slot, since no hole can select itself. The selection at hole p differs from p. For each j in J use that selection as the second position and choose one further one hole giving a third position. Require j at both p and this further hole. When $s=2$, fix an arbitrary one slot in common for all j, and also require j at a one hole selecting a third position. If they coincide, require j at any other one slot as well. In both cases there are $N(c-2e_j)$ paying fillings per j. Different j prescribe different letters at the common slot. A sufficient inequality for each such j is therefore

$$\text{cost}\cdot x_j\le90 N(c-2e_j).$$

For $s=2$ at levels 4 through 6 we use a stronger test. Only the single one hole selecting a third position has to receive j. Take the union of these events over J. For each j in J choose a witness slot $h_j$. The number of fillings with letter j at $h_j$ for **at least one** j must be at least $\text{cost}\cdot\sum_{j\in J}x_j/90$. The check takes the minimum over all choices of the slots, including coincidences. There are at most three witnesses.

### Checking the inequalities

[weights.py](weights.py) checks all small cases by exact fractions. Here are the floors of the tightest allowable costs for each type at each small level, minimizing over counts and both alphabet sizes.

| Ones | Two specified slots | Union of one-slot events | All fillings |
|---:|---:|---:|---:|
| 3 | — | — | 1 |
| 4 | 1 | 3 | 6 |
| 5 | 5 | 15 | 25 |
| 6 | 17 | 57 | 90 |

As a second check, [audit.py](audit.py) enumerates the actual letter strings and every possible assignment of the witnesses at these levels. The special weights at (1,2,3) balance the two count types at level 5. For three non-anchor letters the masses at (1,1,3) and (1,2,2) are 72 and 108, giving exactly 25 units in both cases when all fillings pay.

Above six, induction gives $m(c)\le N(c)$. Indeed, for $d=c-e_j$ the upward rule gives

$$x_j=m(d)d_j/(r-1)\le N(d-e_j)=N(c-2e_j).$$

Also $\sum_{j:c_j\ge2} N(c-2e_j)\le N(c)$ by counting strings whose first two letters agree. This proves both required bounds at cost 90. Summing over all masks proves the asserted expected-cost inequality.

## Why every path costs at least 90

The remaining finite claim is about binary variables only. A consistent assignment of offsets on the tested circles, forward within each of them, must pay at least 90 units under the table above. Otherwise we could satisfy the Boolean clauses below. [obstruction.py](obstruction.py) derives a contradiction by reverse unit propagation. [replay.mjs](replay.mjs) generates the same constraints a second way, using rotated strings and explicit arrays.

* Every 16-bit window u gets fifteen nested thresholds $f(u)\ge j$ for $1\le j\le15$. Set these from the proposed offsets. A shift to v requires $f(u)\ge j\Rightarrow f(v)\ge j-1$ for $2\le j\le15$.
* On each nonconstant 17-bit circle with three through twelve ones, flag every absolute position selected by any hole. The clauses force the flag for an exact offset. If the circle has just two selected positions h and p, the hole at h must choose p. For every distinct ordered pair of flagged positions impose that implication, except on a circle granted the exception flag G. This leaves levels seven through twelve with no exceptions, as a single one would already cost 90.
* At levels three through six set G exactly on exceptional circles, with respective costs 1, 1, 4 and 16. For levels five and six set H when G holds and at least two positions are selected at zero holes, adding 5 and 39 respectively. At levels four and five set P when at least three positions are selected at zero holes, adding 5 and 16 respectively. Require H to imply G, and P to imply H where available or G otherwise. Level six cannot have three positions selected at zero holes under this budget.
* At levels four through six mark the positions selected at zero holes unless P is set. If P is set, leave these auxiliary marks empty. For each $j=0,\ldots,14$ use two prefix flags recording at least one mark through j and at least two through $j+1$. Propagate both along the list, require the second from the first and a mark at $j+1$, and forbid the second with a mark at $j+2$. When G holds the second implies H at levels five and six. These implications suffice for the proof. They do not need to detect a second mark occurring only at position 16.
* A weighted prefix counter enforces total cost at most 89. Each entry records that cost so far is at least t for $1\le t\le89$. The next entry inherits previous thresholds, adds the weight of an active flag to each reached threshold and starts all thresholds up to its own weight. Overflow is forbidden. Actual partial sums satisfy every one of these clauses under the assumed budget.

In particular, only the implication from a hypothetical cheap path to a satisfying assignment is needed. The checker rebuilds 9,475,138 clauses, keeps a subset selected by [used.gz](used.gz), and checks each deduction in [proof.gz](proof.gz) by assuming its negation and propagating to a conflict. An empty clause or contradiction among permanent consequences ends the proof. The mask and proof are data. Neither is trusted to assert deductions.

## Conclusion and equality

Every path costs at least 90. The expected-cost inequality gives actual excess at least T on this exact support. Adding over the four-letter alphabet gives

$$\binom{4}{2} + 62\binom{4}{3} + 540 = 794.$$

For three letters the corresponding sum is $3+62=65$. The [published table](../binary-optimum/) takes the smallest letter as anchor. Its only exceptional mask circle has six ones and costs one extra. Each assignment of those ones using all other letters gives a different exceptional circle. There are exactly 1, 62 and 540 such assignments on each support of size two, three and four respectively. When a unique minimum is hidden the neighboring choices remain pinned, so the two incident moves are charged regardless of the replacement choice. This attains every bound simultaneously.

## Reproduction

From this directory run the following with assertions enabled. Python 3.10 or later and Node.js suffice, without a network connection or an installed SAT solver. The second command reads the neighboring binary table. Either of the last two commands verifies the finite contradiction. The [independent changes](Switches.md) have two additional checks. The Python version can take several minutes. See [repeat probabilities](Repeat.md) for the exact effect of changing these decisions on a correlated source.

    python -I -B weights.py
    python -I -B audit.py
    python -I -B obstruction.py
    node replay.mjs

See [local results](checks.txt) and the [original binary exclusion](../counterexample-16-1/). The search used Glucose through python-sat. The retained proof was shortened by tracing the causes of conflicts. The work used extensive OpenAI Codex assistance in reasoning, code, testing and writing. No independent review or priority is claimed.

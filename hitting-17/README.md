# The smallest universal hitting set at the counterexample

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research supplement to [Working draft 5](../Forward-Sampling.pdf) · 13 December 2026**

Mark a fixed collection of 17-letter words. Every string of length 32 must contain at least one marked word. How few words can we mark?

On DNA the answer is **2,021,161,084** out of $4^{17}$. This is exactly the count that our [counterexample](../counterexample-16-1/) makes impossible for a forward sampler. The gap answers a question suggested by [Kille et al., Corollary 6 and Section 5.1](https://curiouscoding.nl/papers/sampling-lower-bound.pdf#page=6). Their implication from a forward scheme to a universal hitting set works in one direction. At these parameters the two minimum counts differ.

| Alphabet | Minimum number of marked 17-letter words | Minimum changes of a forward sampler choosing one letter from sixteen |
|---|---:|---:|
| Two letters | 15,422 | 15,423 |
| Four letters | 2,021,161,084 | 2,021,161,090 to 2,021,161,878 |

The [membership file](flags.bin) uses **16 KiB** on every alphabet. Each word can be tested separately. For instance, fifteen T's followed by A and then sixteen T's has sixteen starts for a 17-letter word. Only the last one is marked. Removing the last T gives an unmarked stretch of length 31. The coverage guarantee is sharp.

This is a set of words for a coverage test. It can identify positions to store when an index needs one match in every such stretch. The test alone gives no timing, memory, search accuracy or biological performance result. Its counts use directed strings. Reverse complements have not been identified.

## 1. Exact result

Let $q\ge2$ be the size of a finite ordered alphabet. A $(w,n)$ universal hitting set (UHS) contains some length-$n$ substring of each word of length $n+w-1$. Here $n$ is the length of a **tested word**. For a forward sampler the same $n=w+k$ is a transition length and $k$ is the sample length.

**Theorem.** The minimum size of a $(16,17)$ UHS is

$$
U_q=q+2(q^{17}-q)/17.
$$

One explicit set attains this minimum simultaneously on every rotation class. For independent letters with common probabilities $p_a$, its probability of a hit at any one specified position is minimum and equals

$$
\frac{2}{17}+\frac{15}{17}\sum_a p_a^{17}.
$$

More generally it minimizes hit probability under any law on 17-letter words invariant under cyclic rotation.

**Lower bound.** Repeat a word of least period $d$ indefinitely. Each run of $w$ consecutive starts must contain a mark, so there are at least $\lceil d/w\rceil$ marks among its $d$ distinct rotations. At prime length 17 the constants need one mark each and every other class needs two. This gives $U_q$. Probabilities constant on the members of each class preserve the argument. Under independent common frequencies the total mass of constants is $\sum_a p_a^{17}$.

**Comparison with forward sampling.** In a forward scheme a change costs one mark on its transition word. Sixteen consecutive transitions cannot all be free because the chosen relative index would decrease sixteen times in a row from at most fifteen. Thus its changed words form a UHS, as in [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). The [earlier infeasibility certificate](../counterexample-16-1/run.py) forces at least one extra change on each two-letter restriction. The offending nonconstant classes for different unordered pairs are disjoint. Consequently every forward sampler has at least $U_q+\binom q2$ changes. This is a strict separation for every $q\ge2$, also strict in probability for every independent common distribution with at least two letters of positive probability. The [binary optimum and four-letter upper bound](../binary-optimum/) give the other side of the table.

## 2. Seven changes to a binary set

Use the first bit as the most significant. For the [original binary table](../binary-optimum/offsets.bin) $F$, mark the binary integer $x$ of length 17 if

$$
F(\lfloor x/2\rfloor)\le F(x\bmod 2^{16}).
$$

This tests a change because the original table is forward. Change the following memberships to get the new set $B$.

| Operation | Integers |
|---|---|
| Delete | 37522, 75042, 37520, 75043 |
| Add | 42148, 9380, 103057 |

Equivalently read bit $x\bmod8$ of byte $\lfloor x/8\rfloor$ of [flags.bin](flags.bin), numbering bits from least significant at zero. The file is sufficient on its own. For a 17-letter word **put zero at each occurrence of its smallest letter and one elsewhere**, then test the resulting integer. The all-ones input can occur when checking binary flags directly. This mask never arises from taking the minimum of a nonempty word.

### Binary coverage check

Use every 16-bit string as a vertex. Each binary word of length 17 labels an edge from its prefix to its suffix. Omit all marked edges. A walk of sixteen remaining edges spells a length-32 string missed by the set, and every miss gives such a walk.

Start with rank zero at every vertex. In each of sixteen simultaneous rounds replace each rank by the maximum of zero and one plus the previous rank at each available successor. By induction the result is the length of a longest remaining walk from there, capped at the number of rounds. The [first check](flags.txt) finds 1,505 vertices admitting fifteen steps and **zero** admitting sixteen. The set has exactly 15,422 marks. Both $01^{16}$ and $1^{16}0$ are marked.

The [second check](audit.txt) reads only the 16 KiB file. It starts at every possible vertex and propagates the set of reachable endings. There are 27 possible ends after fifteen steps and none after sixteen.

## 3. Why binary coverage lifts to any alphabet

**Lemma.** Suppose $B$ is a binary $(w,n)$ UHS containing both $01^{n-1}$ and $1^{n-1}0$. Mark a word of length $n$ over any finite ordered alphabet exactly when its minimum mask belongs to $B$. This gives a $(w,n)$ UHS.

**Proof.** Take any test string of length $n+w-1$ and mark its overall minima by zero. If every length-$n$ substring contains a zero, its mask formed separately is the corresponding part of this one binary string. Binary coverage suffices. Otherwise the binary string has a run of at least $n$ ones. A maximal such run has a neighboring zero on at least one side because the overall minimum occurs. At this boundary one of the two required singleton words occurs. It contains a minimum so its own mask is exactly that singleton. This proves coverage in both cases.

At prime length 17 a nonconstant circle has a nonconstant mask of the same period. Taking a mask commutes with rotation. Hence two marks on that binary class give exactly two on the original class. Constants map to the all-zero class. This proves the theorem.

For a separate count, a fixed mask with $j<17$ ones represents $\sum_{r=0}^{q-1}r^j$ words, using $0^0=1$. Fix the minimum and choose every nonminimum independently among the $r$ larger letters. The changes in Section 2 delete masks of weights 6, 6, 5 and 7 and add masks of weights 6, 5 and 7. On DNA they remove 4,180 words and add 3,386, saving exactly 794 from the earlier construction. The second program instead groups by the minimum among the fifteen interior letters and tries every actual pair of end letters.

## 4. How far does this construction extend?

For $n=tw+1$ with $t\ge1,w\ge2$, suppose the binary UHS in the lemma attains the rotation lower bound. Its minimum-mask lift to $q\ge3$ letters attains that bound **if and only if** $n$ is prime or $n=\ell^2$ for a prime $\ell$ with $w=\ell+1$. This assertion is conditional on having the binary set with the required endpoint marks. It does not restrict other UHS constructions.

For a nonconstant word of period $p$ let the mask period be $d$. Then $1<d\mid p\mid n$ and there are exactly $(p/d)\lceil d/w\rceil$ marks per word period. At a prime this is tight. At the specified square the only possible mismatch is $d=\ell,p=\ell^2$, when both the count and target equal $\ell$.

For necessity choose any proper divisor $1<d<n$ and set $r=n/d$. Repeat a block of $d-1$ copies of the least letter and one larger letter. Change one of the larger letters to a third, still larger letter. The unique occurrence of this letter forces period $n$, while the mask keeps period $d$. Tightness requires $r\lceil d/w\rceil=t+1$. Thus every such $r$ must divide $t+1$ and also $w-1$, since $tw+1=n$. If $n$ has distinct prime factors $a,b$, the least common multiple of $n/a,n/b$ is $n$, impossible. If $n=\ell^j$ with $j\ge2$, both $t+1$ and $w-1$ are multiples of $\ell^{j-1}$. Thus

$$
\ell^j=tw+1\ \ge\ (\ell^{j-1}-1)(\ell^{j-1}+1)+1=\ell^{2j-2}.
$$

Only $j=2$ is possible and equality forces $w=\ell+1$.

## 5. The seven binary edits are necessary for this starting set

Among **all** optimal binary hitting sets, the smallest symmetric difference from the particular 15,423 original marks in Section 2 is seven. The starting set is fixed. This result does not compare every possible pair of optimizers.

The original set has three marks on the class of 18725 and exactly the required number on each other class. Any solution deletes at least one of those three marks. Try each choice, keeping a list of deletions and additions treated as final. If the resulting set misses any length-32 word, take one miss. At least one of its sixteen edges must be newly added. For each such choice, delete an unused original mark of the same rotation class. This keeps each class at its required count.

These branches are exhaustive. Given a target solution extending the current lists, the missed word must contain a new member of that solution. Since the current class count is exact, adding that member requires deleting some current member absent from the solution. Earlier additions were final, so the deletion comes from the original set. At least one branch still agrees with the target.

To find a miss, test each deleted edge. Every miss must contain one since the original set covers every walk. Extend backward by as many unmarked steps as possible up to fifteen, then forward by the remaining number. The two paths concatenate freely across the chosen edge, including when vertices repeat. A shorter left part cannot help if the longest one failed. The [search](distance.py) finds a miss at each of 3, 84 and 2,238 nodes with zero, one and two additions respectively. Hence at least three additions and four deletions are necessary. Section 2 attains these counts.

Each restriction of a tight $q$-letter set to an unordered pair is tight. The original lifted set on that pair has the same binary flags, including constants. The differences on separate pairs are disjoint, so at least $7\binom q2$ memberships must change from this lifted starting set. We have no sharp distance claim for $q>2$.

## Replay and status

From the repository root run the following using Python 3.12 with assertions enabled. Only the standard library is required for the new checks.

    python -I -B hitting-17/flags.py
    python -I -B hitting-17/audit.py
    python -I -B hitting-17/distance.py

[Construction](flags.py) · [Output](flags.txt) · [Separate count and coverage check](audit.py) · [Output](audit.txt) · [Distance check](distance.py) · [Output](distance.txt)

To check the strict forward lower bound separately, run the original certificate as explained in [the replay guide](../REPLAY.md). The proofs here concern universal hitting sets. They leave the exact four-letter forward optimum unresolved. The original forward claim and the new coverage result have different verification requirements. This supplement was developed with OpenAI Codex, including mathematics, search, code, checks and writing. It has been checked locally, with no independent review, peer review or priority claim.

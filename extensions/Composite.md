# A target test for composite lengths

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research draft · 13 December 2026. This extends Sections 3 and 4 of [the paper](../Forward-Sampling.pdf). It covers every context length, including 27. It tests fixed proposed targets and provides a way to construct families of solutions. Finding good targets in general is still open.

## Statement

Use an alphabet of at least two letters, integers $2\le w<n$ and $k=n-w$. On each rotation class of least period $p$ choose $\lceil p/w\rceil$ distinct target residues modulo $p$, consistently under rotating the origin. Require their cyclic gaps to be at most $w$. Repeat the targets with period $p$ to mark positions on an infinite string.

For each length-$(n-1)$ window $U$ put in $L(U)$ all offsets in $0,\ldots,w-1$ that are marked in **every** length-$n$ completion $Ua$. Positions are measured from the first letter of the window. Extra restrictions may delete entries. Empty lists give immediate failure.

For each class with $2p<w$, choose a consistent pattern of offsets around one period. It must respect the lists, have a single positive advance of size $p$ and have zero advances at all other steps. Fix the corresponding lists to singletons. There are at most $2p$ possibilities per class before testing consistency, since the first offset has at most two options and one chooses the positive step. A constant class can also be left alone, since its only directed edge is a self-loop.

For the resulting lists define $l(U)=\min L(U)$ and $r(U)=\max L(U)$. A step removes the first letter and appends one letter. Write $U\leadsto_d V$ for a path of $d$ steps.

**Theorem.** These targets admit an optimal forward rule precisely when some choice of the short-period patterns leaves all lists nonempty and

$$
 l(U)\le r(V)+d
 \quad\text{whenever } U\leadsto_d V,\qquad 0\le d\le w-2.
$$

For such a choice the pointwise least and greatest compatible rules are

$$
 A(V)=\max_{U\leadsto_d V}\bigl(l(U)-d\bigr),\quad
 B(U)=\min_{U\leadsto_d V}\bigl(r(V)+d\bigr)
$$

over the same distances. Fix any integer $H$. Where $B<H$ use $B$, and where $B>H$ use $A$. At each window with $B=H$ and $A<B$, either answer can be selected independently of all the other decisions.

## Proof

1. **Why targets express equality.** In one least period the forward advances are nonnegative and sum to $p$. On an unrolled circle each positive advance moves to a strictly larger absolute position, eventually reaching the initial position plus $p$. Thus the number of positive advances equals the number of distinct selected residues modulo $p$, including the single-jump case. Their gaps are at most $w$. Equality defines targets of the stated size. Conversely any forward rule taking only target residues pays at most their number in each period, and the lower bound forces equality. Every step of every class is included in the list construction by rotating it to the appropriate window.

2. **Two-entry lists.** Every window has a primitive completion. Suppose two distinct completions differed only at position $h$ and had proper periods $p$ and $s$. If $p+s=n$, both are $n/2$ and the letter at $h+p$ forces the same letter at $h$. Otherwise $p+s<n$. The positions $h+p,h+p+s,h+s$ modulo $n$ are away from the hole. Using the first period, then the second, then the first, then the second, the path from $h$ through these three positions and back to $h$ shows that the two missing letters agree. This contradicts distinctness. In a primitive completion three targets in a $w$-position block would put two consecutive gaps in a span at most $w-1$. The remaining $\lceil n/w\rceil-2$ gaps each have length at most $w$, insufficient for a turn. Hence every list has size at most two.

3. **Shared completions.** For a shared completion of period $p>w$ the same span argument with $p$ in place of $n$ gives at most two targets in any $w$-position block. For $p\le w$ there is just one residue. Three copies cannot fit unless $2p<w$. This last situation is precisely the exception handled by the short-period patterns. Each window on a nonconstant such edge has its offset fixed, since the chosen pattern covers all rotations of its completion. An imprimitive completion is unique for its window by step 2. Compatible patterns for all these classes therefore cover disjoint windows. Their internal edge inequalities still have to hold, as specified above.

4. **Extending the lists.** Summing the forward inequalities proves necessity. For sufficiency allow all lengths in the two extrema. Lengths at least $w-1$ cannot improve a zero-length term. Extending a path by a step gives the forward inequalities for both functions. The proposed inequalities put both between the endpoints of their lists. For a maximizing path for $A$, every prefix must already maximize at its endpoint. Thus $A$ decreases by exactly one per edge. Starting at the path's initial list minimum, the next value represents the same absolute target on each edge. A value strictly between the next list's endpoints would give three distinct targets in its $w$-position block. By step 3 the only relevant exceptional lists are singletons. A self-loop cannot occur on this strictly decreasing path. This proves membership inductively. The argument for $B$ starts at the end of a minimizing path and goes backwards, increasing by one. Every forward selector is squeezed between $A$ and $B$ by summation along paths.

5. **Independent choices.** If a choice could fail on an edge $U\to V$ with distinct endpoints, it must be $B(U)>1+A(V)$. Both lists must be flexible, by forwardness of the extrema. In the block at $V$, the target at offset $B(U)-1$ exceeds $A(V)$ and is at most $B(V)$. There cannot be a third target by step 3. Hence $B(U)=1+B(V)$. If $B(U)$ is chosen at level at most $H$, the rule forces $B(V)$ at its strictly lower level. Self-loops see the same fixed decision twice. All resulting selectors are forward, so step 1 gives optimality.

This proves the criterion. For fixed targets and fixed short-period patterns it takes only $w-2$ rounds of max/min propagation over the directed graph of windows. No claim is made that the number of windows or target sets is small.

## A calculation at length 27

The [binary seed](../downloads/research-notes.zip) at $(w,k)=(13,14)$ already has density $14\,913\,084/2^{27}$. Its periods divide 27. Only periods 1 and 3 need special treatment, a total of eight windows. Pin these to the seed. The computation stores the selected positions of each circle as the set of rotations starting at those positions. Equivalently, rotate every 27-bit input to the left by the seed answer on its prefix, then take the union of those words. This uses the least-period target convention automatically.

Of $2^{26}$ lists, 18,019,836 have two entries before pinning. The extremal rules differ at 9,688,548 windows. The largest single level is $H=9$, where they differ at **1,787,965** windows. This produces at least $2^{1\,787\,965}$ distinct optimal **binary** rules. There is no assumption that the same binary table can be lifted to DNA.

## Verification

Run the independent check with Node.js from this folder.

    node check_flex27.mjs

The compressed option file gives two 4-bit offsets in each byte, lower first. The checker verifies that the highest possible prefix choice and the lowest possible suffix choice are forward for every length-27 word. The all-low rule has the necklace count. For every flexible window $U$, each bit $a$, and each pair of choices at the adjacent windows of $Ua$ on the circle, the program checks that changing the choice at $U$ leaves the sum of its two incident charges unchanged. The neighbors are the window obtained by prepending $a$ and dropping the last bit, and the one obtained by appending $a$ and dropping the first bit. This covers all 134,217,728 labeled transitions and 14,303,720 local comparisons. A nonconstant rotation class has distinct windows in a least period, since equal windows force equal missing bits by symbol counts. Both constant windows are fixed. Consequently any subset of the allowed changes preserves the total by flipping one decision at a time. This second check does not rely on the target criterion.

For optional regeneration, copy the file named universal/binary27-adaptive.bin from [the earlier research archive](../downloads/research-notes.zip) beside [flex27.py](flex27.py) and run the following with Python 3.12 and NumPy.

    python -I flex27.py --save

The SHA-256 of the uncompressed option bytes is
85c3ae8f5dd82949cf2b43359cf3c24d01460a67ad564ad826b6583013089cc6.
The Python construction and Node.js audit were run locally. Both remain subject to external review.

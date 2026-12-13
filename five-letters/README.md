# How many five-letter words guarantee a hit on both strands?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A supplement to [The cost of reverse-complement symmetry at odd lengths](../symmetric/Reverse-Complements.pdf). This is a locally checked working note. The [forward-sampling counterexample](../counterexample-16-1/) concerns a different constraint.

Choose five-letter words from A, C, G, T. Whenever a word is chosen, also choose its reverse complement (reverse the order, exchange A with T and C with G). Count both words. We ask how many words we must choose to guarantee that every sufficiently long string contains a chosen word.

**The exact answer is 228 of 1,024 words, or 114 complementary pairs.** This number suffices for every string of length 37. To reduce the guaranteed length to 33 takes one more pair. Another pair reaches 31. The table gives the exact minimum for *every* length from 31 onward.

| Required string length | Consecutive starts | Minimum number of words | One optimal set |
|---|---:|---:|---|
| 37 or more | 33 or more | 228 | [set228.bin](set228.bin) |
| 33 through 36 | 29 through 32 | 230 | [set230.bin](set230.bin) |
| 31 or 32 | 27 or 28 | 232 | [set232.bin](set232.bin) |

We leave shorter lengths open here. These results concern universal coverage of abstract strings. They do not measure index performance.

## A counting proof for 228

Use four-letter words as states. The edge for ABCDE goes from ABCD to BCDE, with letters here standing for arbitrary symbols. A walk spells a string with one new letter per edge. Mark the edges corresponding to chosen words. Arbitrarily long unmarked walks exist exactly when there is an unmarked directed cycle.

Write ρ for reverse complementation. It reverses edges. A state is fixed if it equals its own reverse complement. Any nonempty walk between fixed states must contain a mark. Otherwise it and its reverse complement join to give an unmarked closed walk. This is the fixed-state argument in [Babanskyy, Theorem 3.1](https://hexagonmath.org/2611.00240v1), following the symmetric decycling problem of [Marçais, Elder and Kingsford, Sections 5 and 6](https://doi.org/10.1093/bioinformatics/btae629).

### An explicit collection of disjoint closed walks

Encode A, C, G, T as 0, 1, 2, 3. The complement of x is 3−x. Each period in the following list gives a closed walk by reading the five letters starting at each cyclic position, repeating the period as needed.

    0       00003
    00001   00011   00012   00013   00101   00102
    00103   00112   00121   00131   01012
    012213  001332  010233  012132

Apply the eight letter permutations that commute with complement, and include the reverse complements. Identify periods up to cyclic rotation. The short enumeration in [verify.py](verify.py) checks that every edge occurs at most once and all the visited states are nonfixed.

| Period length | Distinct walks | Edges used |
|---|---:|---:|
| 1 | 4 | 4 |
| 5 | 124 | 620 |
| 6 | 36 | 216 |
| Total | 164 | 840 |

Removing the walks leaves 184 edges. Each state still has as many incoming as outgoing edges. All 16 fixed states retain their four outgoing edges. At every nonfixed state, pair the incoming edges bijectively with the outgoing ones. Each departure from a fixed state starts a trail ending at a fixed state. It cannot enter a cycle of paired edges, since every such edge already has its unique predecessor. The 64 departures therefore produce 64 edge-disjoint trails. Leftover cycles, if any, could only raise the bound.

Each of the 164 closed walks and each of the 64 trails requires a distinct marked edge. This proves the lower bound of **164 + 64 = 228**, independent of any prescribed window or satisfiability proof.

### Checking that the bound is sharp

The three linked bitmaps each use 128 bytes. Interpret a word as a base-four integer with its leftmost digit most significant. For index i, use bit i mod 8 of byte floor(i/8), counting from the least significant bit. A one means selected.

For each bitmap the Python program checks its size and symmetry, removes the selected edges, and visits all 256 states in topological order. The longest remaining walks have 32, 28 and 26 edges respectively. A walk with t edges spells t + 4 letters, so the shortest guaranteed lengths for these sets are 37, 33 and 31. [The output](verify.txt) gives a longest missed string for each set.

## Proving the two changes in the minimum

No word of odd length equals its own reverse complement, so the size is even. Shorter windows impose stronger requirements. It remains to rule out 228 words at 32 starts and at most 230 words at 28 starts. These are separate finite, computer-assisted proofs.

[window.mjs](window.mjs) reconstructs the necessary Boolean clauses from the graph. One variable per complementary pair records a mark. The program uses the packing above and a second packing obtained by replacing the four periods of length six by 013302, 011322, 031023 and 003123. It checks the disjointness, degrees and fixed-state conditions afresh. Each packing has 88 possible residual trails between consecutive fixed states.

* **Budget 228.** Each packed walk has exactly one mark. Each possible residual trail also has exactly one. To see this, first pair the edges used internally on that trail. Extend these partial bijections arbitrarily at all nonfixed states. The resulting 64 trails include the prescribed one, and all 228 mandatory marks are accounted for.
* **Budget 230.** All fixed-to-fixed trails still require a mark. For each packing choose one residual decomposition respecting ρ by pairing at one state and reversing the pairing at its mate. The checker verifies a partition of the 512 flag variables into 114 disjoint sets, each corresponding to a walk or trail and its reflected partner. Each set needs a flag. At most 115 flags are available. Hence no set can use three, and at most one can use two. A Boolean variable records a possible double in each nonsingleton set. Prefix indicators forbid two doubles within a packing.

For width W use a Boolean level at each state v for each j from 1 through W−1. Interpret it as the existence of an unmarked walk of length j ending at v. Levels are nested. An unmarked edge u to v forces level 1 at v, carries level j at u to level j+1 at v and forbids level W−1 at u. A fixed state cannot have level W/2 since an incoming walk could be continued by its reverse complement. Rotation cycles must also be hit. Every feasible choice of marks gives an assignment by the stated interpretation. Necessity alone suffices.

The two traces use reverse unit propagation. To justify a clause, assume all its literals false and check that forced assignments yield a contradiction. The verifier retains justified clauses and stops at the first unconditional conflict. The search used CaDiCaL 1.9.5 and Glucose 4.2 through Python-SAT. Replaying the traces requires no solver.

| Excluded budget and width | Base clauses | First contradiction | Proof |
|---|---:|---:|---|
| 228 at 32 starts | 45,159 | 116,340 | [Trace](width32.rup.gz) · [Log](window.txt) |
| 230 at 28 starts | 40,519 | 188,628 | [Trace](width28.rup.gz) · [Log](window230.txt) |

## A general lower bound

Let q = 2h letters form h complementary pairs. Write N(q,5) = (q⁵ + 4q)/5 for the number of rotation classes. The minimum symmetric decycling size obeys

$$
\tau(q,5) \ge N(q,5) + 2q + 12\binom h2.
$$

Partition words by the exact set of complementary pairs used. Each part is a balanced graph, since appending and prepending a given letter yield the same set of pairs. Rotation classes stay in their own parts.

Within one pair the first two periods of our packing give four closed walks. Four fixed states have two departures each, giving eight further trails. This forces 12 marks in place of the baseline eight. Within any two pairs take only words using both pairs. The other 15 periods yield 156 disjoint closed walks and leave all 48 mixed departures from fixed states intact. This forces 204 marks among the 960 mixed words, in place of 192 rotation classes. The remaining parts retain the ordinary bound of one per rotation class. Adding proves the inequality.

### Extension to longer odd lengths

If n = 5g is odd, the bound from [Theorem 1 in the earlier paper](../symmetric/Reverse-Complements.pdf) can be increased by

$$
10\binom h2 q^{(g-1)/2}.
$$

Fix two complementary pairs and a reverse-complement palindrome H of length g−1. Insert H immediately before each symbol of each mixed five-letter circular word. The state abcd expands to HaHbHcHdH, so each edge becomes a path of g steps and fixed endpoints stay fixed. The 960 original edges expand into 960 disjoint segments of g edges each. Indeed in any expanded edge exactly one residue class modulo g varies. It locates the data letters and the phase of the segment, recovering the original edge and H. Each of the 192 original circular classes thus gives exactly one primitive class of length 5g. The expanded closed walks and fixed-to-fixed trails still force 204 marks. The choices of H and of the two pairs are recoverable and disjoint.

We spell out the overlap check. A fixed hole is an omitted letter whose deletion leaves a reverse-complement palindrome read cyclically starting just after the hole. Reflection about such a hole must preserve the varying residue, so the hole lies there since g is odd. On the five data symbols the two pair identities give a nonconstant pattern of prime length. It has at most one reflection axis since two would induce a nontrivial rotation. Hence no two-hole class was used.

The earlier paper's two-pair construction at spacing g is contained in this mixed family, so we replace its two extra marks by twelve. A class from that construction at a different spacing f would have a unique fixed hole. Place it at zero. If neither spacing divides the other, shifting g and −g by f preserves their letters, and g+f and −g+f have equal letters because they occupy the same constant nonzero column modulo g. This contradicts complementary letters at g and −g. No larger proper multiple of g divides 5g. If f properly divides g, write k = g/f. In the previous construction's data word of length 5k, the halves after the hole use disjoint letters, as shown on page 4 of that paper. Positions 1 and 5k−k+1 lie in opposite halves but in the same constant nonzero column modulo k. This is impossible. These arguments account for every extra term in the previous bound.

## Reproduce

Use Python 3.12 and a recent Node.js from this directory. The first command proves the size bound and checks the three constructions. The second and third prove the two window exclusions. The last command can take several minutes.

    python -I -B verify.py
    node window.mjs
    node window.mjs 230

OpenAI Codex was used extensively for mathematical reasoning, search, proof certificates, checking and writing. These are local checks. Independent review, peer review and priority remain unconfirmed.

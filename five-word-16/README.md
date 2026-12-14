# Saving 211 moves at width 16

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026 · Author checks only

[Sampler](sampler.py) · [Second count](count.mjs) · [Test a proposed rule](screen.py) · [Optimality proof](Overlap.md) · [Check log](checks.txt)

**The new forward rule makes 2,021,161,667 moves over 17,179,869,184 DNA slides.** It saves 211 relative to the minimum-position table, including 95 beyond the two-letter test. The gap to the proved lower bound is now **577**. The unrestricted optimum remains open.

| Alphabet | Lower bound | Reference table | Two-letter test | This construction | Remaining gap |
|---|---:|---:|---:|---:|---:|
| Binary | 15,423 | 15,423 | 15,423 | 15,423 | 0 |
| Three letters | 15,192,966 | 15,193,028 | 15,193,020 | 15,193,016 | 50 |
| DNA | 2,021,161,090 | 2,021,161,878 | 2,021,161,762 | 2,021,161,667 | 577 |

The 211 moves amount to about 12.3 per billion uniform DNA slides. The main advance is a mathematical limit. **Any forward rule that passes six tests on 1,294 windows has at least this many moves.** Its behavior on every other input may be arbitrary subject to forwardness. We have no measured improvement in indexing speed or memory use.

A [new test on 163 windows](../overlap-test-16/) gives another way to exclude a strict improvement. The six-mask test below also gives quantitative bounds when some answers fail.

## Using the rule

Use `select(window, order="ACGT")` from [sampler.py](sampler.py). Windows have sixteen letters. Offsets and circle positions start at zero.

Fix a letter order. Write m for the minimum in a window and b for the number of larger letters in the alphabet. Encode each occurrence of m as 0 and every other position as 1. Read this mask u as a binary integer, leftmost bit most significant. Start with [T[u]](../binary-optimum/offsets.bin). Keep that answer when b is zero or one, or when there is no corresponding row in the [103-row table](../pair-rule-16/rules.json).

Otherwise let p be the second field of the row. Use p unconditionally on 94 masks. The remaining nine use the following membership tests. Number the b larger letters from 0 to b−1 in order. For each b use the corresponding set A of strings of five such digits. The files list [12 binary words](words-2.json) and [103 ternary words](words-3.json).

| Mask | Test positions | Use p when |
|---|---|---|
| 37448, 37450, 37451 | 0, 3, 6, 9, 12 | The word is in A |
| 18724, 18725 | 1, 4, 7, 10, 13 | The word is in A |
| 9362, 42130 | 2, 5, 8, 11, 14 | The word is in A |
| 53833 | 3, 6, 9, 12, 15 | The word is in A |
| 37449 | 0, 3, 6, 9, 12, 15 | The last five digits are in A and the first five are outside A |

On a failed test keep T[u]. Every tested position has bit 1. In particular a DNA rule with minimum A uses ternary digits for C, G, T. With minimum C it uses binary digits for G, T.

## Why this works

A length-17 word specifies one slide. On its circle hide position h and read the next sixteen letters. If one offset is i and the next is j, the absolute advance is 1+j−i. It must be nonnegative. A positive advance costs one move. The 17 advances sum to 17 and none can exceed 16, so a nonconstant circle costs at least two. With 17 prime, every nonconstant circle has 17 distinct rotations. A constant word contributes one move.

Orient each nonconstant mask by its least rotation. A mask with r larger letters represents bʳ concrete circles in a layer with b larger letters available. When the only copy of the minimum is hidden, the neighboring windows return 0 and 15. For every possible hidden-window answer both incident advances are positive. This handles the only place where a window can have a different minimum from its circle.

The reference costs two on every nonconstant mask except S below, which costs three. The circle verifier in [sampler.py](sampler.py) checks every one of the 7,710 nonconstant masks. Eight masks up to rotation meet the nine conditional rows. On each it tests all Boolean assignments to the distinct ordered queries, so the proof works for **any** A. All advances are forward. Only two mask circles have variable costs.

| Name | Oriented mask | Cost |
|:---:|---|---|
| S | `00100100100100101` | Two when the six letters at 16, 2, 5, 8, 11, 14 enter A, three otherwise |
| L | `00001001001001001` | Three when the five letters at 4, 7, 10, 13, 16 are in A, two otherwise |

An entry into A means that the first five letters are outside A and the last five are inside. On S an entry saves one move. Each member of A costs one move on L. Write E(A) for the number of six-letter words whose first and last five letters both belong to A. Count every such word, including those with equal prefix and suffix. The net saving is

    F(A) = entries − |A| = (b−1)|A| − E(A).

| b | Members | Entries | Internal overlaps E(A) | Saving |
|---:|---:|---:|---:|---:|
| 2 | 12 | 24 | 0 | 12 |
| 3 | 103 | 302 | 7 | 199 |

The [direct count](count.mjs) uses a separate implementation. For every 17-bit mask it determines which letters the two overlapping windows inspect, assigns those letters in all possible ways and counts every remaining completion with integer weights. This also checks forwardness without using the circle formula.

## A limit based on just six masks

Use the following tests on **every concrete realization** of the indicated mask in layers b=2,3. Each test concerns the rule's zero-based answer. The last two masks have four larger letters. The first four have five.

| Mask | Required answer |
|---:|---|
| 9364 | Any offset except 0 and 14 |
| 9508 | 8 |
| 18724 | Any offset except 8 |
| 9362 | 3 or 6 |
| 9360 | 6 |
| 9252 | 11 |

For each layer define A directly from the candidate. Include a five-letter string when filling the ones of mask 9362 with that string from left to right gives answer 6. This definition is valid even when the candidate fails tests. Let V be its number of failed windows in the layer. We claim that its saving g over the reference satisfies

    g ≤ F(A) + b V.

Only S can save a move. A two-move walk visits exactly two distinct circle positions, since the positive advances sum to 17. On S the tested holes 2, 8, 14, 16 give masks 9364, 9508, 18724, 9362 in order. Suppose all four pass.

* Hole 8 selects absolute position 0. Hole 16 selects either 3 or 6. Hole 2 cannot select 0 or 3. The two positions must therefore be 0 and 6, with offset 6 at hole 16.
* Hole 14 cannot select 6, since that would require offset 8. Its answer is consequently 2. The last five letters in the six-letter order on S belong to A by the answer at hole 16.
* Put the first five letters on L in the displayed order. The window at hole 2 on L is identical to that at hole 14 on S. Its offset is 2. If those five letters belonged to A, the preceding offset on L would be 6, violating forwardness. Thus every saving on a passing S is an entry.

On L, holes 4 and 10 have masks 9360 and 9252. When they pass, their answers select absolute positions 11 and 5. For each member of A, hole 1 also selects position 8. Three distinct positions require at least three moves. This proves the loss of at least one per member on passing copies of L.

Each of the six specified holes hides a larger letter. A failed input can therefore spoil at most b of these counts. The masks are distinct, so the total allowance is at most bV, proving the claim.

The [finite extremal proof](Overlap.md) gives F(A) ≤ 12 and 199, respectively. Our sampler passes all six tests. It is thus optimal among **all** forward rules passing them. In particular this covers every forward rule choosing independently on each input between T[u] and the offset p in the 103 rows, keeping T elsewhere. The six tests also allow changes outside those rows.

There are 4b⁵ + 2b⁴ tested windows per layer, giving 160 and 1,134. The [binary obstruction](../counterexample-16-1/run.py) forces one excess move per pair of letters. The reference has b⁶ excess in layer b, so no layer can save more than b⁶−b. The single-larger-letter layer cannot improve. To reach the lower endpoint, a candidate needs savings 62 and 726 in the other two layers. It must fail at least **25 and 176 tests**, respectively, for every letter order. These conditions are necessary. They do not establish that the lower endpoint is achievable.

Use `test(rule, order)` from [screen.py](screen.py) to obtain an upper bound on a rule's possible saving and the actual counts of failures. This small test assumes forwardness. It does not verify it. Each order is valid separately.

## Replay

From this directory with Python 3.10+ and Node.js 20+ run

```sh
python -I -B ../counterexample-16-1/run.py
node ../binary-optimum/crosscheck.mjs
python -I -B sampler.py
node count.mjs
python -I -B screen.py
node optimum.mjs
python -I -B alternate.py
```

No external solver is needed. A mixed-integer search suggested the ternary set. The final upper bound uses exhaustive integer calculations. See also the [classification of the earlier edit rates](../efficient-edits-16/).

OpenAI Codex (GPT-6) assisted extensively in research, code, validation and writing. These are author checks. The new results await independent review. We make no priority claim.

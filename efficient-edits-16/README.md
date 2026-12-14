# All rules attaining the two sharp edit rates

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026 · Author checks only

[Exact classification](run.py) · [Recorded output](checks.txt) · [Reference offsets](../binary-optimum/offsets.bin) · [Two-letter rows](../pair-rule-16/rules.json)

The [two-letter construction](https://github.com/bjquinn/left-to-solve-biology/tree/bd1ac4bf6f793f45e1775078f56f218d23768b5e/pair-rule-16) saves 116 moves. Could an equally efficient rule save more? **No.** We classify every equality case for the two rates. The [new five-letter construction](../five-word-16/) saves more by using additional edits per move saved.

## Statement

Fix a letter order, a window width of 16 and sample length one. In layer b the least letter has b larger letters available. Let D count **all concrete windows** with this minimum on which a rule changes the reference offset T. Let g be the saving on length-17 inputs with this minimum. In particular D includes edits outside the [price files](https://github.com/bjquinn/left-to-solve-biology/tree/bd1ac4bf6f793f45e1775078f56f218d23768b5e/connected-edits-16). A mask of a window puts zeros at all occurrences of its minimum and ones elsewhere.

| Layer | Bound | All possible (g,D) at equality |
|---|---|---|
| b = 2 | D ≥ (827/2) g | (0,0), (8,3308) |
| b = 3 | D ≥ (3871/6) g | (0,0), (54,34839), (108,69678) |

A forward rule attains equality in a layer precisely when its decisions on this layer have the following form.

1. Choose a relation E on the b larger letters. Its sets of first and second coordinates must be disjoint.
2. Start with T. For a listed row `[u,p,i,j]` use p if the ordered pair of letters at i,j belongs to E. Otherwise keep T. Leave masks absent from the table unchanged.
3. At the four masks below, **when the pair matches**, independently choose either listed answer on each concrete input.

| Mask | Ordinary changed offset | Other possible offset |
|---:|---:|---:|
| 38052 | 11 | 1 |
| 38054 | 1 | 15 |
| 50340 | 11 | 2 |
| 54436 | 2 | 11 |

The comparison is to the reference for the same letter order. With all other layers fixed at the reference, there are **12 × 2¹³⁹²** rules attaining both rates and the maximum possible saving at those rates, namely 116.

## Proof

For a nonconstant circle of length 17, hide one letter and choose an offset in the next sixteen. Consecutive offsets i,j must satisfy i ≤ j+1. A charged step is one with i ≤ j. Every closed walk has at least two charges since its nonnegative advances sum to 17 and each is at most 16.

The [price verifier](../connected-edits-16/verify.py) establishes a local inequality on every mask circle. For the reference cost c₀ and any closed forward walk of cost c, the sum of signed prices at the seventeen holes is at least bR(c₀−c). Prices at reference answers are zero. For a changed answer on a priced mask the sum across all b+1 completions of the window is bU. For an unpriced mask it is zero. Thus summing over concrete circles gives bU times the count of priced edits at least bRg. Here R/U is the rate in the table.

At equality with **all** edits counted, every edit must be priced and every local inequality must be an equality. Both conclusions follow by summing nonnegative slacks. Constants are unpriced. If the unique minimum is hidden, the adjacent windows have fifteen ones and remain unchanged. Their offsets 0 and 15 make the middle answer irrelevant, so it may be replaced by the reference value in the proof.

### Step 1. Enumerate all locally tight walks

[run.py](run.py) fixes every unpriced answer. It enumerates every nonreference walk that realizes equality by fixing a starting offset, propagating minimum costs one transition at a time, and tracing **all** choices attaining equality with the closing step. A nonexceptional circle with strictly positive prices for every possible change needs no trace since the reference cost is already two.

For each changed answer (u,p) in a walk, record a plus sign at a hidden minimum and a minus sign at a larger hidden letter. If the opposite sign is absent from the surviving walks, that walk cannot occur. The rule has to give the same input the same answer whether the missing letter is minimal or larger. Repeat until stable.

### Step 2. Match aggregate frequencies

For a walk over a mask with r ones, use as unknown its number of concrete occurrences divided by bʳ. The sum of these normalized frequencies on the positive side of each changed answer equals the sum on the negative side. In fact each concrete edited window occurs once with a hidden minimum and b times with a larger hidden letter, and the latter masks have one more one. The least rotation fixes the orientation uniquely. A signed label cannot occur twice in one walk.

The verifier uses rational row reduction to drop the walks whose frequencies must vanish.

| b | Initial nonreference walks | After matching | Equations | Rank | Surviving walks |
|---:|---:|---:|---:|---:|---:|
| 2 | 40,846 | 104 | 107 | 99 | 92 |
| 3 | 26,915 | 105 | 107 | 100 | 92 |

The same 92 walks survive in both layers. The verifier compares their entire offset lists with the two-letter table. Merging the alternatives differing only at a single optional answer gives 84 events on 83 mask circles. Each event is the simultaneous triggering of a specified group of changed answers. Each of the four optional masks has two incident events, accounting for the eight additional walks. No event contains two optional slots.

### Step 3. Recover a single relation on letters

Join the two events that share a changed mask, one with the minimum hidden and one with a larger letter hidden. Every one of the 103 masks joins exactly two events. For any concrete choice of the visible letters, one event occurs if and only if the other occurs, for every filling of the hidden position. Both are equivalent to a change on that visible input. This uses the merged event, regardless of the choice of optional offset.

The graph is connected. At the improving event on S = `00100100100100101` the six larger letters occupy positions 2, 5, 8, 11, 14 and 16. The program tracks a position across a link by aligning the two identical visible windows. It verifies that coordinates 11 and 14 are preserved as the two ordered coordinates of the table throughout the graph. Each of 2, 5 and 16 can be hidden in one step. Position 8 can be hidden in three steps.

If a path hides a coordinate, changing that letter cannot affect whether the starting event occurs. To see this, carry both fillings along the same path, choosing identical new letters. Once the differing coordinate disappears the two fillings coincide, and the event equivalences along the path give equal starting decisions. Thus the improving event depends only on the ordered letters at 11 and 14. Connectedness transports this same relation E to every other event. One can start with any filling at any vertex and follow a path back to S. Changes in the other four letters there have no effect.

The other event on S tests positions 8 and 11. If E contains (x,y) and (y,z), putting x,y,z at 8,11,14 would activate both events and give offsets 5 and 1 at consecutive holes, a backward slide. The coordinate sets of E must therefore be disjoint.

### Step 4. Sufficiency and count

Conversely the disjointness prevents simultaneous events on S. Every other affected mask has just one event. Each permitted alternative gives a verified forward walk with the same cost. Since no event contains two optional slots, each matching concrete window on those masks can choose independently, provided its answer stays the same across all completions. Outside these events the reference is unchanged. Circles with a hidden unique minimum have the same cost even if the hidden window belongs to another layer.

Writing e for the size of E gives g = e(b⁴−b³). For each row with r ones there are e times b to the power r−2 edits. Summing gives 3,308e and 34,839e respectively, proving attainment. The four optional masks have six, six, seven and seven ones, giving 2e(b⁴+b⁵) independent choices. The maximum relations have e=1 and e=2 with two and six choices respectively. This gives 96+1,296 freely chosen bits and 2×6 choices of relations. Distinct relations differ on an actual tested pair.

## Replay

From this directory run with Python 3.10 or later and assertions enabled.

```sh
python -I -B ../connected-edits-16/verify.py
python -I -B run.py
```

The calculation uses only standard-library Python and the supplied tables. OpenAI Codex (GPT-6) assisted extensively with the research, implementation, validation and writing. Independent review is pending. No priority claim is made.

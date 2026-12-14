# A 163-window test for a better DNA sampler

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026 · Author checks only

[Try the test](test.py) · [Proof checker](proof.py) · [Second checker](alternate.mjs) · [Recorded checks](checks.txt)

**A forward rule that passes the test must make at least 2,021,161,667 moves on the 17,179,869,184 DNA slides.** The [five-letter rule](../five-word-16/) passes and attains this value. We can therefore discard a passing candidate if we seek a strict improvement. Failing leaves the question open. The test assumes forwardness throughout.

The previous sufficient test used 1,294 answers. Here five rows use 163, about 87.4% fewer. The rows are disjoint from all [103 masks](../pair-rule-16/rules.json) modified in the two constructions. They constrain the crucial decisions indirectly. We prove that 163 is the minimum total row size in the direct comparison method defined below. More general proof methods or adaptive algorithms could use fewer queries.

The unrestricted interval remains **2,021,161,090 to 2,021,161,667**. There is no measured speedup for indexing.

## Using the test

Choose a letter order. In a window of length 16 the minimum is the first letter of this order present. Let b count the letters above it in the order. Use both layers b = 2 and b = 3. For example, in order ACGT the minima for these two layers are C and A.

In the following patterns, `0` denotes the minimum, `*` takes every larger letter independently, and `+` is one fixed larger letter, such as the first. Read offsets from zero. Check the indicated condition on **every** filling.

| Mask | Pattern | Required offset | b = 2 | b = 3 |
|---:|:---|---|---:|---:|
| 4 | `0000000000000*00` | at least 14 | 2 | 3 |
| 20 | `00000000000*0*00` | at least 14 | 4 | 9 |
| 9473 | `00*00*0*0000000+` | at most 3 | 8 | 27 |
| 8449 | `00*0000*0000000+` | at most 3 | 4 | 9 |
| 18722 | `0*00*00*00*000+0` | at most 2 | 16 | 81 |
| | **Total** | | **34** | **129** |

The mask number reads both `*` and `+` as one, leftmost bit most significant. The table works for any choice of each fixed letter. Each tested order gives its own sufficient condition. A better rule must fail at least one test for every order and every choice of fixed letters.

Call `test(rule, order="ACGT")` in [test.py](test.py). The callback takes a 16-character string and returns the selected offset as an integer. A true first return value excludes a strict improvement. The second return value records the failing windows and their bounds.

## Why these five rows suffice

If a window gives offset i and a window d slides later gives j, forwardness implies i ≤ j+d. A lower bound on an earlier offset gives a lower bound here after subtracting d. An upper bound on a later one gives an upper bound here after adding d. The windows need only agree where they overlap. Letters outside the overlap can be chosen to match the tested row.

Consider the two mask circles S = `00100100100100101` and L = `00001001001001001`. At hole h read the next 16 positions cyclically, skipping h. For any filling, the following comparisons are available. The earlier and later windows in this table need not follow the original circle outside the shared substring.

| Circle | Hole | Earlier mask | Distance | Later mask | Distance | Forced offset |
|:---:|---:|---:|---:|---:|---:|---:|
| S | 2 | 4 | 11 | 9473 | 6 | 3 to 9 |
| S | 11 | 20 | 9 | 18722 | 3 | 5 |
| S | 14 | 4 | 12 | 18722 | 3 | 2 to 5 |
| S | 16 | 4 | 11 | 18722 | 4 | 3 to 6 |
| L | 7 | 4 | 11 | 8449 | 6 | 3 to 9 |
| L | 16 | 4 | 9 | 18722 | 3 | 5 |

For example, hole 11 of S gives mask `0010100100100100`. Its first seven bits match the last seven of mask 20. Its last thirteen match the first thirteen of mask 18722. Both overlaps have a star at every larger letter. Thus the offset is at least 14−9 and at most 2+3.

**On S**, a two-move walk uses exactly two targets. Hole 11 chooses absolute position 0. Holes 2 and 16 choose within 6 through 12 and 3 through 6 respectively. They must both choose 6. Hole 14 can choose only 0 among these two targets. So the offsets at holes 14 and 16 are 2 and 6.

**On L**, hole 16 chooses 5. If hole 1 has offset 6 it chooses 8. Hole 7 then has to choose a third position because its range of absolute targets is 11 through 16 or 0. This costs at least three moves.

**Counting.** The [reference table](../binary-optimum/) costs three on S and two on every other nonconstant mask circle. Let A be the five-letter fillings of mask 9362 that give offset 6. On S read the larger letters in order 16, 2, 5, 8, 11, 14. A saving forces the last five to belong to A by hole 16. Copy the first five onto L at 4, 7, 10, 13, 16. Hole 2 there sees precisely the window at hole 14 of S and has offset 2. Membership of the first five in A would force offset 6 at hole 1 of L. A transition from 6 to 2 would move backward.

Thus a saving needs an entry into A, while each member of A costs a move on L. For E(A) the number of six-letter strings with both ends in A, the net saving is at most (b−1)|A|−E(A). The [overlap proof](../five-word-16/Overlap.md) bounds this by 12 and 199. The remaining binary layer cannot improve by the [binary obstruction](../counterexample-16-1/). Subtracting 211 from 2,021,161,878 gives the stated bound.

## The exact size of a direct comparison certificate

Here is the scope of the minimum. Work separately in each layer. A row chooses a 16-bit mask, a set of r one positions that range freely over the larger letters, fixed larger letters at its other ones, and a common offset bound or interval. The row costs b to the power r. Count the sum of the row sizes. The rows must accept the five-letter rule.

A direct comparison certificate must exclude the following local two-move walks.

* On S exclude every walk whose offsets at holes 14 and 16 differ from the required pair (2,6).
* On L exclude every walk with offset 6 at hole 1.

For each excluded walk, one row and one shift at one hole must contradict that walk **for all fillings**. Thus every one in the overlapping portion of the probe must be free. The same row can exclude many walks by different comparisons. The proof does not require a walk to extend to a global sampler. It prices exactly this method of excluding local walks. It does not cover combining partial sets of fillings, adapting the next query to a previous answer or deduplicating intersecting rows.

The five rows meet this definition. [proof.py](proof.py) also enumerates the 6,936 two-move walks. Choose the two boundaries of the constant-target intervals and choose each target outside its own interval of hidden positions. After applying all available direct comparisons, six walks on S and 36 on L remain. All have the required properties.

### Five witnesses for the lower bound

The following are local walks the certificate must exclude. The two target columns specify absolute positions. Ranges of hole numbers are inclusive.

| Circle | Target on the indicated holes | Target elsewhere | Weight |
|:---:|---|---:|---:|
| S | 9 on 0–7 and 16 | 0 | b⁴ |
| S | 9 on 0–7 | 0 | b |
| S | 12 on 2–11 | 3 | b² |
| S | 5 on 0–1 and 16 | 0 | b³ |
| L | 8 on 1–6 | 5 | b² |

For each row pick one offset actually taken by the five-letter sampler on the row. Since the common condition accepts that offset, every walk excluded by the condition is also excluded when using this offset alone. It is therefore safe to try **every** offset of the reference table together with each of the 103 possible alternatives. This gives 65,639 mask and offset pairs.

For a fixed probe and a witness hole, compare the two offsets. Only the larger offset going first can be forbidden. Try every shift strictly smaller than the difference. Require the overlapping binary strings to match and mark all ones in the overlap as mandatory free positions. A free set excludes this witness if it contains at least one such set. Count each excluded witness only once.

| Free positions r | 0 | 1 | 2 | 3 | 4 | 5 | 6 or more |
|---|---:|---:|---:|---:|---:|---:|---:|
| Maximum total witness weight at b = 2 | 0 | 2 | 4 | 8 | 16 | 32 | 34 |

At b = 2 the total excluded weight never exceeds 2 to the power r. Each exponent k of an excluded witness must therefore be at most r. For b ≥ 2 the ratios b to the power (k−r) can only decrease. Hence one row excludes weight at most its cost in either layer. All five witnesses together require at least b⁴+b³+2b²+b, giving 34 and 129. The displayed rows attain both lower bounds.

The [Python check](proof.py) generates probes from the overlaps and checks all unions of mandatory sets. For any free set, keeping just a union of requirements for its exclusions retains those exclusions at no higher cost. The [JavaScript check](alternate.mjs) starts at the other end. It enumerates every probe and tests all 55,274 free subsets on the 734 pairs with any conflict. Both use only integers.

## Replay

Run from this directory with Python 3.10 or later, assertions on, and Node.js 20 or later.

```sh
python -I -B test.py
python -I -B proof.py
node alternate.mjs
```

For the prior counting argument also run the [five-letter checks](../five-word-16/). See the [local results](checks.txt). OpenAI Codex (GPT-6) assisted extensively with research, programming, validation and writing. Independent review is pending. No priority claim is made.

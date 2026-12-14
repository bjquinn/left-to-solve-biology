# A forward rule that saves 116 moves on DNA

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026 · Author checks only

[Use the rule](sampler.py) · [103 rows](rules.json) · [Independent count](count.mjs) · [Direct comparison](slides.py) · [Derivation](derive.py) · [Recorded checks](checks.txt)

At window width 16 and sample length 1, a forward sampler can make **2,021,161,762 moves** on the 4¹⁷ possible DNA slides. This improves our previous construction by 116 and leaves **672** between the proved lower bound and the construction. The exact four-letter minimum remains open.

| Letters | Proved lower bound | Previous construction | This construction | Gap |
|---:|---:|---:|---:|---:|
| 2 | 15,423 | 15,423 | 15,423 | 0 |
| 3 | 15,192,966 | 15,193,028 | 15,193,020 | 54 |
| 4 | 2,021,161,090 | 2,021,161,878 | 2,021,161,762 | 672 |

Each move changes the selected absolute position when a window advances by one letter. The difference amounts to about 6.75 fewer moves per billion uniformly distributed slides. Its significance here is mathematical. It separates unrestricted rules from rules that only know the minimum and its positions. It also beats the optimum in the [more informative counting model](https://github.com/bjquinn/left-to-solve-biology/tree/7c23061cd5b01c890e83ed3204892b5263fc0ac1/histogram-16). We have no evidence of a speed or memory advantage in an index.

**Later results.** The [five-letter test](../five-word-16/) saves 95 additional moves, leaving a gap of 577. The [classification](../efficient-edits-16/) characterizes all equality cases in the two edit rates below. This note records the earlier construction.

## Using the rule

Fix a total order, such as A < C < G < T. In the length-16 window, mark every occurrence of its minimum m with 0 and every other letter with 1. Read the resulting integer u with the leftmost bit most significant. Start with [the reference answer T[u]](../binary-optimum/offsets.bin). All offsets are zero-based.

If u has a row `[u,p,i,j]` in [rules.json](rules.json), inspect positions i and j. Return p exactly when their letters belong to the first and second groups, respectively. Otherwise keep T[u]. Both positions are marked 1. Split the b letters above m into two groups, taking the first floor(b/2) in order for the first group and the rest for the second.

| Minimum | First group | Second group | Moves saved |
|---|---|---|---:|
| A | C | G, T | 108 |
| C | G | T | 8 |
| G | empty | T | 0 |
| T | empty | empty | 0 |

For example row `[18725,5,10,13]` changes the answer to 5 if the letter at 10 is in the first group and the letter at 13 in the second. The [Python implementation](sampler.py) exposes `select(window, order="ACGT")`.

## Counting proof for any alphabet

An input of length 17 specifies one slide. On a circle of length 17, hide one position h, read the next sixteen and record their chosen offset. Moving the hole round the circle counts every slide in the rotation class once for a nonconstant input. The advance from offset i to j is 1 + j − i. Every advance must be nonnegative and each positive advance costs one. The sum of the advances is 17. Each is at most 16, hence each nonconstant circle costs at least two. A constant input costs one.

Use the minimum of the entire circle to form its mask. Since 17 is prime, each nonconstant mask has 17 distinct rotations. Orient it by the lexicographically least one. For a fixed minimum and r ones, the mask represents bʳ different concrete circles. If only one copy of the minimum occurs, one window can miss it. The adjacent offsets are 0 and 15, unaffected by any of our rows. Every answer in the middle gives two positive advances. Thus the cost calculation is valid even when the middle window uses a different minimum.

For each minimum allow any relation E on its b larger letters in the two-position test. The rule above uses the Cartesian product of the two groups. In the following count write e for the number of ordered pairs in E. Assume there is no directed path of two steps, including repeated vertices. Equivalently, no letter occurs as both a first and a second coordinate.

On each oriented mask, translate a test at window positions i,j to circle positions h+1+i,h+1+j modulo 17. The finite check in [sampler.py](sampler.py) covers all 7,710 nonconstant masks up to rotation. Exactly 83 meet a changed row. On 82 of those masks all tests refer to one and the same ordered pair of circle positions. On the last there are two tests. The following cases cover every possible offset walk.

| Mask | Pair of circle positions tested | Moves without a match | Moves with this match |
|---|---|---:|---:|
| `00100100100100101` | 11,14 | 3 | 2 |
| Same mask | 8,11 | 3 | 3 |
| `00001001001001001` | 13,16 | 2 | 3 |
| 81 other affected masks | One pair per mask | 2 | 2 |

The first two rows cannot match together because their middle letter at 11 would have to occur on both sides of E. In each allowed case the verifier checks all seventeen advances, including the closing step. All other nonconstant masks cost two. Conversely, if E admits a path x to y to z, put x,y,z at 8,11,14 on the first mask. Both tests match, producing a backward slide from hole 14 to 15. This proves the condition on E is necessary and sufficient for this fixed list of 103 rows.

On the first mask two of the six larger letters make the chosen pair and four are free. This saves e b⁴ moves. The loss mask has five larger letters, costing e b³ extra moves. The net saving in a layer is therefore **e(b⁴ − b³)**. The first and second coordinate sets are disjoint, so e ≤ floor(b²/4). A balanced split achieves equality and is optimal within this family. With q letters our construction costs

    q + 2(q^17 − q)/17 + sum over b = 1,...,q−1 of
        [ b^6 − floor(b²/4) (b^4 − b^3) ].

The [binary obstruction](../counterexample-16-1/run.py) forces an extra move on a nonconstant two-letter circle for each unordered pair. The distinct witnesses give the stated lower endpoints by adding q(q−1)/2 to the first two terms.

## Where the construction came from

The earlier [price proof](https://github.com/bjquinn/left-to-solve-biology/tree/7c23061cd5b01c890e83ed3204892b5263fc0ac1/connected-edits-16) gave a fractional collection of 84 walks. It used two walks on one mask. To realize them, the rule must distinguish which walk to follow using only the visible window.

[derive.py](derive.py) starts with the two-move walk on the exceptional mask. For every changed answer it matches the two occurrences of the same visible mask and answer, one for each possible hidden bit. A distinguished letter must stay visible along each link. The program transports each possible coordinate through all 84 walks, rejecting a coordinate if it gets hidden or returns at an inconsistent position. Exactly 11 and 14 survive. Transport to the second walk on the same mask gives 8 and 11. This yields all 103 rows without running an optimizer.

The new rule changes 3,308 decisions in the C layer and 69,678 in the A layer. The ratios of edits to moves saved are exactly 827/2 and 3871/6, the two rates in the price proof. Both rates are therefore attained by actual forward rules. This does not show that a gain of exactly one move is possible with 414 edits.

## Reproduce the result

Run these commands from the directory containing this note, with Python 3.10+ and Node.js 20+.

```sh
python -I -B ../counterexample-16-1/run.py
node ../binary-optimum/crosscheck.mjs
python -I -B sampler.py
node count.mjs
python -I -B slides.py
python -I -B derive.py
```

The first two commands verify the lower bound and the old construction. The circle verifier proves the formula. [count.mjs](count.mjs) independently groups the prefix and suffix of each 17-letter word by the membership of at most four queried letters. It checks forwardness and counts their completions with integer weights totaling exactly 4¹⁷. [slides.py](slides.py) enumerates all 72,986 changed DNA windows and the 434,760 distinct slides incident to them. It counts 189,910 moves before and 189,794 after. Every other slide keeps both endpoints. The last command reconstructs the table and is optional for verification.

OpenAI Codex (GPT-6) assisted extensively with research, proof development, implementation, checking and writing. These are author checks. Independent review is pending. No priority claim is made.

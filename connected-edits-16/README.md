# A better forward sampler needs many connected changes

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research supplement · 14 December 2026 · Author checks only

[Exact check](verify.py) · [Second implementation](audit.mjs) · [Limit of the method](sharp.py) · [Test a list of edits](components.py) · [Results](checks.txt)

**Any forward rule that beats the width-16 table must change at least 414 answers in one connected group.** A group consists of edits that can affect one another as a window slides. Hundreds of isolated edits cannot do the job. The rule may use all sixteen letters to make its decision.

An edit is a different answer on one particular length-16 input. A move is a change in the absolute selected position when the window slides by one. These count different things. One edit affects several slides.

For example, changing nine answers on the circular word `CCGCCTCCGCCTCCGCT` saves one move there. Extending those answers to a forward rule in the [worked example](components.py) changes 143 decisions and **adds 86 moves** overall. On `AACAAGAATAACAAGAT` the same local repair gives 585 changed decisions and **427 extra moves**. The examples show why scoring a local repair alone can give the wrong answer.

At the time of this calculation the interval for the unrestricted optimum was **2,021,161,090 to 2,021,161,878** moves out of 4¹⁷ possible slides. This result rules out classes of proposed improvements. It gives neither a faster DNA index nor a solution of the remaining optimization problem.

**Follow-up.** The [two-letter test](../pair-rule-16/) realizes both rates with a single forward rule, saving 8 and 108 moves in the two layers. It improves the four-letter upper bound to **2,021,161,762**. All comparisons in this note use the original reference table.

## Quantitative statement

Order the letters, for example A < C < G < T. In a window put a zero at every occurrence of its least letter and a one everywhere else. Read the mask as an integer u, left bit most significant. The reference chooses zero-based offset T[u] from [offsets.bin](../binary-optimum/offsets.bin). Group inputs by their least letter. Write b for the number of larger letters in the alphabet.

Each price file lists masks. Include every concrete filling of the listed masks in its layer. D counts changed answers on those windows only.

| b | Least letter | Masks | Tested windows | Rate R/U | Edits for one move | Edits for all possible savings at this rate |
|---:|:---:|---:|---:|---:|---:|---:|
| 2 | C | [12,891](price-2.json.gz) | 2,365,060 | 827/2 | 414 | 25,637 |
| 3 | A | [8,465](price-3.json.gz) | 50,712,633 | 3871/6 | 646 | 468,391 |

The total saving over the reference is at most

    min(62, floor(2 D₂ / 827)) + min(726, floor(6 D₃ / 3871)).

Thus to reach the lower endpoint this test alone requires **494,028 edits**. These are necessary conditions. The formula holds separately for each ordering, with the masks and reference recomputed for that order. The [previous test](https://github.com/bjquinn/left-to-solve-biology/tree/db03c39ff28684d35cfd7b947378cac5a27f7f29/edit-bound) still applies on smaller sets of inputs.

There is also a stronger component version. In either layer one can replace the floor by the sum of floors over the connected groups defined below, using each group's own D. A positive gain needs at least one group containing the stated number of tested edits. The connections may pass through untested edits. At least one such group by itself must repair a copy of the exceptional circle on which it changes at least four answers.

## Counting circles

On a circular string of length 17, hide one letter and read the next sixteen as the input window. Move the hole one place at a time. If consecutive offsets are i and j, the position advances by 1 + j − i. Forwardness requires this to be nonnegative. A strictly positive advance costs one move.

Each nonconstant string has 17 distinct rotations since 17 is prime. The advances sum to 17 and each is at most 16, so each nonconstant circle costs at least two. Each constant string costs one. Use the least rotation of each nonconstant binary mask to orient it uniquely. For a fixed minimum and r one bits there are bʳ concrete circles over that mask.

The reference costs two on every such circle except

    S = 00100100100100101

where it costs three. If the only minimum is hidden, the actual window uses a different least letter. Its two neighbors have offsets 0 and 15, in that order, so both incident advances are positive for every possible middle offset. [The reference check](../binary-optimum/crosscheck.mjs) includes these choices. The reference excess over two in layer b is therefore b⁶. For each of the b pairs formed by the minimum and a larger letter, the [binary obstruction](../counterexample-16-1/run.py) forces at least one excess move on a nonconstant circle of that pair. These witnesses are disjoint. Thus the layer can save at most b⁶−b moves, giving 0, 62 and 726 for b = 1, 2 and 3. Only a constant lies in layer 0.

On S a repair from three moves to two must change at least four offsets. With two moves the chosen position visits exactly two distinct places. At each of the two holes hiding one of these places, the other must be chosen. On each intervening arc there is exactly one switch. The [enumeration](audit.mjs) tries both positions as an unordered pair and every switch boundary on the two arcs. It finds 6,936 distinct walks, with minimum Hamming distance four from the reference on S.

## A price for each choice of offset

For each b the compressed JSON contains `[b,U,R,rows]`. Each row is `[u,values]`. Insert a zero at T[u] to recover the sixteen signed integers a. All unlisted masks and all reference answers have price zero. For a listed mask and a changed offset p, use

    P₀(u,p) = b a[p]          when the hidden letter is the minimum
    P₁(u,p) = U − a[p]        when it is larger.

The sum P₀ + b P₁ is bU. This identity counts all b+1 possible letters that can complete a visible window in its layer. Some prices can be negative.

Let c₀ and c be the reference and proposed numbers of moves on a mask circle. The local inequality is

    sum of the 17 prices ≥ bR (c₀ − c).

It holds for every closed forward walk of offsets on this circle, even before imposing consistency with other circles. Let H consist of S and all mask circles on which any price can be negative. Outside H the inequality follows from c ≥ 2. Inside H, [verify.py](verify.py) checks all 1,789 or 1,148 mask circles, respectively, by dynamic programming. It fixes the initial offset and adds bR for every charged transition, including the closing one. For destination j, the charged predecessors are 0 through j and the only free predecessor is j+1 if available. The minimum total equals bR c₀. [audit.mjs](audit.mjs) separately relaxes every allowed edge and also checks all two-move walks explicitly.

Now sum over all **concrete** circles in H in the layer. Each visible window is charged for a subset of its b+1 possible completions. Missing completions have nonnegative prices, so the sum for that window is at most bU for a tested edit and zero otherwise. This step uses the fact that the actual rule gives a window the same answer regardless of the hidden letter. All masks incident to H contain a visible minimum and a larger letter, as checked in the verifier. Circles outside H cannot contribute a positive saving. Division by bR proves the layer bound.

## Why a connected group must work on its own

Work within one layer and only on the concrete circles of H. Make a vertex for each changed input window on those circles, including the ones outside the price file. On a slide between two changed windows, draw an undirected edge if at least one of the following holds.

* The reference stays at the same position.
* The candidate stays at the same position.
* Changing just one endpoint, in at least one of the two ways, would move backward.

For a component K, keep just its edits and use the reference everywhere else on H. Every slide is forward by construction. Call the resulting saving on H alone g(K). This construction need not give a forward rule on circles outside H.

For a slide crossing between components, the reference and the full candidate both pay one move. Changing either endpoint alone is forward and can only tie or save one on that slide. For any other slide the total contribution is exactly additive. Hence

    layer saving ≤ saving on H ≤ sum over K of g(K)
                                 ≤ sum over K of floor(U D(K) / R).

The last inequality follows from the same sum of local prices applied separately to each component on H. Thus at least one component must have positive saving if the full rule improves. It must save on a concrete S because the other reference circles already cost two. This proves both connectedness and the four-edit requirement. It does not imply that all the edits of an improving rule must be connected.

[components.py](components.py) takes a JSON object mapping concrete windows to new offsets under A < C < G < T. It uses the reference everywhere else. It validates forwardness and computes the exact total saving by checking each slide incident to an edit once. Each layer's tuples give component size, tested edits, saving on H and the upper bound on that saving. With no input file the program constructs both examples above. To propagate the nine initial changes it enforces a lower bound p−1 on every successor of an answer p and an upper bound p+1 on every predecessor. It checks the entire result after propagation.

## The exact limit of this price argument

Consider any prices depending only on the visible mask, chosen offset and whether the hidden letter is minimal. Require zero on reference answers, P₀ + b P₁ ≤ bU on each other answer and the local inequality above for every closed forward walk. The two rates in the table are **optimal under these conditions**, even allowing prices on all mixed masks and real coefficients.

For each b a [first](mixture-2.json) or [second](mixture-3.json) list supplies 84 walks with positive rational weights. A row contains the oriented mask as an integer, the seventeen offsets in hole order, and the numerator and denominator of the weight. [sharp.py](sharp.py) verifies that the weighted saving is exactly one. For each changed pair (mask, offset), its total weight when the hole hides a larger letter equals b times its weight when the hole hides a minimum. No changed pair has a constant visible mask.

Sum the putative local inequalities with these weights. The lower bound on the sum of prices is bR. If z is the weight at a changed pair with hidden minimum, the pair contributes at most z bU. The sum of z is 827/2 for b = 2 and 3871/6 for b = 3. This gives the matching upper bounds on R/U.

The mixtures are fractional tests of a proof method. They need not arise from a single sampling rule. For example the first combines repairs of total weight two with a loss of weight one. Counting repairs and losses separately, or requiring consistency between neighboring walks, could give stronger bounds for particular targets.

## Reproducing the checks

From the directory containing this note, with Python 3.10+ and Node.js 20+ and no additional packages, run

```sh
python -I -B ../counterexample-16-1/run.py
node ../binary-optimum/crosscheck.mjs
python -I -B verify.py
node audit.mjs
python -I -B sharp.py
python -I -B components.py
```

For discovery we used a linear program with one variable per changed mask and offset, moving price between the two types of hole while preserving the completion sum. We added violated two-move walks by enumeration and other violated walks by dynamic programming. After recovering rational values we removed unnecessary rows and checked the integer files. To find the mixtures we collected walks attaining equality, discarded walks with an unmatched changed pair, and solved the remaining balance equations with nonnegative weights. The proofs use only the supplied witnesses and exact checks. No solver output or assumption of numerical optimality is required.

Developed with extensive OpenAI Codex (GPT-6) assistance for research, implementation, checks and writing. Independent review is pending. No priority claim is made.

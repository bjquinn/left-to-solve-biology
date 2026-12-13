# Grouping letters and the cost of sorting the decisions

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research note · 13 December 2026 · Local checks only

[Exact counts](counts.json) · [Grouped counting program](count.mjs) · [Separate subset audit](audit.py) · [Small exhaustive test](small.mjs) · [Check log](checks.txt)

A rule reads sixteen letters and picks one position. Slide the window one letter. For a forward rule the chosen absolute position can stay or move to the right. A move costs one charge.

**A necessary condition for an improvement.** Replace A by 0 and the other three letters by 1. Consider two seventeen-letter inputs giving the same resulting bit pattern with both bits present. On one input the choice stays at a position j. On the other it moves from strictly before j to strictly after j. Call this a **stay and a skip at j**.

Any rule beating 2,021,161,878 charges must admit a stay and a skip of this kind either in that first split, or in the split C versus G,T restricted to words over C,G,T. This holds for every permutation of the letters. It does not compare the proposed rule to a reference table. It asks how different fillings of the same binary pattern interact.

Consequently the optimum is **exactly 2,021,161,878** for the class of forward rules for which some order has neither kind of witness. A rule in this class may read all four letters. The result includes the [earlier restricted optimum](../binary-optimum/) and covers rules outside that restriction, as shown below. For unrestricted rules the 788-charge gap stays open.

## 1. Count the interactions

Fix two disjoint nonempty groups of letters and use only their union. Mark each letter by its group bit. For a length-17 binary pattern x containing both bits consider all its fillings. Use zero-based absolute positions. The old and new choices are X in 0 through 15 and Y in 1 through 16. Forwardness says X ≤ Y. At each interior position j count

    Tⱼ = number of fillings with X = Y = j
    Sⱼ = number of fillings with X < j < Y.

Define D for the split to be the sum of min(Tⱼ,Sⱼ) over j and over all such **oriented** patterns x. This pairs stays and skips separately at each position. A long skip can count at several positions. D counts units of interaction, so it need not count distinct pairs of words. D is zero exactly when no mixed pattern has both a stay and a skip at the same position.

For example, take two equally weighted transitions with (X,Y) equal to (1,1) and (0,2). One changes position. Sort the old choices and the new choices separately and pair by rank. The resulting transitions are (0,1) and (1,2). Both now change position. Sorting has added one charge, precisely the stay and skip at 1.

## 2. Sorting gives a binary forward rule

The following identity works for arbitrary window widths. At each binary window u, sort the offsets of the original rule on all fillings of u. Use the same quantile θ in (0,1) at every window, namely the entry of rank ⌈θ times the list length⌉, counting from 1. This defines a deterministic binary rule for every θ.

For a fixed length-17 pattern, the prefix list is repeated by the number of possible last letters, and the suffix list by the number of possible first letters. These are the marginal lists of X and Y after adding 1 to the suffix offsets. Sorting preserves X ≤ Y at every common rank because the unsorted lists were already paired in this order. Thus the resulting binary rule is forward on **every** binary pattern, including the two constant patterns.

At position j the number of sorted ties is

    max(0, count(Y ≤ j) − count(X < j)) = max(0, Tⱼ − Sⱼ).

The Y entries at most j form an initial segment and the X entries strictly below j form another. Their difference in the displayed direction counts the common ranks with X ≥ j and Y ≤ j, which must be ties. In the unsorted pairs a contribution of +1 comes from a tie and −1 from a strict skip. All other contributions cancel. Hence the loss of ties at j equals min(Tⱼ,Sⱼ). Summing proves the identity

    mean weighted charge count of the sorted binary rules
        = original charge count on mixed patterns + D.

The mean is over a single uniform θ. Give each binary pattern weight equal to its number of fillings. Both sides exclude group-constant patterns. No randomization of the actual sampler is assumed. The proof also works with product weights on concrete letters by using weighted quantiles and replacing counts by masses.

## 3. Lower bounds that apply to every rule

Let a and b be the two group sizes and let E be the original excess above two charges per mixed rotation class. The baseline mixed charge count is 2((a+b)¹⁷−a¹⁷−b¹⁷)/17. Mixed circles have 17 distinct rotations, and their advances add to 17 with each advance at most 16, so E is nonnegative.

Order the two group sizes as l ≤ h. For h/l at most 4, every sorted binary rule has weighted excess at least l¹¹ h⁶ by the [weighted binary obstruction](../weighted-16/). In brief, orient the heavier group as one. Either an exceptional binary circle has at least six ones or the exceptional counts obey E₃ + 4E₄ + 16E₅ ≥ 64, where Eᵣ counts exceptional circles with r ones. The first case costs at least l¹¹ h⁶. In the second each circle with r = 3,4,5 costs at least l¹⁷(h/l)ʳ. Writing z = h/l, the sum is at least l¹⁷ · 64 min(z³,z⁴/4,z⁵/16), which is at least l¹⁷ z⁶ on this interval.

The identity therefore gives the universal inequality

    E + D ≥ l¹¹ h⁶.

**Separating one letter at a time.** In any fixed order split the first letter from the remaining three, then the next letter from the final pair inside that three-letter alphabet. Finally take the two-letter alphabet itself. These three sets of mixed circles partition all nonconstant DNA circles by the first split that separates their letters. The last split has D = 0 because its groups are singletons. Adding the inequalities gives

    charges ≥ 2,021,161,084 + 729 + 64 + 1 − D₁ − D₂
            = 2,021,161,878 − D₁ − D₂.

For any proposed saving g relative to the table, each order must therefore have D₁ + D₂ ≥ g. The table attains the displayed reference count, and for its own order it has D₁ = D₂ = 0. At a mixed pattern, if both windows see the minimum then both offsets are determined by the bits. If one window hides the minimum, its neighbor still has a fixed choice. A stay and a strict skip at one site require changes at **both** ends.

**Separating into pairs.** For each of AC versus GT, AG versus CT and AT versus CG, the sorted mixed excess is at least 2¹⁷ = 131,072. The two pure two-letter subalphabets each have excess at least one by the [binary contradiction](../counterexample-16-1/). A rule saving g relative to the table has total excess 794−g, so its mixed excess is at most 792−g. Consequently

    D ≥ 130,280 + g    for each of the three balanced splits.

There is also a parity check. All binary window lists for a balanced split have length 65,536. Each common rank has weight two on a length-17 mixed pattern. Hence E+D is even. Neither the numerical condition nor the existence of a witness suffices for improvement.

## 4. Measurements and strict inclusion

Each row uses the original [minimum-mask table](../binary-optimum/), the [position-stable table](../stability/) or its [one-window variant](../stability/escape.py). All three have the same total charge count. The numbers are D.

| Rule | AC vs GT | AG vs CT | AT vs CG | A vs CGT | C vs GT on CGT |
|---|---:|---:|---:|---:|---:|
| Original | 5,322,672,150 | 5,506,894,974 | 5,507,189,360 | 0 | 0 |
| Stable position | 4,979,431,446 | 5,162,744,782 | 5,163,010,062 | 0 | 0 |
| One-window variant | 4,979,431,414 | 5,162,744,784 | 5,163,010,068 | 0 | 0 |

These balanced counts are far above the universal lower bound. For these rules the two sequential splits give the sharp test. The one-window variant passes the zero-interaction test even though on `GCCTCCCCCCCCTCCC` it responds differently to the labels of the larger letters. The [earlier check](../stability/Proof.md#4-exact-cost-of-escaping-both-width-16-tests) gives explicit witnesses against all choices of anchor on C,G,T for each of the two support tests. In particular no fixed minimum-letter ordering represents that rule. Its inclusion shows that the zero-interaction class is strictly larger than the rules using only a priority letter and its positions.

## 5. Reproduce the results

Use the full research checkout or archive. From this directory run the following with Python 3.10 or later, NumPy for the separate audit, and Node.js. Keep Python assertions enabled.

```sh
python -I -B ../weighted-16/obstruction.py
python -I -B ../binary-optimum/verify.py
python -I -B ../stability/verify.py
python -I -B ../stability/escape.py
node count.mjs
python -I -B audit.py
node small.mjs
```

[count.mjs](count.mjs) builds the choice histograms by replacing one mask bit at a time with a group bit, using the counts of compatible minimum and higher letters. It computes the sorted charge count from prefix sums and subtracts the actual mixed count obtained by removing both pure subalphabet counts. [counts.json](counts.json) contains all 15 rows.

[audit.py](audit.py) recomputes all nine balanced comparisons using subset sums over the possible locations of the actual minimum. It computes the original charge count separately for each pattern and intersects the two rank intervals for each possible tie. Both programs handle the variant by correcting its one changed window and the affected adjacent contexts. The nonconstant minimum-mask calculation uses the pinned endpoints verified in the width-16 construction.

[small.mjs](small.mjs) checks the identity by direct enumeration on every binary-valued rule on the 16 two-letter DNA windows, with the two possible offsets 0 and 1. All 65,536 rules are forward at that width. It exercises every nontrivial split up to swapping groups, every mixed three-bit pattern and both equal and unequal integer letter weights. [Check log](checks.txt).

This supplement builds on the density question of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). Research, code, verification and writing used OpenAI Codex (GPT-6) extensively. These checks are by the same contributor. No independent approval or priority claim is implied.

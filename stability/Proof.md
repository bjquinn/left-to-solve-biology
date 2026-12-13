# Exact single-substitution bounds with fixed choice lists

Let an input be a 16-letter word over A, C, G, T in that order. A rule returns a starting offset from 0 through w−1. Its sample has length k = 17−w. We use w = 8 and w = 16. In a 17-letter word with consecutive windows u, v the displacement is 1 + f(v) − f(u). A forward rule makes every displacement nonnegative. A positive displacement is a **charge**.

Consider all 48 × 4¹⁶ directed changes of a single letter to a different letter. Count an **offset loss** when the start changes. Count a **fragment loss** when the start changes or the text at that start changes. The fragment test requires the original location even if an identical string occurs elsewhere.

**Result.** Among all forward rules satisfying the lists below, the minimum number of directed offset losses is 46,436,087,654 for w = 8 and 37,670,233,440 for w = 16. For w = 8 the minimum number of fragment losses is 122,148,917,390. The optimizing rules for the two objectives can differ. These are conditional optima over specified families. The lists impose an additional restriction beyond forwardness and density.

## 1. The families

Encode a word as a 16-bit mask x with zeros at occurrences of its least letter and ones elsewhere, leftmost bit most significant. Write b for the number of larger letters in the alphabet. A mask with r ones has bʳ concrete fillings for this minimum. For b = 0 there is only the all-T word. The all-ones mask is a sentinel.

Start with T, the byte at each mask in [the width-8 seed](../seed-8-9.bin) or [the width-16 seed](../binary-optimum/offsets.bin). Form a list D(x) of initially all legal offsets.

1. On each binary circle of length 17 with at least two zeros and at least one one, let xᵢ denote the 16-bit window starting at i. Compute the set of absolute targets P = {i + T(xᵢ) modulo 17}. At every i retain in D(xᵢ) only offsets p for which i + p modulo 17 belongs to P. Intersect the restrictions from every occurrence.
2. Pin the zero mask, all one-zero masks and the sentinel to T. For a unique zero at j the seed gives j modulo w.
3. For each consecutive pair x,y on the circles in step 1, remove choices p in D(x) with p > 1 + max D(y), and choices q in D(y) with 1 + q < min D(x). Repeat until stable. The seed survives. These deletions preserve any forward solution to the previous lists. For each minimum with b ≥ 1 an arbitrary concrete filling on either side can be extended on the other side using the indicated bit. The shared minimum remains visible in both windows.

The family consists of **all** forward rules choosing from the resulting lists. A rule may depend on every actual letter in a window. There is no requirement of common decisions for different fillings. [model.py](model.py) computes the lists. [verify.py](verify.py) checks the counts, pins, and agreement with the earlier width-8 choices. Every list contains one or two elements, called L and H, with L = H on fixed masks.

| w | Masks with two choices | Concrete windows with two choices |
|---:|---:|---:|
| 8 | 13,686 | 578,573,784 |
| 16 | 11,955 | 815,727,654 |

The forward inequalities couple these choices.

### Why the sliding count stays fixed

On a circle, the 17 nonnegative displacements sum to 17 by telescoping, and each is at most w. Hence at least ⌈17/w⌉ displacements are positive. Their number is the number of distinct targets modulo 17. Indeed the lifted target positions are nondecreasing through one whole turn, and every positive step starts a new run, with the end joined to the beginning.

On a nonconstant circle with the minimum present at least twice, all windows have the same minimum. The allowed absolute targets are a subset of the seed's targets. The checker enumerates the least rotations and verifies that the seed has exactly ⌈17/w⌉ targets except for the width-16 mask circle `00100100100100101`. On this one, the windows starting at 1, 3 and 9 have singleton lists giving absolute targets 3, 9 and 0 respectively. Thus all three remain forced.

If the minimum is unique, the window hiding it is flanked by windows whose offsets are 0 immediately before it and w−1 immediately after it. Both intervening transitions are charged regardless of the hidden window's offset. Every other window is pinned. Constant words give one charge per linear context. Summing over rotations gives the seed's exact counts on all 4¹⁷ linear contexts. The checker also evaluates each submitted table directly using multiplicities bʳ on the 17-bit masks, with the sentinel in the hidden window.

## 2. From concrete letters to one decision per mask

Fix b ≥ 1. Write sₓ = 0 for L(x) and 1 for H(x), assigning 0 to singleton choices. Initially allow sₓ to vary across fillings. Let tₓ be the fraction choosing high under uniform filling. Three types of edits account for all directed substitutions.

**Different minima.** Count each unordered pair from the endpoint with the larger minimum, then double. For each starting filling there are 3−b choices of a lower letter at each site j. This creates a sole minimum, which selects j modulo w. Each possible start appears 16/w times. For each lower letter exactly 16−16/w sites cost an offset loss, regardless of the original choice. Every site costs a fragment loss because the new sample contains the edit. This also covers b = 0, the constant all-T input.

**Same minimum and mask.** There are b−1 alternative higher letters at each one. The offset cost is at least zero. For the fragment objective every change inside the original sample costs one, whether or not the start moves. Thus the lower bound per filling is (b−1) times the number of ones inside the selected sample. Its expectation is linear in tₓ. A common decision per mask and minimum attains both bounds.

**Same minimum, different masks.** Orient the pair from x to y by changing a zero at j to a one, leaving at least one zero. If x has r ones, the total directed weight is 2bʳ⁺¹. Under uniform assignment the two endpoints have uniform marginals. Let the losses for (low,low), (low,high), (high,low), (high,high) be a, c, d, e. For each objective and mask pair the checker verifies p = c + d − a − e ≥ 0. For binary decisions the loss is exactly

    a + (e−c) sₓ + (c−a) sᵧ + p · 1{sₓ = 1, sᵧ = 0}.

The joint event has probability at least max(0,tₓ−tᵧ) by the marginal probabilities alone.

**Forwardness.** On every relevant sliding pair u,v, low-low and high-high obey the inequality, as checked during construction. When H(u) > L(v) + 1 the combination high-low is forbidden. Uniformly filling the whole 17-letter mask gives uniform marginals on the two windows, so tᵤ ≤ tᵥ. These are the only possible extra restrictions. Changes of minimum across slides are handled by the pinned endpoints.

Choose one uniform threshold θ in (0,1), shared by the whole layer, and set sₓ = 1 if tₓ ≥ θ. This preserves every hard inequality, attains all the joint lower bounds at once, and leaves unary expectations unchanged. The same-mask bounds are tight for each threshold. Some deterministic threshold therefore has cost no greater than the original concrete rule. It suffices to minimize over one binary choice per mask and minimum. The three layers are separable because the different-minimum totals are constant.

## 3. A checkable lower bound

For each b = 1, 2, 3 put high decisions on the source side of a directed cut. Multiply each pair expression by its directed weight. Add a directed arc x → y for its nonnegative penalty. Collect the linear terms, including same-mask costs. For a term t sₓ with t positive put capacity t from x to the sink. For t negative add t to the constant and capacity −t from the source to x. Add capacity 10¹⁵ on u → v for each forbidden high-low combination. Every feasible rule gives a cut with no such arc crossing.

The graph constant plus the value of **any** feasible flow is a lower bound on the cost of every feasible cut. Sum flow conservation on the source side to see this directly. For each table the checker reconstructs the arcs and verifies capacities and conservation. It confirms in each layer that the constant plus the flow value equals the directly counted loss of a feasible rule. The remaining b = 0 contribution is fixed. No assumption about the search algorithm is needed.

Each `.bin` has three blocks of 65,536 single-byte offsets, in order b = 1, 2, 3. Each `.xz` decompresses to the corresponding three concatenated flow vectors in the edge order of `model.graph`, one little-endian unsigned 64-bit integer per arc. See [uniform.json](uniform.json) for edge counts, constants, values and aggregate costs.

For w = 16 the checker also confirms all allowed starts select a minimum letter. A fragment loss without an offset loss occurs only when the chosen minimum changes to a newly introduced lower letter or the reverse edit. The count is fixed by the different-minima calculation. The offset optimizer therefore minimizes fragment losses in this family too.

## 4. Exact cost of escaping both width-16 tests

The [first screening test](../support-16/) and [second screening test](../support-16/five-copies/) each rule out a density improvement when every three- or four-letter support has some passing anchor. To escape one test there must be a support on which every anchor fails. In particular the least letter of that support must fail. Each tested comparison for that anchor is between two fillings of one mask with r ≥ 3 ones and b ≥ 2. The rule must vary on that mask.

The bʳ fillings form a graph joined by single higher-letter changes. Variation implies that some adjacent pair has different choices, by connectivity. There are r(b−1) edge-disjoint paths between this pair. Use the direct edge, the b−2 two-step paths via a third value of their differing coordinate, and (r−1)(b−1) three-step paths that change another coordinate at both endpoints and cross between the modified endpoints. Each path has a disagreement. This costs at least three unordered or six directed offset losses **in addition** to the cut lower bound, which discarded all same-mask offset losses.

To attain the bound, start with the optimized width-16 rule and change only `GCCTCCCCCCCCTCCC` (mask 36872) from offset 1 to 13. Both are allowed. [escape.py](escape.py) checks the eight affected forward inequalities and the net change of zero charges. It checks all 48 incident unordered edits, whose net increase is three. On support C,G,T, every anchor fails both tests. The witnesses use masks with three through six ones, where both screens include every filling with that support regardless of letter order.

Thus the minimum directed offset loss in this family subject to escaping both tests is **37,670,233,446**. This example shows that evading both tests can cost very little stability. It matches the same density and leaves the unrestricted width-16 gap of 788 charges open.

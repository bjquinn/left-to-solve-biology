# Which changes preserve the width-16 score?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

Start from the [published table](../binary-optimum/), using the order A, C, G, T. A decision chooses an offset from 0 to 15 on a particular 16-letter word. Measure the score by counting moves across all $4^{17}$ shifts. The table scores 2,021,161,878.

**Theorem.** Exactly **356,136,556** word decisions can be made independently variable at once, with all other decisions fixed at their reference values. Each variable decision must include its reference option and at least one other. Every combination must be forward and keep the reference score.

If each change must act on a whole class of words with the same counts and the same positions of their minimum, the exact maximum is **348,695** independently variable classes. All those combinations are optimal in the [letter-count model](README.md).

Even allowing dependencies among the changes, **no combination of changes that individually preserve the score can improve it**. This statement applies only to changes tested separately against this particular table. A better rule would have to change some decision that, by itself, would break forwardness or increase the score. The [unrestricted gap](../README.md) is still 788.

## A small example

Use the table except on the three words consisting of twelve As, a permutation of CCG, and a final A. There choose offset 15 in place of 0. In all three cases every preceding window chooses 1 and every following window chooses 14. Each change switches the paid move from the outgoing side to the incoming side. The three windows cannot be consecutive. This rule ties the original while using the additional counts.

The following pairs share all positions of the indicated anchor, with the same set of letters. For each row start both words with twelve copies of the anchor, append the indicated three-letter string and end with one more anchor.

| Anchor | First middle | Second middle | Offsets |
|---|---|---|---|
| A | CCG | CGG | 15 and 0 |
| C | AGG | GAG | 12 and 13 |
| G | ACC | CAC | 12 and 13 |

Thus no anchor passes the [old support test](../support-16/) on this three-letter support. With A as anchor the new condition holds. The first pair has different counts, which the new condition allows.

## Test each window separately

Write b for the number of letters greater than the window minimum. Use a 16-bit mask, with zero at every minimum and one elsewhere, leftmost bit most significant. Let T be the reference array indexed by this mask.

On a step from offset a to d require $a\le1+d$ and charge $[a\le d]$. To test a change at a single word, sum the charges of its incoming and outgoing edges. Count a constant loop once. Other edges keep their old costs.

* A neighbor introducing a smaller letter has that unique minimum at its outer end. The pinned entries $T[32767]=0$ and $T[65534]=15$ always give a move, regardless of the tested offset.
* Except in the two boundary cases below, deleting the first or last symbol leaves at least one minimum. Each side then has one neighboring mask obtained by inserting a minimum and one obtained by inserting a larger letter, with multiplicity b. Check all 16 choices on those edges. On a constant word the self-loop always costs one.
* If a unique minimum is first, the current offset is zero. All $b+1$ predecessors formed with a minimum or larger letter select 1. A positive replacement therefore adds $b+1$ incoming moves. At most b outgoing moves can disappear, since appending the minimum gives a successor with offset 15. A unique minimum at the last position works in reverse. The $b+1$ successors choose 14 and the predecessor obtained by prepending the minimum chooses 0. Neither boundary admits an alternative.
* When $b=0$ the word consists entirely of the greatest letter. All sixteen offsets work, since only the constant loop and the neighbors with a smaller letter occur.

For $b=1,2,3$ the individual tests all give the same 6,227 masks with exactly one alternative each, including the constant mask. Every other mask has only the reference choice at its score, and no forward individual change is cheaper. The constant can switch from 4 to 0. The single-one masks have no alternatives.

These tests also classify single changes to count classes. Distinct words in one class cannot be consecutive. A consecutive pair with the same mask and same minimum would have to use a constant mask, and that class contains one word. Every member of a nonboundary class has the same cost difference for a proposed offset. In a boundary class each member separately has a strict increase for any forward change.

## Check all interactions

A step changing the minimum has a pinned endpoint, so cannot join two distinct variable decisions. When the minimum is unchanged, test every binary shift $u\to v$ between different variable masks. There are 193 of them. The constant loop is handled separately.

For reference offsets a and d and replacement offsets x and y, changing both endpoints introduces a correction to the sum of the individual cost changes. If forward, this correction is

$$[x\le y]+[a\le d]-[x\le d]-[a\le y].$$

Exactly 192 shifts would go backward with both endpoints changed. The only remaining shift is $5461\to10922$, with original offsets 1 and 15 and replacements 0 and 0. Its correction is +1. These corrections add over actual edges because a charge depends on only two decisions. No negative correction exists.

There are 97 source masks and 97 target masks, with no mask in both sets. Keeping all source masks fixed and freeing every other variable mask avoids all interactions. For an upper bound rotate each source word one step left, appending the dropped symbol. Its target is always among the 97 target masks, as checked in both programs. This matches each source to a different target, preserving counts. The inverse rotation recovers the source on concrete words and also on count classes. Thus the pairs are disjoint in either model. At most one member of each pair can be independently variable. The construction attains this limit.

A free mask with k ones contributes $b^k$ words or $\binom{k+b-1}{b-1}$ count classes for $b>0$. The all-greatest word contributes one in either model.

| Minimum | Free words | Free count classes |
|---|---:|---:|
| A | 352,283,464 | 287,413 |
| C | 3,846,961 | 55,151 |
| G | 6,130 | 6,130 |
| T | 1 | 1 |
| **Total** | **356,136,556** | **348,695** |

## Counting the entire family, including dependencies

For each word permit all its individually score-preserving options. For every integer j the coefficient of $z^j$ below counts the forward rules in this family scoring exactly j more moves than the reference.

$$2^{346882435}(3+z)^{2316}\,7^{48}\,15^{30528}\,31^{2290032}.$$

To verify this, group the 193 shifts by the middle fifteen bits. In 48 groups all four possible binary endpoint combinations occur. In the other group only the pair $5461\to10922$ occurs. Every overlap contains a zero. For a fixed concrete middle word and fixed minimum, the four-combination case gives a complete bipartite graph with $b+1$ words on each side. Each variable source has only one suffix of length 15 and each variable target only one prefix. The source and target sets are disjoint. These blocks therefore partition all interacting decisions.

For the large blocks, changes can be made on either side but never on both. There are $2^{b+2}-1$ possibilities per block, counting the unchanged block once. The single-pair case has three choices at no cost and a fourth at cost one. An isolated word contributes a factor of two, except that the greatest constant contributes sixteen.

| Larger letters b | Isolated words | Single pairs | Large blocks |
|---:|---:|---:|---:|
| 1 | 6,033 | 1 | 48 |
| 2 | 3,755,249 | 128 | 30,528 |
| 3 | 343,121,149 | 2,187 | 2,290,032 |

For instance, substituting zero counts every rule in this family that ties the reference. The formula makes no claim about rules that require individually costly changes.

## Checks

[Python](switches.py) works directly from the mask indices and tests the example. [JavaScript](switches.mjs) reconstructs the comparisons with strings, uses the opposite side of the matching for the counts and checks the block decomposition. Run both from this directory. The neighboring binary table is required.

    python -I -B switches.py
    node switches.mjs

[Local results](checks.txt) · [Letter-count theorem](README.md). Both checks were developed with extensive OpenAI Codex assistance. Independent review is pending.

# The best priority rule for every change weight

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

In a 16-letter window, find the first letter present in a fixed priority order. A rule can use the identity of this letter and all its positions to choose **any** position in the window. Its selection must stay put or advance on every shift. For example, in an alphabet ordered A, C, G, T, a window containing A exposes the positions of A. If A is absent but C is present, the rule sees the positions of C instead.

**Four binary tables suffice to minimize the probability of moving in this family**, for every alphabet size $q\ge2$ and every multiplier $h>0$ on changes. This extends the [earlier result for a limited range of multipliers](../alternation-16/#a-consequence-for-four-letters). It leaves open the minimum for general four-letter rules that can see the entire window.

## Formula

Each oriented word of length 17 has weight $h$ to the power of its number of changes, including the last-to-first edge. Repeats have weight one. The letters are symmetric, so all priority orders give the same optimum. The total mass and the contribution of the baseline moves are

$$Z_q=(1+(q-1)h)^{17}+(q-1)(1-h)^{17},\qquad B_q=q+2(Z_q-q)/17.$$

Indeed the matrix with diagonal 1 and off-diagonal $h$ has eigenvalue $1+(q-1)h$ on the constant vector and $1-h$ on its orthogonal complement. Take the trace of its seventeenth power. Each of the $q$ constant words moves once. Every other circle has 17 distinct rotations and costs at least two moves.

Define

$$\Psi(x)=\min\{x^7,x^6,2x^5+10x^4+6x^3\},$$

$$\Phi(x)=\min\{x^7,x^6,4x^5+5x^4+3x^3\}.$$

Then the minimum move probability among priority rules is

$$\frac{B_q+\Psi(h^2)+\sum_{m=2}^{q-1}\Phi(mh^2)}{Z_q}.$$

For $q=2$ the sum is empty. For $q=4$ at $h=1$, the extra cost is $1+64+729=794$ moves out of $4^{17}$ shifts. A later section explains the gap to the unrestricted lower bound.

## Proof

Group the nonconstant circles by their first present letter in priority order. In a given group call this letter the anchor and let $m$ be the number of later letters. Mark the anchor by 0 and the others by 1. Each nonconstant binary mask has period 17, so filling the ones for one fixed orientation of that mask counts each underlying letter circle once.

A run of ones has $m$ choices at its first position, and contributes $h$ on entering and $h$ on leaving. Given any preceding letter in the run, the next letter has total weight $1+(m-1)h$. Thus with $j$ runs of ones and $\ell$ occurrences of the adjacent pair 11, the summed weight per orientation is exactly $x^jz^\ell$, where

$$x=mh^2,\qquad z=1+(m-1)h.$$

The choice on every window containing the anchor is determined by its mask. Only a circle with a single anchor can hide it from a window. All such masks are rotations of the same mask. Complete the binary table at the all-ones window using the offset from a filling with the fewest moves on this circle. This completion is forward since its two adjacent shifts occur in that filling. It costs no more moves than any other filling on this mask and leaves the other nonconstant masks unchanged. This is the [layer argument](../six-exceptions/Priority.md#how-a-layer-reduces-to-two-symbols). Hence every rule pays at least the [binary minimum](README.md) $D(x,z)$ on this group above the baseline.

* For $m=1$ we have $z=1$, so the minimum is $\Psi(h^2)$.
* For $m\ge3$, $(m-1)^2\ge m$ gives $x\le z^2$, so the minimum is $\Phi(x)$.
* For $m=2$ the same result applies if $x\le z^2$. Otherwise $2h^2>(1+h)^2$, so $h>1+\sqrt2$. Now $z>3$ and $x<2z^2$. The second region in the [binary theorem](README.md#exact-regions) gives $\Phi(x)$ again.

The lower bounds can all be attained at once. When $m\ge2$ choose the cheapest of the tables $A,P,Q$ in the [binary table list](README.md#five-rules). They have offsets 0 and 15 on windows 32767 and 65534, respectively. Those are the windows immediately before and after the sole zero disappears. For any offset $s$ supplied by the next group, the two advances are $1+s$ and $16-s$. Both are positive, so changing this hidden offset preserves the cost and the forward condition. When $m=1$ use the cheapest of $A,P,U$ and keep its actual all-ones entry for the constant window of the final letter. Every shift belongs to one of these circles or is a constant self-loop. This proves the formula.

## What unrestricted rules might save

Restricting a general forward rule to each two-letter alphabet gives the lower bound $\binom q2\Psi(h^2)$ on its excess before division by $Z_q$. The nonconstant circles counted on distinct pairs are disjoint. At $q=4,h=1$ the difference from 794 is **788 moves**. Whether the full information in the window can close any or all of that gap remains open here.

For each fixed $q\ge3$, the unrestricted minimum excess probability has order $h^{-7}$ as $h$ grows. Indeed, $Z_q$ has leading term $((q-1)^{17}-(q-1))h^{17}$, while both the pair lower bound and priority upper bound have degree 10 for large $h$. Their leading coefficients are $2\binom q2$ and $2+4\sum_{m=2}^{q-1}m^5$, respectively. For four letters these are 12 and 1102. The argument determines the order of decay, leaving the leading coefficient for unrestricted rules undetermined.

## Reproduce the construction

From Python in this directory, use labels 0 through $q-1$ in priority order and put the oldest letter first.

    from fractions import Fraction
    from scores import priority
    probability, pick = priority(4, Fraction(5, 2))
    print(probability)
    print(pick([0, 1, 3, 2] * 4))

[Python](scores.py) constructs the rule and returns a zero-based offset. A [separate calculation](four.mjs) for four letters sums the weighted fillings of each nonconstant mask by tracking the first and last letters of a partial filling. This permits the final edge to be priced explicitly. The [test log](checks.txt) records agreement at eight positive multipliers. These examples check the implementation. The proof for all positive multipliers uses the binary exclusions and the reduction above.

This is a research supplement to draft 5.2. OpenAI Codex assisted extensively with the research, proofs, implementation and writing. Independent review is pending.

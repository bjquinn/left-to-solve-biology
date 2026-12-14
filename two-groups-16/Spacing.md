# How far can a forward sampler move the extra cost?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

On a circular binary word of length 17, mark as many ones as possible without marking neighbors, including across the end. Write $s$ for that maximum. For example, three runs of lengths 1, 2 and 5 give $s=1+1+3=5$. Each run contributes half its length rounded up. The constant circles give 0 and 8.

We choose one position in every sixteen-bit window. The marked position may stay still or advance when the window slides. Each word of length 17 specifies one shift, from its first sixteen bits to its last sixteen. Weight that shift by $x^s$, for any $x>0$. Which forward rule minimizes the probability of moving?

**The exact weighted count above the two-move baseline is**

$$\Phi(x)=\min\{x^7,\ x^6,\ 4x^5+5x^4+3x^3\}.$$

The three terms correspond to rules [A](../six-exceptions/21141.bin), [P](../six-exceptions/18725.bin) and [Q](../threshold-16/offsets.bin). Use a cheapest rule, indexing its bytes by the sixteen bits with the oldest bit first. Each byte is the offset from the left, starting at zero. These are optima over **all** forward binary rules of this width.

For $x<1$, the highest spacing class, $s=8$, is cheapest. The new exclusion below proves that some extra move must occur outside this class. A achieves just one extra at $s=7$. For $x\ge1$ the [separated-position lemma](Proof.md#a-binary-lower-bound-using-separated-positions) already gives the formula.

## Other prices and normalization

Give a word of spacing $i$ a nonnegative price $p_i$. The geometric case uses $p_i=x^i$. The numbers $n_i$ of nonconstant rotation classes at $i=1,\ldots,8$ are

$$2,\ 28,\ 208,\ 880,\ 2112,\ 2688,\ 1536,\ 256.$$

Each class contains 17 words, since 17 is prime. The two constant words contribute one move each. On a nonconstant circle the 17 advances are nonnegative, at most 16 each and sum to 17, so at least two are positive. With mass $Z>0$ and baseline $B$ we obtain

$$Z=p_0+p_8+17\sum_{i=1}^8 n_i p_i,\qquad B=p_0+p_8+2\sum_{i=1}^8 n_i p_i.$$

If $D$ is the minimum cost of positive advances beyond this baseline, the minimum move probability is $(B+D)/Z$. There is no ordering condition on $p_0$.

* For $p_1\ge\cdots\ge p_8$, we have $D=p_7$.
* For $p_1\le\cdots\le p_8$, put $L=\min(p_6,4p_5+5p_4+3p_3)$. We have $D=L$ whenever
  $$L\le\min(6p_5,\ 5p_5+2p_4,\ 4p_5+6p_4).$$

The second condition suffices for all geometric prices with $x\ge1$. For $1\le x\le5$ each entry on the right covers $x^6$ since $x^2\le4x+5$. For $x\ge5$ each covers $4x^5+5x^4+3x^3$ by dividing by $x^4$ and comparing with $4x+5+3/x$. We leave other price curves open.

## Proof

Write $F_i$ for the number of extra moves counted with multiplicity on the nonconstant classes of spacing $i$. The [table census](test.py) verifies the following profiles, with every unlisted count zero.

| Rule | Extra moves |
|---|---|
| A | $F_7=1$ |
| P | $F_6=1$ |
| Q | $F_5=4,\ F_4=5,\ F_3=3$ |

**New exclusion.** No forward table can have $F_1=\cdots=F_7=0$, even with $F_8$ unrestricted. The [mask](low-used.gz) and [contradiction proof](low-proof.gz) check this using the [binary encoding](Proof.md#how-to-check-the-exclusions). In the case named `low` both readers impose forwardness everywhere. On each of the 7,454 nonconstant circles of spacing at most seven, impose the following necessary conditions for having only two visited positions. Flag each visited position. If positions $a,b$ are flagged, the window omitting $a$ must select $b$. No such condition is imposed on the 256 remaining circles.

Indeed a nonnegative advance sequence completing one turn visits exactly as many distinct positions as there are positive advances. If only two are visited, the conditions follow. A valid table with the proposed zero counts would satisfy every clause by using the true offset thresholds and visited positions. The two readers regenerate the clauses and check a contradiction using 1,021,378 of them and 58,316 proof lines. This proves the exclusion. For nonincreasing prices at least one extra therefore costs at least $p_7$, and A attains the bound.

For nondecreasing prices, an extra at spacing at least six costs at least $p_6$. If there is none, the [four earlier exclusions](Proof.md#a-binary-lower-bound-using-separated-positions) force $F_5\ge4$. Six or more at level five cost at least $6p_5$. Exactly five force at least two at level four. Exactly four force at least five at level four. If there are six or more at level four the cost is at least $4p_5+6p_4$. Otherwise at least three at level three are forced. Under the stated condition every case costs at least $L$, and P or Q attains it.

## Reproduction

From this directory use Python 3.10+ and Node.js. The [calculator](spacing.py) checks all 131,072 oriented words by a path recurrence and compares the weighted counts of A, P and Q. Use `geometric("1/2")` for a ratio or `solve(prices)` with nine rational prices in order from 0 to 8. Unsupported curves raise an error.

    python -I -B spacing.py
    python -I -B test.py
    node replay.mjs low
    python -I -B verify.py low --native

The [JavaScript checker](replay.mjs) uses built-in modules. The [Python checker](verify.py) uses python-sat with `--native`. Omitting that option uses the slower standard-library implementation. Replace `low` with `separated`, `four`, `tight` and `five` to check the previous exclusions. [Recorded checks](spacing-checks.txt) cover all five cases.

This is a mathematical sampling model. No real-data speedup has been measured. OpenAI Codex contributed substantially to the research, proof searches, software, checks and writing. The checks are local. We claim no independent review, formal acceptance or priority.

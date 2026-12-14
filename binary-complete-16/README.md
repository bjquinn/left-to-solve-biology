# Six tables solve binary forward sampling at width 16 under circular pair weights

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A rule looks at sixteen bits and marks one position. As the window slides one bit, the mark can stay where it was or move right. What is the smallest possible probability that it moves?

**For any choice of positive pair weights in the circular model, the optimum is the best of six fixed rules after naming the bits appropriately. Six is the smallest possible collection.** If the bit names must stay fixed, exactly twelve tables suffice and are necessary. Each table fits in 64 KiB with one byte per offset.

[Proof](Proof.md) · [Exact calculator and selector](optimum.py) · [Independent count](direct.mjs) · [Reproduction](#reproduction) · [Recorded checks](checks.txt)

The [previous result](../phase-16/) left part of the range $1<z<3$ open, where $z$ is the ratio of the larger to the smaller repeat weight. Fourteen new exclusions and a proof of 43 inequalities close that gap. The smaller ratios reveal two more points where three rules tie.

![Six optimal rules, with a close view of two triple ties](regions.svg)

The dots identify the three repeat-weight ratios at which a rule enters the list of winners. The right panel enlarges the two closest points. The [figure](figure.py) uses rounded coordinates. The exact comparisons below determine the boundaries.

Combining binary tables can change the optimum. The [priority supplement](../priority-join-16/) shows exactly when this happens on three and four letters with a distinguished first letter and specially weighted transitions to and from it.

## What changes in a concrete example?

Give 00 weight 1, 01 weight $x$, 10 weight 1 and 11 weight 2. At $x=11$ the best rule is $Q$. At 12 it becomes $V$. At 24 two rules tie, and above 24 the best of the six is $G$.

| $x$ | $Q$ | $V$ | $G$ |
|---:|---:|---:|---:|
| 11 | **721,402** | 728,057 | 918,390 |
| 12 | 1,104,192 | **1,085,184** | 1,334,016 |
| 24 | 33,550,848 | **28,588,032** | **28,588,032** |
| 25 | 41,062,500 | 34,796,875 | **34,406,250** |

These are weighted counts above a common baseline. At 12 the difference between $Q$ and $V$ is 19,008 out of total weight 762,939,322,053, about **0.025 moves per million shifts**. The theorem gives an exact benchmark and a way to attain it. We have no measured speedup on sequence data. The unrestricted problem on four DNA letters remains open, with a gap of 788 moves in the uniform count.

## Model and answer

Assign weights $a,b,c,d$ to the pairs 00, 01, 10, 11, respectively. A 17-bit word has probability proportional to the product of its 17 pair weights **including the closing edge**. Compare the marks in the first and last sixteen bits. The closing edge matters. An ordinary linear sample from a Markov chain has different boundary conditions.

A deterministic table $T$ takes a window to an offset in $\{0,\ldots,15\}$. For every shift $u\to v$, require $1+T[v]-T[u]\ge0$. A positive value is a move. We minimize over all such tables. The question comes from forward sampling as studied by [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736).

For positive weights first exchange bit names if $a>d$, replacing $(a,b,c,d)$ with $(d,c,b,a)$. Use the resulting weights to define

$$x=bc/a^2,\qquad z=d/a\ge1,\qquad S=z^2+z,\qquad m=z^4+z^3,\qquad B=Sz^3+4.$$

Let $Z$ be the trace of the seventeenth power of the matrix with rows $(a,b)$ and $(c,d)$. Write $K=a^{17}+d^{17}$. Take $F$ to be the minimum of the six costs in the table.

| Rule and offsets | Cost above the baseline in units of $a^{17}x^4$ |
|---|---|
| [$A$](../six-exceptions/21141.bin) | $x^3$ |
| [$P$](../six-exceptions/18725.bin) | $x^2$ |
| [$Q$](../threshold-16/offsets.bin) | $4x+5+3/x$ |
| [$N$](../six-rules-16/bridge.bin) | $3x+3S+4+(S+3)/x$ |
| [$V$](../high-change-16/cross.bin) | $3x+S+6+B/x$ |
| [$G$](../high-change-16/stair.bin) | $2x+S+6+m+B/x$ |

**The minimum move probability is**

$$\frac{K+2(Z-K)/17+a^{17}x^4 F}{Z}.$$

Use a minimizing table, indexing the window by its binary value with the oldest bit most significant. If the bit names were exchanged, complement all input bits before looking up the offset. The [calculator](optimum.py) also handles nonnegative weights for which $Z>0$. If any weight vanishes the minimum equals the baseline divided by $Z$.

## Three critical ratios

At a fixed repeat ratio $z$, increase $x$ from zero. Each row gives the winning rules in order, with adjacent rules tying at the indicated switches. The three critical values are

$$z_1\approx1.28452553539,\qquad z_2\approx1.34211659542,\qquad z_3\approx6.75007943798.$$

| Range | Order of the winners | Switches in $x$ |
|---|---|---|
| $1\le z<z_1$ | $A,P,G$ | $1,\psi$ |
| $z_1<z<z_2$ | $A,P,Q,G$ | $1,\alpha,\eta$ |
| $z_2<z<z_3$ | $A,P,Q,V,G$ | $1,\alpha,\rho,m$ |
| $z>z_3$ | $A,P,Q,N,V,G$ | $1,\alpha,\beta,\gamma,m$ |

At $z_1$ the three rules $P,Q,G$ tie at $\psi=\alpha=\eta$. At $z_2$ the three rules $Q,V,G$ tie at $\eta=\rho=m$. At $z_3$ the three rules $Q,N,V$ tie at $\rho=\beta=\gamma$. In each case take either neighboring row and collapse the interval of zero length. There can be other tables with the same cost.

Here $\gamma=(S(z^3-1)+1)/(2(S-1))$. The remaining switches are the unique positive roots, in $u$, of the following equations.

| Switch | Equation |
|---|---|
| $\psi$ | $u^3=2u^2+(6+S+m)u+B$ |
| $\alpha$ | $u^3=4u^2+5u+3$ |
| $\eta$ | $2u^2=(1+S+m)u+B-3$ |
| $\rho$ | $u^2=(S+1)u+B-3$ |
| $\beta$ | $u^2=(3S-1)u+S$ |

The exact definitions of $z_1,z_2,z_3$ are the unique solutions on $z\ge1$ of $\eta=\alpha$, $\rho=m$, $\beta=\gamma$, respectively. See the [proof](Proof.md) for the order, the minimum library size and the finite exclusions.

## Using the result

With Python 3.10 or later in this directory, the formula alone needs only [optimum.py](optimum.py). The selector additionally reads the chosen table from its sibling directory.

    from optimum import optimum, selector
    r = optimum(1, 12, 1, 2)
    assert r.winners == "V"
    print(r.probability)
    assert optimum(1, 24, 1, 2).winners == "VG"
    choose = selector(1, 12, 1, 2)
    print(choose(12345))

Use integers, decimal strings or fractions for exact inputs. The selector returns the first listed winner at a tie. It returns an offset, so add the starting index of the window to get the marked position.

## Reproduction

Use a full checkout or the research ZIP with sibling folders intact. Run in this directory with assertions enabled.

    python -I -B optimum.py
    node direct.mjs
    python -I -B test.py
    python -I -B rectangles.py
    node rectangles.mjs

The [rotation census](optimum.py) checks all six tables and their complements. The [direct count](direct.mjs) considers all 131,072 oriented words for 100 matrices. [Switch tests](test.py) include rational brackets of width $10^{-11}$ for all three critical ratios. The two rectangle programs prove the cost inequalities over entire intervals by integer arithmetic. The figure can be regenerated by saving standard output from `python -I -B figure.py` as UTF-8.

Run `python -I -B test.py --all` with Node.js installed to replay all 46 finite exclusions in the chain, including 32 earlier ones. To check just the fourteen new ones, run the following commands. The [Python reader](verify.py) is an alternative to the [JavaScript reader](replay.mjs). For example, use `python -I -B verify.py six`. An optional `--native` switch uses `python-sat==1.9.dev27` for propagation.

    node replay.mjs first
    node replay.mjs second
    node replay.mjs third
    node replay.mjs rise
    node replay.mjs four
    node replay.mjs six
    node replay.mjs eleven
    node replay.mjs ridge
    node replay.mjs alone
    node replay.mjs short
    node replay.mjs raise2
    node replay.mjs raise3
    node replay.mjs raise5
    node replay.mjs raise4

The [recorded results](checks.txt) include both readers. Earlier exclusions and the large-ratio theorem have their own checks in the [replay guide](../REPLAY.md).

This supplement is separate from draft 5.2. OpenAI Codex assisted extensively with research, computation, proof development, testing and writing. These are local checks. Independent review is pending.

# When does the sixth sampling rule help?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

A rule looks at a 16-bit window and marks one of its positions. When the window slides by one bit, the mark can stay put or move right. We seek a rule that moves as rarely as possible.

**Five fixed rules suffice for one range of weights. A sixth enters at a precisely determined threshold.** At that point three of the rules tie. The sixth then has an interval where it beats all five others. This note determines exactly when that rule is optimal over all positive weights. It also extends the [previous complete formula](../six-rules-16/) from repeat-weight ratios of at least 12 down to **3**.

[Proof](Proof.md) · [Python selector](phase.py) · [Direct enumeration](direct.mjs) · [Tests](test.py) · [Recorded checks](checks.txt)

The [complete binary result](../binary-complete-16/) extends the formula to every ratio and proves that six tables are necessary.

## Two examples

Give the bit pairs 00, 01, 10 and 11 respective weights $1,x,1,z$. The entries below count weighted moves above a common baseline at each input. Smaller is better. The winning rule in each row is optimal among **all deterministic forward tables** for the circular model defined below.

| $z$ | $x$ | Rule $Q$ | Rule $N$ | Rule $V$ |
|---:|---:|---:|---:|---:|
| 3 | 25 | **41,062,500** | 45,156,250 | 41,453,125 |
| 3 | 26 | 49,863,112 | 54,186,808 | **49,634,624** |
| 7 | 167 | **523,470,896,422** | 523,731,714,350 | 527,378,507,879 |
| 7 | 168 | 539,308,482,048 | **538,777,419,264** | 541,968,537,600 |
| 7 | 174 | 642,577,763,448 | **636,456,319,560** | 636,524,803,872 |
| 7 | 175 | 661,228,968,750 | 654,025,968,750 | **653,506,109,375** |

At $z=3$ the optimum passes directly from $Q$ to $V$ at $x\approx25.664$. At $z=7$ the sixth rule $N$ is optimal from $x\approx167.335$ to $x\approx174.118$. Its advantage over $Q$ at 168 is 531,062,784 weighted moves out of a total weight of 1,118,244,275,137,123,827,848. This changes the move probability by only about $4.75\times10^{-13}$. The main result is a mathematical limit. No speedup has been measured on sequence data.

## Model

Use positive edge weights $a,b,c,d$ in the order 00, 01, 10, 11. Exchange bit names if necessary so that $a\le d$. Set

$$x=bc/a^2,\qquad z=d/a,\qquad S=z^2+z,\qquad m=z^4+z^3.$$

Sample a 17-bit word with probability proportional to the product of its edge weights, **including the closing edge**. Compare the positions marked in its first and last 16 bits. This is the [circular model](../unequal-16/#model). It differs from taking a length-17 path from a linear Markov chain.

Let $Z$ be the trace of the seventeenth power of the matrix with rows $(a,b)$ and $(c,d)$, and put $K=a^{17}+d^{17}$. The constant words contribute $K$ moves by weight. All other circles have 17 distinct rotations. Over one turn the advances sum to 17 and each advance is at most 16. Thus at least two are positive. This gives the baseline $K+2(Z-K)/17$.

## Complete formula for $z\ge3$

Take $F$ to be the **minimum** of the following six costs. Each table contains 65,536 one-byte offsets in the range 0 through 15. The oldest bit is the most significant bit of the index.

| Rule | Cost in units of $a^{17}x^4$ above the baseline |
|---|---|
| [$A$](../six-exceptions/21141.bin) | $x^3$ |
| [$P$](../six-exceptions/18725.bin) | $x^2$ |
| [$Q$](../threshold-16/offsets.bin) | $4x+5+3/x$ |
| [$N$](../six-rules-16/bridge.bin) | $3x+3S+4+(S+3)/x$ |
| [$V$](../high-change-16/cross.bin) | $3x+S+6+(Sz^3+4)/x$ |
| [$G$](../high-change-16/stair.bin) | $2x+S+6+m+(Sz^3+4)/x$ |

The least possible move probability is

$$\frac{K+2(Z-K)/17+a^{17}x^4 F}{Z}.$$

For the exact switches, let $\alpha,\beta,\rho$ be the unique positive roots of the following equations in $u$, respectively.

$$u^3=4u^2+5u+3,\qquad u^2=(3S-1)u+S,\qquad u^2=(S+1)u+Sz^3+1.$$

Let $\gamma=(S(z^3-1)+1)/(2(S-1))$. Define $z_*$ by $\beta=\gamma$. There is exactly one such ratio $z\ge1$, with

$$6.75007943798<z_*<6.75007943799.$$

The rows give the order of optimal rules as $x$ increases from zero to infinity. Neighboring rules tie at their switch.

| Repeat-weight ratio | Optimal rules | Switches |
|---|---|---|
| $3\le z<z_*$ | $A,P,Q,V,G$ | $1,\alpha,\rho,m$ |
| $z=z_*$ | $A,P,Q,V,G$ with $N$ joining the middle tie | $1,\alpha,\rho=\beta=\gamma,m$ |
| $z>z_*$ | $A,P,Q,N,V,G$ | $1,\alpha,\beta,\gamma,m$ |

At the triple tie $x\approx156.276$. No uniqueness among all possible tables is claimed.

## Exact test for rule N at every ratio

For **every** $z\ge1$ and $x>0$, $N$ is optimal if and only if

$$x^2\ge(3S-1)x+S\quad\text{and}\quad 2(S-1)x\le S(z^3-1)+1.$$

The two inequalities can hold together only at $z\ge z_*$. Even where the full optimum is unknown, comparison with $Q$ and $V$ rules out $N$. The result does not assert that 3 is the smallest ratio for which the complete formula holds. The [next proof](../binary-complete-16/Proof.md) covers $1<z<3$. The original unrestricted four-letter problem also remains open, with a gap of 788 moves.

## Reproduction

Use the full research archive or a checkout with the sibling directories intact. Run from this directory with Node.js and Python 3.10 or later, with assertions enabled.

    python -I -B phase.py
    node direct.mjs
    python -I -B test.py
    node replay.mjs residue
    python -I -B verify.py residue

The [Python selector](phase.py) uses exact rational comparisons. It inherits the earlier bounds when $z<3$. Its function `optimal_bridge(x,z)` tests the two inequalities for $N$ throughout the positive domain after normalization. For example, from this directory in Python use

    from phase import bounds, optimal_bridge, selector
    assert optimal_bridge(168,7)
    assert not optimal_bridge(26,3)
    result = bounds(1,26,1,3)
    assert result.lower == result.upper
    choose = selector(1,26,1,3)
    print(choose(12345))

The [Python census](../six-rules-16/six.py) groups rotations. [JavaScript](direct.mjs) separately checks every shift and evaluates all 131,072 words on 68 weight matrices. [Rational checks](test.py) cover both sides of the critical ratio, both switch orders, ties and intermediate inequalities. These examples supplement the [proof](Proof.md). The two certificate readers reconstruct the clauses independently. The optional Python flag `--native` uses `python-sat==1.9.dev27` for propagation. See the [replay guide](../REPLAY.md) for earlier results used in this proof.

This supplement is separate from draft 5.2. OpenAI Codex assisted extensively with research, computation, proofs, testing and writing. The checks are local. Independent review is pending.

# Counterexamples at every width one less than a multiple of 17

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · Computer-assisted result · Independent review pending

The obstruction at width 16 persists at widths **33, 50, 67, 84, ...**. One finite contradiction suffices for the whole sequence. This is an extension of the [width-16 result](../counterexample-16-1/), using a separate proof with a relaxed range for the offsets.

## Statement

Take integers $q\ge 2$, $s\ge 1$, $n=17s$ and $\lceil n/2\rceil\le w<n$. Set $k=n-w$. A forward rule takes $n-1$ letters and returns a starting offset between $0$ and $w-1$. Write $C$ for the number of length-$n$ words on which the absolute selected position advances as we slide the window by one.

For every such rule,

$$C \ge \sum_{p\mid n} M_q(p)\lceil p/w\rceil + \binom{q}{2} q^{s-1}.$$

Here $M_q(p)$ counts primitive rotation classes of length $p$. Divide by $q^n$ for the uniform density. The sum alone is the [Kille et al. lower bound](https://doi.org/10.1093/bioinformatics/btae736). In particular, taking $k=1$ and $w=17s-1$ satisfies their Conjecture 1 hypothesis for every $s$. The positive extra term contradicts equality in each case. For the other widths in the statement we prove a strict gap without assuming they satisfy the hypothesis.

| DNA width at k = 1 | Added charges guaranteed | Lower bound on charges |
|---:|---:|---:|
| 16 | 6 | 2,021,161,090 |
| 33 | 24 | 17,361,641,481,138,401,554 |
| 50 | 96 | 198,847,152,976,977,161,019,427,559,180 |
| 67 | 384 | 2,562,126,056,816,477,842,547,761,750,074,995,353,444 |

These are lower bounds. Even a very small strict gap is enough to refute equality. It implies no practical speed improvement.

## Finite lemma with one extra offset

Let $F$ be any table on 16-bit strings taking integer values **0 through 16 inclusive**. For every binary 17-bit word, let $u,v$ be its prefix and suffix of length 16 and require

$$D=1+F(v)-F(u)\ge 0.$$

Then some nonconstant binary circle has **at least three** rotations with $D>0$.

The range includes an extra value. On a circle, an advance of 17 and a single positive step are permitted here. The earlier two-target proof alone would not justify this lemma. The new proof checks a separate finite contradiction, described below.

## Embedding the lemma

Pick two alphabet letters to represent 0 and 1 in a fixed order. Pick an arbitrary filler string $B$ of length $s-1$. At scale one this string is empty. For a 16-bit string $u$ define

$$W(u)=B u_1 B u_2 B\cdots B u_{16} B,\qquad F(u)=\left\lfloor f(W(u))/s\right\rfloor.$$

The argument of $f$ has length $17s-1$. The offsets of $f$ lie in $[0,17s-2]$, so $0\le F\le16$. For adjacent binary windows $u,v$, shifting the expanded window by $s$ letters takes $W(u)$ to $W(v)$. Write $f(W(u))=sF(u)+r_u$ with $0\le r_u<s$. The total absolute advance over those $s$ ordinary shifts is

$$J=s+f(W(v))-f(W(u))=sD+r_v-r_u.$$

Forwardness gives $J\ge0$. If $D<0$ we would have $J\le -1$. If $D>0$ we have $J\ge 1$, so at least one ordinary shift is charged.

Apply the lemma. Expand the offending binary circle into 17 consecutive groups $x_i B$. The aligned windows start just after a variable letter. The 17 blocks of $s$ shifts partition the $n$ ordinary steps. At least three separate blocks contain charges.

## No double counting

In this expanded circle exactly one residue class modulo $s$ is nonconstant. The other residue classes spell the fixed filler, even if some filler letters coincide with the two chosen symbols. A period must preserve the varying residue and is therefore a multiple of $s$. The varying letters have period 17 by primality and nonconstancy, so the expanded word has period $17s$. Its ordinary necklace contribution is exactly two because $n/2\le w<n$.

A rotation preserves the unordered pair of varying letters. Starting just after a varying position recovers $B$ in order. Thus two different choices of the pair or filler cannot yield the same rotation class. There are $\binom{q}{2} q^{s-1}$ choices. Each gives at least one extra charge. For every other class of period $p$, the $p$ advances telescope to $p$ and each is at most $w$, giving the ordinary contribution $\lceil p/w\rceil$. This proves the bound.

## Certificate for the lemma

[replay.py](replay.py) regenerates 5,740,110 clauses on 1,410,948 variable indices. A clause is a disjunction of signed variables. Negating a literal reverses its sign.

* Variable $16u+j$ means $F(u)\ge j$, with $1\le j\le16$ and the most significant bit first. Thresholds are nested.
* Variable $H_t=16\cdot 2^{16}+t$ flags a positive step for the 17-bit word $t$. Write $Z(u,j)$ for a threshold. Forwardness requires $Z(u,j)\Rightarrow Z(v,j-1)$ for $j=2,\ldots,16$.
* When the flag is false, force $Z(u,1)$, forbid $Z(v,16)$ and impose $Z(v,j-1)\Rightarrow Z(u,j)$ for the same indices. Together these give $F(u)=F(v)+1$. Thus every positive step must have a flag. Constants already have positive steps and are outside the lemma.
* On each of the 7,710 nonconstant rotation classes, a sequential counter allows at most two flags. Its first level propagates the presence of one flag in a prefix, its second propagates the presence of two, and a third flag is forbidden. The actual prefix counts extend any assignment having at most two flags. Unneeded end variables are omitted. The counter occupies 30 fresh variables per class.

If the lemma were false, flagging exactly the positive steps and filling in the prefix counts would satisfy all these clauses. The [trace](coarse.rup.gz) contains 505,109 zero-terminated lines. To accept an added clause, assume each of its literals false and check that unit propagation conflicts. A contradiction on permanent units suffices to finish. The final line is empty apart from its terminator. The proof was found with Glucose3. Replay uses MiniSat22 for propagation and does not call its search method.

## Reproduce

Run `python -I counts.py` for exact examples and small-scale checks of the circle expansion, using only the standard library. The counts do not verify the finite lemma.

Install `python-sat==1.9.dev27` in a separate Python environment and run `python -I replay.py` there for the full proof. The proof is substantially more expensive to check than the original width-16 certificate. Use [checks.txt](checks.txt) for the local validation record. An optional second generator in [compare.py](compare.py) reconstructs the clauses using actual strings and the PySAT counter. Run it with `python compare.py` from this directory using the same environment to compare all 5,740,110 clauses and check the trace syntax. The compressed proof SHA-256 is `29c2e223ce9fa650dd06b8efe94ac212eb197e45c9539fcaf3c8f0dd25df390c`.

The optional `--first L --last H` arguments check deductions $L$ through $H$ inclusive with earlier deductions provisionally assumed. When splitting the work, check the **same** file from 1 through 505109 with no gaps. Induction on the intervals justifies every earlier assumption. A partial run alone cannot verify the theorem.

This supplement was developed with extensive assistance from OpenAI Codex (GPT-6) in the research, proof, programming and exposition. No external review, Lean verification or claim of priority is implied.

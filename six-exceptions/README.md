# Six possible locations for the extra move

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

The [optimal binary rule](../binary-optimum/) makes 15,423 moves across the 131,072 binary inputs of length 17. Exactly one of these moves is above the bound obtained by counting rotation classes. Where can that move occur?

**Theorem.** For window width 16 and sample length 1, exactly **six** binary rotation classes can be the sole exceptional class of a forward rule. Each is attainable with just one extra move. Even allowing more than one extra move on that single class gives no further locations.

Write each class as the smallest of its 17 rotations, read as a binary integer. The linked files are concrete rules for the three examples in the first column. Interchanging zero and one gives the other column.

| Rule | Smallest rotation | Ones | Class after interchanging letters |
|---|---|---:|---:|
| [18725](18725.bin) | 00100100100100101 | 6 | 46811 |
| [19093](19093.bin) | 00100101010010101 | 7 | 44379 |
| [21141](21141.bin) | 00101001010010101 | 7 | 44395 |

All three patterns read the same backwards after a rotation. In each, consecutive ones on the circle are separated by either one or two zeros. Those spacing conditions alone do not suffice. For example, 00100100101010101 has the same spacing property and cannot be the only exception.

## Consequence for four letters

On any fixed pair of letters, a four-letter rule restricts to a forward binary rule. Different pairs have disjoint nonconstant rotation classes. Therefore a rule attaining the current lower endpoint of **2,021,161,090** must have precisely one extra move on each of the six pairs. For each pair its location is one of the six classes above. No other nonconstant class can cost more than two.

This narrows the possible patterns at equality to at most $6^6=46{,}656$ choices before testing compatibility with words that use more letters. These are patterns of excess costs, not full decision tables. We have not shown that any of them extends to equality. The upper endpoint remains 2,021,161,878.

More generally, if even one exceptional class on a given pair is outside the list, there must be at least two exceptional classes on that pair. Each such pair raises the lower endpoint for that rule by at least one.

### Wider windows with the same pattern restriction

Let $n=17s$ and $\lceil n/2\rceil\le w\le16s$, where $s\ge1$. The window sees $n-1$ letters, with offsets from 0 to $w-1$. The [multiples-of-17 argument](../multiples-of-17/) gives at least one extra move for every unordered pair and every fixed filler word $B$ of length $s-1$. If that lower bound is attained, each of these exceptions must again use one of the six patterns.

To see this, replace each bit on a 17-bit circle by the corresponding letter of the pair followed by $B$. At a variable hole the visible window is $B u_1 B u_2\cdots B u_{16} B$. Divide its offset by $s$ and take the floor. The resulting binary table takes values in 0 through 15 because $w\le16s$. If two consecutive coarse offsets differ by $D-1$, the advance across those $s$ actual shifts is $sD+r'-r$ with $0\le r,r'<s$. It follows that $D\ge0$, and $D>0$ requires a real move in that block.

A single extra move among the expanded circles thus allows at most one extra move in the binary rule. The binary lower bound forces one. The classification identifies its possible locations. The expanded nonconstant circles have period $17s$ and are disjoint across pairs and fillers because only one residue class modulo $s$ varies. The wider interval $16s<w<17s$ in the earlier lower bound permits an additional coarse offset, so this argument does not classify locations there.

## A weighted consequence

Suppose each nonconstant binary circle $C$ has an arbitrary nonnegative price $w_C$ per extra move. This also models any distribution on length-17 inputs that assigns equal probabilities to rotations of the same word. It need not give equal probabilities to different circles.

Let $m$ be the cheapest price among the six listed circles. Let $a,b$ be the two cheapest prices on distinct circles **outside** the list. If $m\le a+b$, the exact minimum weighted excess is $m$. A rule using a listed exception pays at least $m$. Every other rule pays for at least two distinct unlisted exceptions, by the theorem and the [original impossibility proof](../counterexample-16-1/). A witness in the table, possibly with letters exchanged, attains $m$. For example, this condition always holds for positive prices whose largest is at most twice their smallest.

For an exact formula over a range of adjacent-letter weights see [Pricing neighboring letters on a circle](Prices.md). The [priority order result](Priority.md) uses that formula to select tables for larger alphabets.

## How the proof works

A rule assigns a zero-based offset from 0 to 15 to each binary word of length 16. At a hole $h$ in a 17-letter circle the visible word $U_h$ starts just after the hole. The selected position is $h+1+f(U_h)$ modulo 17. The advance to the next choice is $1+f(U_{h+1})-f(U_h)$. Forwardness requires it to be nonnegative. Across one turn these advances add to 17 and no advance exceeds 16. A positive advance means a move.

Since 17 is prime, apart from the constants there are $(2^{17}-2)/17=7{,}710$ circles, each costing at least two moves. The two constants contribute one each. A circle with more than two moves is exceptional. When exactly two moves occur, the choices visit exactly two positions. Hiding either must select the other.

### Attainment

In each binary file, byte $u$ is the offset on the window with index $u$, leftmost bit most significant. Both programs verify forwardness and count moves. One uses rotated integers and the other checks all input strings directly. They check the two transformations as well.

* Exchanging zero and one just relabels inputs.
* Reflection replaces $f(u)$ by $15-f(\operatorname{reverse}(u))$. Reversing an edge exchanges the order of its windows, so the new advance is the old one on the reflected input.

It follows that any rule with a single exceptional circle can be transformed so that this circle has the smallest representative among all rotations, reflections and symbol swaps. There are 2,055 such representatives. The three witnesses cover six distinct rotation classes.

### Exclusion

Assume there is a rule with just one exceptional class outside the list and apply the transformations to normalize it. The following constraints are necessary. Only the implication from such a rule to a satisfying assignment is needed.

1. For each visible word $u$, use thresholds $X(u,j)$ meaning $f(u)\ge j$ for $1\le j\le15$. Require nesting. On every shift $u\to v$, require $X(u,j)\Rightarrow X(v,j-1)$ for $2\le j\le15$.
2. Use a flag $P_p$ for every position $p$ on each nonconstant circle. For every hole and possible offset, the exact offset forces the flag for the chosen position. The flags can be set to the actual visited positions.
3. For all distinct $h,p$, the conjunction $P_h\land P_p$ forces the offset at hole $h$ to select $p$, unless that circle has its exception flag set. This follows from the two-position property. The exception flag removes this implication only. It sets no upper limit on the number of moves there.
4. Offer exception flags only to the 2,052 normalized representatives outside the table. At most one flag can be set. In increasing order, each flag implies its own prefix flag, a prefix implies the next prefix, and a prefix forbids the next exception. Actual prefix ORs satisfy all these constraints.

All other circles, including the three witnesses, must obey the two-position implications. If an unknown single exception were possible, this system would have a solution. It has none.

### Reproduction

Use Python 3.10 or later with assertions enabled, or Node.js. For this proof the default commands need only built-in libraries, the three tables and the two compressed files linked below. Run either command in this directory.

    python -I -B verify.py
    node replay.mjs

The recorded full replays used Node.js and an optional faster Python mode. To run the latter, install `python-sat==1.9.dev27` in a virtual environment and run `python -I -B verify.py --native` there. It uses MiniSat 2.2 for unit propagation only. Add `--alternating` to either checker for the [second proof](Prices.md#check-the-calculation), which has its own pair of compressed files.

[Python checker](verify.py) · [JavaScript checker](replay.mjs) · [Retained clauses](used.gz) · [Deductions](proof.gz) · [Recorded output](checks.txt)

Both programs generate 8,787,858 clauses over 1,118,214 variables. Variable numbers begin at 1. The first $15\cdot 2^{16}$ represent the thresholds in word order. The following $2^{17}-2$ represent positions, indexed by the nonconstant rotation beginning at that position. The remaining two blocks of 2,052 are the exceptions and prefixes.

The mask selects 830,962 clauses. The proof file has 77,644 lines including the terminating empty clause. The Python replay reaches a contradiction when adding deduction 77,643. Removing clauses can only make the system easier to satisfy. For each deduction the programs temporarily assume its negation and force the remaining literal of any clause whose other literals are false. A conflict verifies the deduction. The final contradiction disproves the hypothesized rule. Proof search used Glucose through python-sat. Neither replay repeats the search.

This research supplement is separate from draft 5.2. The proofs, search, implementations and writing used extensive OpenAI Codex assistance. Checks are local and independent review is pending.

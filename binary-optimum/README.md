# The exact binary optimum and a sharp DNA result under limited information

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · Research supplement · Independent review pending

Suppose a sampler sees sixteen consecutive letters, picks one position, then slides by one letter. Its choice can stay where it was or move forward. How often must the choice change? We count changes over every possible seventeen-letter input, with each input counted once.

| Alphabet | Information the rule may use | Minimum changes | Total inputs |
|---|---|---:|---:|
| Two letters | Entire window | **15,423** | 131,072 |
| Three letters | Smallest letter and its positions | **15,193,028** | 129,140,163 |
| Four letters | Smallest letter and its positions | **2,021,161,878** | 17,179,869,184 |
| Four letters | Entire window | **2,021,161,090 to 2,021,161,878** | 17,179,869,184 |

For the restricted rules, fix any ordering of the alphabet. The rule sees which letter is smallest in the current window and where every occurrence of that letter lies. It may select any position and use different tables for different minima. A single common 64 KiB table reaches all three exact values. With full DNA information at most 788 more changes could be saved. These are mathematical results for uniformly weighted inputs, with no claim of improved search speed.

This supplements the [original counterexample](../counterexample-16-1/) to [Kille et al., Conjecture 1](https://doi.org/10.1093/bioinformatics/btae736) at width 16 and sample length 1. The lower bound in the paper remains valid. We make no priority claim. This supplement was developed with extensive assistance from OpenAI Codex (GPT-6), including the mathematics, code, search, checks and writing. Its checks are local, with external verification pending.

## Replay

Run these from this directory with Python 3.10 or newer and assertions enabled. The proof checks use only the standard library, without network access.

    python -I verify.py
    python -I obstruction.py
    python -I ../counterexample-16-1/run.py

The first checks the construction and counts. The second verifies the obstruction used below. The third replays the earlier unrestricted lower bound independently of the new proof. The optional command `node crosscheck.mjs` counts absolute positions in a second implementation, including all 16 replacements when a unique minimum disappears. See [checks.txt](checks.txt) for a local run.

Use `select(window)` in [verify.py](verify.py) with sixteen comparable symbols. It returns a zero-based offset. For large-scale use, the entire table is [offsets.bin](offsets.bin), one unsigned byte per 16-bit index. The first symbol supplies the most significant bit. A bit is zero for the window minimum and one otherwise. The rule has no state, random tie-breaking or requirement to select a minimum.

## Counting by circles

For a length-17 word, let the two offsets on its length-16 prefix and suffix be $u$ and $v$. The advance $1+v-u$ must be nonnegative and contributes a charge exactly when positive. On any nonconstant circle, the 17 rotations are distinct because 17 is prime. The advances add to 17 and each is at most 16. At least two cost a charge. Each constant word costs one. Write

$$B(q)=q+2(q^{17}-q)/17.$$

An exceptional circle is a nonconstant rotation class costing more than two. Its excess is its cost minus two.

The table as a raw binary rule is forward on every one of the 131,072 edges. Among the 7,710 nonconstant classes, 7,709 cost two and just one costs three. The exception has least rotation `00100100100100101` (18725), with six ones. Both constant inputs cost one. The [earlier binary contradiction](../counterexample-16-1/) also shows that every binary rule has at least one exception. This proves the exact value $B(2)+1$.

## Carrying the table to any alphabet

Temporarily compute all masks against the minimum of the entire circle. With at least two copies of that letter, every visible window uses precisely this mask. With a unique minimum, one window hides it. The adjacent windows have the minimum first and last, respectively. The table satisfies

$$T[32767]=0,\qquad T[65534]=15.$$

The advances **into** and **out of** the window that hides the minimum are therefore $1+h$ and $16-h$ for any replacement offset $0\le h\le15$. Both are positive. The forward property and charge count survive making the actual window-local choice. Constant words also behave correctly. In particular the raw table's all-ones entry may differ from its all-zeros entry.

Fix a minimum with $b$ larger letters. A nonconstant mask with $r$ ones represents exactly $b^r$ circles. Orient each circle by the unique least rotation of its mask, then fill the one positions independently. The all-ones mask represents none. Every constant word has mask zero. The only excess is therefore

$$U(q)-B(q)=\sum_{b=1}^{q-1} b^6.$$

For DNA this is $1+64+729=794$. The earlier lower bound for full information restricts any rule to each pair of letters. Its six forced exceptions are disjoint, giving $B(4)+6$. The new construction gives $B(4)+794$.

## A stronger binary obstruction

For every forward binary table at least one of the following holds.

1. Some exceptional class has six or more ones.
2. At least three exceptional classes have exactly five ones.
3. At least nine exceptional classes have four or five ones.

[obstruction.py](obstruction.py) checks a contradiction under the negation of these three alternatives. It uses the [original threshold and position variables](../counterexample-16-1/README.md) and the same convention for rotating windows. We explain the extra constraints here.

* Keep the monotone thresholds for each offset and forwardness everywhere. For classes with fewer than four ones impose no position constraints.
* For each other class, selection of a position forces its position variable true. If the cost is two then precisely two absolute positions are selected, since every positive advance is less than 17. When one of those positions is hidden, the other must be selected. Express this by a clause for each required threshold, as in the earlier proof.
* For each of the 504 classes with four or five ones, add one Boolean flag to every clause expressing the hidden-position requirement. An exceptional class may set this flag true. For the others leave it false. At six or more ones no such escape is allowed.
* Bound the sum of the 504 flags by eight, and that of the 364 flags for five ones by two. In a counter of cap $c$, prefix variable $P(i,j)$ may be set to mean at least $j$ flags among the first $i$ are true. Each true flag starts count one. Copy earlier counts forward, and increment them on a true flag, forbidding an increment past $c$. These implications suffice because the true prefix counts witness feasibility whenever the caps hold.

Any table violating all three alternatives would satisfy all 8,753,754 generated clauses. The verifier reads [used.gz](used.gz) to retain just 242,889 of them. It checks the signed integer clauses in [proof.gz](proof.gz) by assuming each clause false and deriving a conflict by unit propagation. Only a verified clause can be added. The empty clause or a contradiction on permanent units finishes the proof. Omitting constraints can only weaken the system. The mask and the proof are untrusted data. The flags do not have to characterize every satisfying assignment, since only necessity is used.

## Why more freedom in the choice of table cannot help

Take any rule using only the current minimum and its positions. Fix a letter $a$ with $b\ge1$ larger letters and choose one larger letter $z$. Restrict the rule to $a,z$ and encode them by 0,1. This is a forward binary table. For every nonconstant binary circle with at least two zeros, all its $b^r$ fillings over the larger letters have the same cost as the binary circle. Every window sees $a$, and its visible positions stay fixed.

There is one subtlety when a circle has just one zero. In the window hiding it, the output may depend on the larger letters. Choose the all-ones entry of the binary table to **minimize** the cost of this circle over the offsets realized there by any filling. The altered table stays forward. Only the two comparisons adjacent to the all-ones window can change on a nonconstant input, and both comparisons occur in the chosen filling. The constant comparison is always forward. Every filling now costs at least as much as the modified binary circle.

Apply the obstruction to this table. In the layer with minimum $a$, the total excess is at least

$$\min\{b^6,\ 3b^5,\ 9b^4\}.$$

Indeed one class from the first alternative contributes at least $b^6$, three from the second contribute at least $3b^5$, and nine from the third contribute at least $9b^4$. For $b=1,2,3$ this minimum equals $b^6$. Summing over the disjoint layers proves optimality for alphabets of size two through four in this family. On two letters the minimum and its positions determine the entire word. The proof also works for rules that depend only on the mask, since those are included in the family.

## Discovery

The optional [search.py](search.py) uses python-sat (tested with 1.9.dev27) and Glucose3. Run it from a full checkout with the neighboring counterexample directory present and python-sat installed. An initial search allowed one exceptional rotation class and identified 18725. The reconstruction fixes that class, caps its number of selected positions at three and imposes the two endpoint values. A satisfying table is checked directly. The mathematical results do not rely on a search returning the same table or on trusting the solver.

# How many decisions must change to beat the width-16 table?

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research note · 13 December 2026 · Local verification only

[Check a proposed rule](screen.py) · [Verify the bounds](verify.py) · [Separate full walk audit](audit.py) · [Check log](checks.txt)

**Any forward rule that beats the [published width-16 table](../binary-optimum/) must give a different answer on at least 194 of a specified set of 4,357,386 windows.** That set covers 0.10146% of all possible windows, rounded up. The rule can depend on all the letters, with only forwardness required outside the test. Reaching the current lower bound would require at least **200,191** differences inside the set.

This concerns edits to a decision table. Each edit changes which position the rule selects on one particular input. The [single-substitution experiment](../stability/) instead changes the input text.

The result limits local search. It does not prove the table optimal or provide a better rule. The unrestricted interval stays at **2,021,161,090 through 2,021,161,878** changes over 4¹⁷ transitions. The gap counts possible savings in the objective. The 194 and 200,191 figures count different input windows, each of which can affect several transitions.

The [connected edit bound](../connected-edits-16/) raises these thresholds to 414 and 494,028 on larger sets of windows. It also puts the 414 edits in one connected group. The smaller sets here give a complementary test.

## A bound for each candidate

Fix a total order of the four letters, for example A < C < G < T. Encode a window by marking the occurrences of its least letter with 0 and every other position with 1. The reference answer is byte T[u] in [offsets.bin](../binary-optimum/offsets.bin), indexed by this 16-bit integer u, leftmost bit most significant. Write b for the number of letters above the least letter in the order. The two files below specify sets of masks. Include **every concrete filling** of each mask in the corresponding layer.

| b | Minimum | File | Masks | Windows | Differences needed to save one charge in this layer | Differences needed to save every remaining charge in this layer |
|---:|---|---|---:|---:|---:|---:|
| 2 | C | [layer-2.xz](layer-2.xz) | 3,315 | 295,686 | 194 | 12,005 |
| 3 | A | [layer-3.xz](layer-3.xz) | 2,042 | 4,061,700 | 260 | 188,186 |

Let D₂ and D₃ count the windows in these sets where the candidate disagrees with the reference. Its total saving relative to 2,021,161,878 is at most

    min(62,  floor(1,000,004 D₂ / 193,625,000))
    + min(726, floor(1,000,004 D₃ / 259,209,877)).

In particular a rule with 193 differences in the first set and 259 in the second still cannot improve anything. The formula works for **each** letter order, comparing against the corresponding reordered reference. One can take the smallest upper bound from those comparisons. The numerical bound on total savings is valid even if the rule loses ground in some layers.

To use [screen.py](screen.py), import `test` and pass a forward rule that takes a string of 16 characters and returns an integer from 0 to 15. For example, `test(rule, "ACGT")` returns the counts and a ceiling on the possible gain. This procedure assumes forwardness and does not verify it.

The [alternate rule](../stability/escape.py) gives a useful warning. It differs on 24,651 and 331,191 tested windows under the displayed order. The numerical ceiling permits all 788 savings, although the rule actually ties the reference. Large differences alone establish no gain. The [earlier support screens](../support-16/) compare different inputs of the same rule, while this test compares the proposed rule with a fixed reference.

## Why the count is valid

We use the forward sampling model in [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) at (w,k) = (16,1). A window starts immediately after a hidden position h in a circular word of length 17. If consecutive visible windows give offsets p and q, the chosen absolute position advances by 1+q−p. A forward rule has nonnegative advances. A positive advance costs one charge.

### Counting by the least letter

Every nonconstant circle has 17 distinct rotations. The advances add to 17 and each is at most 16, so the charge count c is at least two. Constant words each contribute one charge. On a binary mask circle x of length 17 with r ones and at least one zero, the least rotation provides a unique orientation. For a fixed minimum with b larger letters, there are bʳ distinct concrete circles over this mask. The minimum here refers to the whole circle.

The reference has c₀(x) = 2 on all nonconstant mask circles except `00100100100100101`, where c₀(x) = 3. This exceptional mask has six ones. When the minimum occurs only once, hiding it can change the window's minimum. The two neighboring offsets are 0 and 15, which force both transitions incident to the hidden-minimum window to cost one regardless of its choice. The two checks verify the reference counts directly.

Thus the reference excess above two on the layer with minimum b places below the top is b⁶. For each of the b possible second letters, restricting a candidate to just the minimum and this second letter forces at least one excess on that pair by the [binary impossibility proof](../counterexample-16-1/). These b witnesses are disjoint. The saving gᵦ in this layer is at most b⁶−b, hence at most 0, 62 or 726 for b = 1, 2 or 3. The b = 0 layer contains only a constant. It remains to bound the savings in the two larger layers by the numbers of tested differences.

### Assigning a signed amount at a hole

Set U = 1,000,004. In each of the two layers let R be the corresponding integer denominator in the displayed bound. A tested mask u has k ones. For every possible chosen offset p give the hole a signed integer amount according to whether the hidden bit is 0 or 1. Write these amounts as A₀(u,p) and A₁(u,p).

* Both are zero for the reference choice or for an untested window.
* For each different choice on a tested mask, the two amounts add to U bᵏ. The certificate gives A₀. The remaining amount defines A₁.

The following two facts are the proof. The first uses only finite integer inequalities, and the second explains why those inequalities apply to a rule that reads all the letters.

**Local inequality.** On every nonconstant 17-bit circle x with r ones, for every forward vector of 17 choices, the amounts over its holes satisfy

    sum of amounts ≥ R bʳ (c₀(x) − c).

All windows in this statement use the circle minimum. When that minimum is hidden and absent from the visible window, assign zero at this hole. The remaining amounts on that circle are nonnegative, and c₀ = 2, so the inequality holds without any assumption on the missing-minimum window.

For the exceptional circle the checker requires nonnegative total for arbitrary choices and at least R bʳ on every two-charge choice. On ordinary circles the checker requires a total of at least −R bʳ for arbitrary choices and a nonnegative total whenever the charge count is two. These stronger tests suffice. For unrestricted choices the checker sums the smallest amount at each hole.

To check two charges, the selected absolute positions run through exactly two distinct values a and d. Indeed, the positive steps go once around the circle and never complete a whole turn at once. At hole a the value must be d, and at hole d the value must be a. On the arc of holes from a up to but excluding d, the choice starts at d and may switch once to a. The reverse arc has the opposite pattern. [verify.py](verify.py) checks the minimum sum on each arc for every pair. Separately [audit.py](audit.py) minimizes the sum of the amounts **plus R bʳ for each positive step** over all closed forward walks on the offsets 0 through 15. It fixes the first offset, processes each step by prefix minima and explicitly closes the walk. The check includes arbitrary numbers of charges.

**Summing over actual letters.** Average the local inequality uniformly over the bʳ fillings of each fixed mask circle, then sum over mask circles. Each right side is R times the total saving on that mask. A tested 16-bit mask u occurs once at the hole in each of its two completions 0u and 1u, up to rotation. The completions are nonconstant and distinct because u has both bits. In either completion the visible filling is uniform over its bᵏ possibilities. In the second completion the hidden larger letter simply has b independent possible values. For any particular concrete visible window the actual rule supplies **the same offset** in both completions.

Consequently its contribution on the left is (A₀ + A₁)/bᵏ, exactly U if the answer differs from the reference and zero otherwise. No independence assumption about decisions on overlapping windows is needed. The sum gives U Dᵦ ≥ R gᵦ. Since gᵦ is an integer, taking floors and applying the pair bounds proves the stated formula.

To reach the current lower endpoint, both caps 62 and 726 must be attained. Taking ceilings of the corresponding required differences gives 12,005 and 188,186 on disjoint sets, totaling 200,191. These are necessary conditions. There is no claim that the required number of differences suffices or that these bounds are sharp.

## Files and reproduction

The two XZ files decompress to JSON arrays of the form `[R, rows]`. Each row contains a mask index and 15 signed integers for A₀ in increasing offset order, skipping the reference offset. All other amounts are defined above. Both checks use exact Python integers.

In a full checkout or unzipped research archive, start in this directory with Python 3.10 or later and assertions enabled. The two neighboring programs supply the binary lower bound and the reference table check.

```sh
python -I -B ../counterexample-16-1/run.py
python -I -B ../binary-optimum/verify.py
python -I -B verify.py
python -I -B audit.py
python -I -B screen.py --demo
```

The optional [search program](search.py) uses a linear program to move signed amounts between neighboring masks. It explores masks reached by changing one bit at a time from the exceptional circle. It adds violated inequalities for two-charge choices and unrestricted minima, then rounds the proposed amounts with extra allowance, discards redundant rows and writes the resulting certificate. The integer verification is definitive. No assumption about floating-point optimality enters the claim.

For regeneration in a fresh output directory use `python -B search.py regenerated` with NumPy and highspy installed. The author replay used Python 3.12, NumPy 2.2.6 and highspy 1.16.1. It reproduced both XZ files byte for byte. Other solver versions can choose different feasible amounts. See [the checks](checks.txt).

Prepared with extensive use of OpenAI Codex (GPT-6) for research, code, validation and writing. These are author checks pending independent review. No priority claim is made.

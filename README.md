# When the necklace bound fails for forward sampling

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Working draft 8 · 14 December 2026**

[Illustrated overview](DNA-in-one-page.pdf) · [Paper](Forward-Sampling.pdf) · [Research package through the first circular-order proof](downloads/Forward-Sampling-Research.zip) · [New circular-order package](downloads/Forward-Sampling-Circular-Order.zip) · [Connected edits](downloads/Forward-Sampling-Connected-Edits.zip) · [Five-letter sampler](downloads/Forward-Sampling-Five-Letter-Test.zip) · [Reproduce the results](REPLAY.md)

A DNA index can store a few selected fragments as bookmarks. When a window slides one letter, the bookmark can stay put or move forward. How few moves can a rule make? A lower bound by [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) counts unavoidable moves on circular strings. Their Conjecture 1 asks when that count can be reached simultaneously.

## A counterexample and an open interval

Pick one letter from sixteen. Count moves over all 17,179,869,184 possible transitions, each specified by a 17-letter DNA string.

| Number of moves | Meaning |
|---:|---|
| 2,021,161,084 | The original lower bound. The conjecture predicts it is attainable. |
| **2,021,161,090** | Our lower bound. Each of the six pairs of letters forces at least one extra move. |
| **2,021,161,667** | [Five-letter test](five-word-16/). The remaining gap is 577 moves. |
| 2,021,161,762 | [Two-letter test](pair-rule-16/). |
| 2,021,161,878 | Reference rule using the positions of the smallest letter. |

**Screening new rules.** A [shorter test](overlap-test-16/) can rule out a strict improvement with just 163 answers from a forward rule. The [proof](overlap-test-16/#the-exact-size-of-a-direct-comparison-certificate) shows this is the smallest total row size for the stated direct comparison method. [Download the test and supporting proofs](downloads/Forward-Sampling-Overlap-Test.zip).

**The five-letter test saves 211 moves.** Only nine patterns need letter-dependent decisions beyond the minimum mask. A [separate proof](five-word-16/Overlap.md) shows that no forward rule satisfying six conditions on just **1,294 windows** can improve the count. The [candidate checker](five-word-16/screen.py) evaluates those conditions. [Download this result and its checks](downloads/Forward-Sampling-Five-Letter-Test.zip).

The [classification of equal edit rates](efficient-edits-16/) determines all rules matching both earlier rates. Their largest saving is 116. The new construction trades more edits for 95 additional moves saved.

**The previous two-letter test saves 116 moves.** On 103 window patterns the [two-letter sampler](pair-rule-16/sampler.py) inspects two more letters. A split into two groups decides when to change the selected position. This beats the previous optimum under restricted information. The [proof](pair-rule-16/) covers any alphabet and the [standalone package](downloads/Forward-Sampling-Two-Letter-Test.zip) includes three ways to check the DNA count. Earlier notes give the interval known when each was written.

The [counterexample certificate](counterexample-16-1/) rules out equality on two letters. The [matching binary table](binary-optimum/) gives the exact two-letter answer of 15,423 moves in 131,072 trials. A [classification of exceptions](six-exceptions/) identifies exactly six binary rotation classes that can carry the extra move. Reaching the lower endpoint on four letters requires one of the six patterns on each letter pair. A [separate proof](multiples-of-17/) gives counterexamples for every width of the form 17s − 1 with s a positive integer and single-letter samples. The original lower bound remains valid.

**Why do two positions help?** The [letter-count supplement](histogram-16/) proves the reference table optimal even when a rule sees the count of every letter and all positions of a designated letter. That designation may depend on the set of letters present. A better rule must sometimes use the arrangement of the other letters. The [first circular-order result](cyclic-order-16/) required extra comparisons for lists of length four and five. The [full circular-order proof](circular-16/) removes both. Even seeing the full circular order of the remaining letters cannot improve the count. For many longer lists the sampler can use the starting point too. An [example](circular-16/example.py) changes 18 decisions and still attains the optimum. The [routing argument](circular-16/Routing.md) quantifies how many failed rotation comparisons the proof can tolerate.

The [shorter rotation test](circular-16/Placements.md) drops every comparison at length twelve and many at lengths eight through eleven. For one choice of anchor per letter set, its comparisons involve **2.96% of all four-letter windows**. The [candidate checker](circular-16/screen.mjs) tries different anchors and returns conflicting windows if no choice works. Forwardness still needs a separate check. [Changing a single decision](circular-16/one-edit.py) gives a rule that passes the new test and fails every earlier six-block schedule.

We also [count the independent changes](histogram-16/Switches.md) that preserve the table score. [Weighted inputs](weighted-16/) allow unequal letter frequencies. A [separate calculation](histogram-16/Repeat.md) shows when changes that tie on independent uniform input help if successive symbols are correlated. In a [mixture of two sources](histogram-16/Refresh.md), counting adjacent repeats can reveal which choice to make even when counting every letter and tracking two letters cannot. Both calculations concern individually score-preserving changes to the table. For unrestricted rules, see [two tests on selected windows](support-16/), a [smaller comparison set](support-16/five-copies/), [how many choices must change](edit-bound/) and [a necessary condition independent of the table](projection/). None settles the unrestricted minimum.

[Connected edits](connected-edits-16/) gives a stronger distance bound on a larger set of inputs. Beating the reference requires **at least 414 changed answers in one connected group**. Reaching the lower endpoint requires at least **494,028 changed answers** overall. In one [worked example](connected-edits-16/components.py) a repair saves one move on a circle and costs 86 extra moves overall. [Download the proof and examples](downloads/Forward-Sampling-Connected-Edits.zip).

## Sampling by the spacing of ones

How many ones can we mark on a binary circle without marking neighbors? When the price of a move depends on this maximum, the [spacing theorem](two-groups-16/Spacing.md) gives the best possible forward sampler for every positive geometric ratio. The [calculator](two-groups-16/spacing.py) also accepts other monotone prices covered by the proof.

## Which group of letters should come first?

For [any number of groups](many-groups-16/) with the same weight on all transitions between groups and weight 1 within each group, the [proof](many-groups-16/Proof.md) determines all optimal priority orders. Below 1 choose from a smallest nonempty group. Above 1 choose from a largest group. Recount after each choice. The [calculator](many-groups-16/grouping.py) returns the exact probability, a priority order and the tables to use.

For [two groups of any sizes](two-groups-16/), put weight 1 on transitions within either group. If the two weights for crossing between groups have product below 1, exhaust the smaller group first. Above 1 take the next letter from whichever group has more letters remaining. At 1 any order works. The [proof](two-groups-16/Proof.md) gives every minimizing order in the priority family. The [exact calculator](two-groups-16/optimum.py) also constructs a sampling rule. For a single special letter and three others at product 2, freeing the order reduces the excess from 38,297 to 4,889 weighted moves, saving about 0.153 moves per million shifts.

## When the best first decision makes the whole rule worse

A [three- and four-letter result](priority-join-16/) gives the exact optimum among priority rules when one letter comes first and changes into and out of it carry special weights. On four letters the binary table switches near 25.66, but the best combined rule keeps the earlier table until 45.86. The [proof](priority-join-16/Proof.md) explains the cost of losing sight of that letter. The [selector](priority-join-16/optimum.py) implements all five regimes.

## Complete solution for binary circular pair weights

At width 16, [six tables](binary-complete-16/) suffice for **every** positive choice of circular pair weights after a possible exchange of bit names. Six is the smallest possible collection. The [chart](binary-complete-16/regions.svg) shows three points where three rules tie. The [proof](binary-complete-16/Proof.md) closes the last interval left by the earlier results below. An [exact calculator](binary-complete-16/optimum.py) returns the probability, all winners among the six and a choice function. This binary result leaves the unrestricted four-letter gap unchanged.

## When the sixth sampling rule helps

The [previous formula](phase-16/) holds for the binary circular model at width 16 when the weights of 00 and 11 differ by a factor of at least **3**. A sixth rule becomes optimal at a ratio of about **6.75007944**, where three rules tie. The [proof](phase-16/Proof.md) also determines exactly when this rule is optimal for **any** positive weights. The [selector](phase-16/phase.py) uses rational comparisons. For all ratios use the [full selector](binary-complete-16/optimum.py).

## All five switches for strongly unequal repeat weights

If the weights of 00 and 11 differ by a factor of at least 12, a [six-rule formula](six-rules-16/) gives the exact minimum for all positive change weights in the width-16 binary circular model. A [new table](six-rules-16/bridge.bin) fills the gap between two of the earlier tables. See the [proof](six-rules-16/Proof.md) and the [Python selector](six-rules-16/six.py). The unrestricted four-letter question is still open.

## An exact switch between binary rules

When the two kinds of repeats have different weights, two new tables give an [exact transition](high-change-16/) in the circular model. For a repeat weight ratio $z\ge6$, the second table is optimal exactly at $x\ge z^4+z^3$, where $x$ is the product of the two change weights divided by the square of the smaller repeat weight. The [selector](high-change-16/compare.py) gives bounds on the move probability for every positive set of weights.

## Which rule should a priority sampler use?

A priority rule sees the first letter present in a fixed order and all its positions. For equally weighted letters on a circle, we now have the [exact answer for this family](unequal-16/Priority.md) for every alphabet size and every positive weight on changes. A [Python implementation](unequal-16/scores.py) returns the rule and the probability that it moves. The proof uses [new bounds for unequal repeat weights](unequal-16/), including exact regions and an estimate with a uniform error bound. The unrestricted four-letter gap above remains open.

## When changes of letter are more common

For two letters on a circle, give each change a multiplier and give repeats weight one. The [exact minimum](alternation-16/) is now available for every positive multiplier. Above about 2.124 a [new table](alternation-16/runs.bin) beats all three tables used previously. A [small Python selector](alternation-16/scores.py) also gives bounds when the two kinds of repeats receive different weights.

## Which rule works best when repeats are more common?

In a circular model, the last letter and the first count as neighbors. A [binary formula](six-exceptions/Prices.md) gives the lowest possible move rate for a range of weights on neighboring letters. For a larger alphabet, consider rules that see the highest-priority letter present and all its positions. If every equal pair gets the same multiplier of at least one, [giving lighter letters priority](six-exceptions/Priority.md) minimizes the move rate in this family. These are mathematical results for the circular model. The main draft and its four-letter bounds are unchanged.

## Every 32-letter stretch can be covered at the original bound

The [new supplement and proof](hitting-17/) give the smallest possible collection of 17-letter words with at least one hit in every 32-letter stretch. Its **2,021,161,084** DNA words attain the lower bound. Every forward sampler at the original parameters needs at least six more changes. This separates the two questions discussed in [Kille et al., Section 5.1](https://curiouscoding.nl/papers/sampling-lower-bound.pdf#page=6).

A [16 KiB file](hitting-17/flags.bin) works for every finite ordered alphabet. On two letters, changing seven memberships of our earlier set suffices and is best possible for that starting set. The supplement includes the [coverage and counting check](hitting-17/audit.py). It is separate from draft 5 and has had local checks only.

## What if the two strands must agree?

[The cost of reverse-complement symmetry at odd lengths](symmetric/Reverse-Complements.pdf) is a second working paper. If AAC is selected, GTT must be selected too. We determine the minimum for triples on every finite alphabet with complementary pairs and give stronger lower bounds for all odd word lengths. The paper builds on [Marçais, Elder and Kingsford](https://doi.org/10.1093/bioinformatics/btae629) and [Babanskyy](https://hexagonmath.org/2611.00240v1).

On DNA, **30 of the 64 triples** suffice to hit every 11-letter string. With fewer than 30, arbitrarily long strings can avoid all the chosen words. Requiring a hit every 10 letters raises the minimum to 32. See the [proof, full table and checks](symmetric/). This is a result on sets of words with a coverage guarantee. It leaves the original four-letter forward optimum open.

### Five-letter words

The [five-letter supplement](five-letters/) determines the exact minimum on DNA. With strand symmetry, **228 of 1,024 words** guarantee a hit in every 37-letter string. Requiring a hit in 33 letters takes 230 words, and 31 letters takes 232. A short counting argument proves the first minimum. Three bitmaps and two independently replayable deduction files establish the precise window thresholds for 228 and 230.

## The exact answer for unequal frequencies on two letters

[Proof, selector and two verification programs](threshold-16/). For every pair of positive letter frequencies we determine the minimum density at width 16. The optimal table switches when the frequencies have ratio about **5.09655 to 1**. On larger alphabets we determine the optimum for the family using the first present letter and all its positions, for every frequency distribution. Checking rarer letters first is optimal in that family. The unrestricted equal-frequency DNA question stays open.

## When one letter dominates

[The earlier proof and experiments](skew-16/) extend the weighted analysis. When a single letter approaches probability one, we determine the leading term of the minimum excess over the weighted lower bound for **all** forward rules. In a 70%, 10%, 10%, 10% model, that rule saves about one move per 273 billion shifts compared with the earlier table. It also improves our previous count on every uniform alphabet of seven or more symbols. The four-letter uniform gap stays open.

## How many choices can vary independently?

The [independent choices supplement](independent/) proves the precise maximum within five fixed families. At (8,9), 416,557,636 decisions can be made independently while preserving uniform optimality. At (15,16) the new maximum within the specified lists is 75,498,918,114,901,232. The note includes a small compressed table, two counting methods and an application to a synthetic input model. These maxima depend on the allowed lists.

## What changes in an index?

With eight overlapping choices of a nine-letter fragment, we can choose differently in at least 321,091,678 windows independently while retaining minimum density under uniform DNA. We tried two ways to use this freedom.

* **Avoid repeated letters.** [Scoring the fragments](score-optimal/) cuts the number of windows selecting a run of five identical letters by 9.04% in roundworm and 9.58% in fruit fly. Counting distinct flagged positions instead gives 0.24% and 0.37%. [Reference measurements](reference-evaluation/) · [Offline explorer](reference-evaluation/Explore.html)
* **Keep a bookmark after an edit.** A [different rule](stability/) reduces lost position-and-text entries by 0.02309% and 0.03725% across [728,578,275 isolated substitutions](stability/Census.md) on the two reference sequences. Over 95% of the original losses were caused by a change within the stored fragment. [Offline example](stability/Explore.html)

Open the HTML files locally after downloading the replay package. These measurements establish no improvement in search speed or accuracy.

## Exact density for fifteen overlapping 16-mers

The [new rule](evidence-15-16/) attains the bound on all 69,273,666 nonconstant binary circles. On uniform DNA it moves 446,292,195,331,682,704 times across all 4³¹ contexts. See the [second check, the repair and the result for unequal frequencies](optimal-31/). This supersedes the [earlier upper bound](length-31/).

For correlated letters we give [a simple rule with a provable gap](optimal-31/Repeated.md) at every width when the sample length is one more than a multiple of the width. It attains the optimum through second order as the repeat probability tends to one.

## Using the order of the letters

A [short scan and its proof](ordered-31/) use the first downward step in the window. For fifteen choices and four letters, the scan beats the uniform-optimal table when the chance of repeating the last letter exceeds about 90.43% and is below 100% in the symmetric model. From 99.4% up to but excluding 100%, it beats every forward rule that can see only the locations of letter changes. The supplement also gives a sharp third-order bound for that class at every width with sample length one greater than the width.

## Bounds for rules that see the whole window

The [new construction and unrestricted lower bound](three-runs/) agree through third order for two letters at every width when sample length is one greater than the width. For fifteen choices of a 16-letter fragment on four letters with a 99.5% repeat probability, the rule is within 2.62 expected moves per million shifts of optimal in the symmetric model. This is a theoretical comparison. The [proof](three-runs/Proof.md) shows where each of the earlier two rules beats this construction.

## Evidence on Left to Solve

Each pair gives the number of possible starts and the length of the chosen fragment. A charge is one move to a new position.

| Width and sample length | Main result | Left to Solve record |
|---|---|---|
| (8,9) | [Original optimal rule](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/407) and [flexibility check](check_choices.py) | Original independently checked and submitted in PR #407 |
| (16,1) | [Strict lower bound](counterexample-16-1/) | [PR #518](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/518) after pass #6936 on #6442 |
| (3,16) | [Optimal rule with weighted enumeration](evidence-3-16/) | [PR #519](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/519) after pass #6937 on #6443 |
| (10,11) | [Optimal ordered-token rule](evidence-10-11/) | [PR #520](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/520) after pass #6938 on #6447 |
| (12,13) | [Optimal ordered-token rule with tie table](evidence-12-13/) | [PR #521](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/521) after pass #6939 on #6448 |
| (13,14) | [Optimal rule using visible gaps](evidence-13-14/) | [PR #522](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/522) after pass #7023 on #6514 |
| (14,15) | [Exact weighted enumeration of every binary mask](evidence-14-15/) | [PR #523](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/523) after pass #7024 on #6565 |
| (15,16) | [Exact density with a shared lookup tree](evidence-15-16/) | [PR #524](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/524) after pass #7025 on #6841 |

See the [problem](https://lefttosolve.com/biology/p/minimizer-density-lower-bound-dna), [team board](https://lefttosolve.com/api/desk/board?problem=minimizer-density-lower-bound-dna&since=6441), and [unchanged candidate commits](REPLAY.md). On 13 December 2026 whiteshade15 [reported sandbox passes](https://lefttosolve.com/api/desk/board?problem=minimizer-density-lower-bound-dna&since=6935) on seven contributions in team notes 6936–6939 and 7023–7025. Each of the eight submitted heads matches its independently checked commit. In notes [7048 and 7054](https://lefttosolve.com/api/desk/board?problem=minimizer-density-lower-bound-dna&since=7047), jswiergo reported further independent counts for PRs #519, #523 and #524. Maintainer acceptance is separate from these checks. The candidate READMEs describe their status at the time they were written. We have not established priority for individual cases. [PR #477](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/477) also gives (6,13) and (11,12). The latter is used here to study flexibility with our own seed. The full question for samples longer than one letter remains open in this draft.

The [composite-length argument](extensions/Composite.md) treats short periods separately. Further checks cover [length 27](length-27/) and [length 29](length-29/). The minimum-mask construction builds on [sobrien032’s PR #46](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/46). The historical search notes use reference digits from [sobrien032’s PR #107](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/107).

## Files and provenance

[Manuscript source and standalone counterexample checker](downloads/Forward-Sampling-arXiv.zip) · [Form text](downloads/Submission-fields.txt)

Draft 8 adds the 163-window test on page 8. Pages 5–7 give the five-letter construction and its optimality under six conditions. Page 11 summarizes the equality cases for the edit bounds. The [previous draft](https://github.com/bjquinn/left-to-solve-biology/blob/a243e6c8f2f356661e7f99c9991b311fb49fe1b6/Forward-Sampling.pdf) remains available. The proof and counts for the counterexample are unchanged. The manuscript package is prepared for author review. Its presence here does not establish an arXiv deposit.

[Paper source](main.tex) · [LaTeX download](downloads/Forward-Sampling-TeX.zip) · [Overview source](overview.py) · [Checksums](SHA256SUMS) · [First replay log](replication-log.txt)

Earlier packages preserve their original assumptions and status. The two replay downloads above cover the research to date. The smaller circular-order package can be checked on its own. The reference sequence files are separate downloads.

[Research history](downloads/research-notes.zip) · [Alternative counterexample replay](downloads/Counterexample-16-1.zip) · [Earlier length 27 work](downloads/Length-27.zip) · [Exact (13,14) rule](downloads/Exact-DNA-13-14.zip) · [Scoring supplement](downloads/Score-Optimal.zip) · [Previous project notes](https://github.com/bjquinn/left-to-solve-biology/tree/24ee809fbb3f0e7099159a22c4078ec23e6a1c8f)

OpenAI Codex (GPT-6) contributed extensively to reasoning, searches, code, tests and writing. Aside from the contributor replays listed above, all checks were local. The paper has no peer review or Lean formalization. Publication here does not imply acceptance by Left to Solve or a journal.

# When the necklace bound fails for forward sampling

**Third research draft by bjquinn · 13 December 2026 · Independent review pending**

[One-page illustrated introduction](DNA-in-one-page.pdf) · [Research paper](Forward-Sampling.pdf) · [Complete replay package](downloads/Forward-Sampling-Research.zip) · [LaTeX source](main.tex)

**Grouping the letters.** [Identity, proof and experiments](projection/). Sorting choices by rank gives a necessary condition on any improvement, even when every decision can change. The optimum is exactly 2,021,161,878 for a broader class that includes a rule that escapes both earlier support tests. The unrestricted gap stays open.

**How far away is a better width-16 rule?** [Bound, proof and test](edit-bound/). A forward rule that beats our table must change at least 194 decisions among 4,357,386 specified inputs, about 0.1% of all windows. Reaching the current lower bound would require at least 200,191 such differences. The gap of 788 charges stays open.

**What survives a one-letter edit?** [Proof, results and code](stability/) · [Offline demo](stability/Explore.html). The new rules minimize single-edit losses within specified choice lists at fixed uniform density. For nine-letter samples, fragment losses fell by 1.20% relative to the original on uniform windows. [Counting distinct stored entries across 728,578,275 isolated edits](stability/Census.md) gave decreases of only 0.023% and 0.037%. Over 95% of the original losses came from edits inside the stored text. A separate width-16 example evades both screening tests while tying the known count.

**A test for better width-16 DNA rules.** [Proof and screening tool](support-16/) · [Five-copy variant](support-16/five-copies/). The second test compares choices on 25,362,577 distinct sixteen-letter windows, about 0.59% of all possible windows. A forward sampler passing those comparisons cannot beat the public table, even with complete freedom on the remaining windows subject to forwardness. A disagreement is necessary to improve the count. The unrestricted gap remains 788 changes.

**An infinite family.** [A separate proof for widths 16, 33, 50, 67 and every further step of 17](multiples-of-17/) gives strict gaps with single-letter samples. The argument works on every alphabet of at least two letters. The long proof replay needs python-sat.

**Which letter should take priority?** [Weighted result and code](weighted-16/). For independent DNA letters each occurring with probability at least 20%, checking the rarer letters first is optimal among all width-16 rules that see just the highest-priority letter present and its positions. This supplement also settles the corresponding uniform five-letter problem in the same family.

**Exact binary optimum at (16,1).** [Proof, lookup table and code](binary-optimum/). A 64 KiB rule changes 15,423 times on all 131,072 binary inputs. For DNA it changes 2,021,161,878 times, the minimum among rules seeing only the smallest letter and its positions. A rule seeing all four letters could save at most 788 more changes in 17,179,869,184 inputs.

**Reference benchmark.** [Results on two complete assemblies](reference-evaluation/) · [Offline explorer](reference-evaluation/Explore.html). The original (8,9) comparison gave 9.04% and 9.58% fewer flagged windows on roundworm and fruit fly. Newly selected flagged positions fell by 0.24% and 0.37%. Mean list length for a query drawn from the sampled positions decreased by less than one in both assemblies. No speed or accuracy claim is made.

**Research supplement.** [Choosing better fragments while preserving optimal density](score-optimal/) gives a rule for any fixed fragment score. For (8,9) the new rule reduces windows selecting five identical letters in a row by 9.87% and newly selected positions containing such a run by 0.46%. For (14,15) the corresponding improvements are 15.25% and 0.032%. Both measures assume uniform DNA. [Proof and counts](score-optimal/Proof.md) · [Try the Python selector](score-optimal/picker.py) · [Download the supplement](downloads/Score-Optimal.zip).

**In draft 3.** Section 9 gives an exact rule for (14,15). Two checks show a 5.23% relative reduction in windows selecting a sample with a long run under uniform DNA. [Read the result and replay it](length-29/).

A DNA sampler chooses a short fragment from each sliding window. How rarely can it change its choice without ever moving backwards? Kille et al. proved a lower bound in [Bioinformatics](https://doi.org/10.1093/bioinformatics/btae736) and asked in Conjecture 1 whether a particular arithmetic condition guarantees equality.

### A strict gap at (16,1)

Choosing one letter out of sixteen meets the arithmetic condition. The [binary infeasibility proof](counterexample-16-1/) shows that any forward sampler on DNA has at least **2,021,161,090** charged contexts among all 17,179,869,184 possible length-17 strings. The proposed minimum is 2,021,161,084. The original lower bound still holds. The [new construction](binary-optimum/) leaves the unrestricted DNA optimum in the interval from 2,021,161,090 to 2,021,161,878 changes.

### Many ways to reach the optimum

The paper gives a test for prescribed target positions at arbitrary context lengths, with short-period patterns fixed, and constructs large families of equally sparse DNA samplers. We found independent choices for 321,091,678 different 16-letter DNA windows in the original (8,9) case. By choosing an alternative whenever it avoids five identical consecutive letters, the number of windows selecting such a run falls from 78,992,294 to 73,724,118. Two exact counting methods agree. This 6.67% relative decrease uses uniformly weighted windows. It says nothing yet about performance on real genomes.

| Width and sample length | Main result | Left to Solve record |
|---|---|---|
| (8,9) | [Original optimal rule](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/407) and [new flexibility check](check_choices.py) | Original independently checked and submitted in PR #407 |
| (16,1) | [Strict lower bound](counterexample-16-1/) | Candidate #6442 |
| (3,16) | [Optimal rule with weighted enumeration](evidence-3-16/) | Candidate #6443 |
| (10,11) | [Optimal ordered-token rule](evidence-10-11/) | Candidate #6447 |
| (12,13) | [Optimal ordered-token rule with tie table](evidence-12-13/) | Candidate #6448 |
| (13,14) | [Optimal rule using visible gaps](evidence-13-14/) | Candidate #6514 |
| (14,15) | [Exact weighted enumeration of every binary mask](evidence-14-15/) | Candidate #6565 |

See the [problem](https://lefttosolve.com/biology/p/minimizer-density-lower-bound-dna), [team board](https://lefttosolve.com/api/desk/board?problem=minimizer-density-lower-bound-dna&since=6441), and [unchanged candidate commits](REPLAY.md). All six candidates were awaiting independent review when posted. We have not established priority for individual cases. [PR #477](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/477) also gives (6,13) and (11,12). The latter is used here to study flexibility with our own seed. The full question for samples longer than one letter remains open in this draft.

### Exact DNA construction at length 29

A [new standalone Python certificate](evidence-14-15/) checks all 536,870,912 binary mask transitions and counts their four-letter multiplicities. It attains the bound of 29,816,935,463,970,184 charges out of 288,230,376,151,711,744 contexts. A separate JavaScript construction agrees at every one of the 268,435,456 table entries. The mask argument needs independent review. See [candidate #6565](https://github.com/bjquinn/left-to-solve-biology/tree/d3a6c75e963fe16ed8178b89dc902e49e8334e65/evidence/minimizer-density-lower-bound-dna/bjquinn-7).

The [additional checks](length-29/) identify 4,913,547,064,593,932 DNA windows with independent choices. Switching to avoid five identical letters in a row when possible reduces the number of flagged windows from 2,797,902,454,524,144 to 2,651,574,430,650,480. Both rules have the same optimal density on uniform DNA. See the reference benchmark for measured counts. Real search performance remains untested.

### Exact DNA construction at length 27

The [new standalone proof](evidence-13-14/) removes all 28 remaining exceptions from our earlier rule. It selects from 13 overlapping 14-mers and reaches the proposed count of **2,001,599,834,386,904** charges out of **18,014,398,509,481,984** contexts. The proof uses a 185-entry table of visible spacings to choose among ties. This is a finite, computer-assisted candidate awaiting independent review. The universal question for longer samples remains open.

[Download the new proof and checks](downloads/Exact-DNA-13-14.zip) · [Supplementary checks and search](length-27/) · [Left to Solve candidate #6514](https://github.com/bjquinn/left-to-solve-biology/tree/e2e5f69792ec83087f258fd8bc23ad96d5872126/evidence/minimizer-density-lower-bound-dna/bjquinn-6)

### Earlier and related results at length 27

- [Four-letter DNA at (13,14)](extensions/TwentyEight.md). A revised rule reaches the lower bound on all but 28 primitive necklaces, down from 148. The exact remaining gap for this rule is 56 charges in $4^{27}$ contexts. The newer construction above supersedes that upper bound.
- [A criterion for every context length](extensions/Composite.md). The target method extends to composite lengths with short-period choices fixed. At (13,14) on two symbols the construction yields 1,787,965 independent choices while retaining optimality. A second verifier checks all $2^{27}$ binary inputs.
- [Download the additional proofs and checks](downloads/Length-27.zip). This earlier package preserves the intermediate result with 28 exceptions. Use the complete replay package for the exact DNA construction. [Local replay results](extensions/checks.txt).

### Reproduce and inspect

Use [the replay instructions](REPLAY.md) with Python 3.12. No external dependencies are needed for the nine principal programs. [Local results](replication-log.txt) include a fresh rebuild of the option tables and an exact-byte comparison. The interval and format checks alone do not validate the mathematical reductions.

- [Download all earlier research notes, searches and proofs](downloads/research-notes.zip). This chronological collection includes exploratory and superseded results, the earlier standalone JavaScript proof, the binary (13,14) construction and the DNA rule with 296 excess charges at (13,14). Its older status statements refer to the time of each experiment. Some optional searches need additional dependencies. The reference data in pr107-digits.txt comes from [sobrien032, PR #107](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/107).
- [Download the extended counterexample materials](downloads/Counterexample-16-1.zip) for an alternative replay of the proof.
- [Download only the LaTeX](downloads/Forward-Sampling-TeX.zip) or [verify file checksums](SHA256SUMS).

OpenAI Codex (GPT-6) was used extensively for the reasoning, search, implementation, testing and writing. These are computer-assisted results shared for scrutiny. They have no independent peer review or Lean formalization. No claim of acceptance by a journal, arXiv, or Left to Solve is made.

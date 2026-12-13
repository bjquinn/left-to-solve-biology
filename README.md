# When the necklace bound fails for forward sampling

**Second research draft by bjquinn · 13 December 2026 · Independent review pending**

[One-page illustrated introduction](DNA-in-one-page.pdf) · [Research paper](Forward-Sampling.pdf) · [Complete replay package](downloads/Forward-Sampling-Research.zip) · [LaTeX source](main.tex)

**New in draft 2.** Sections 7 and 8 extend the target criterion to composite lengths and describe the exact four-letter construction for (13,14). The replay package now includes the tables and checks for both results.

A DNA sampler chooses a short fragment from each sliding window. How rarely can it change its choice without ever moving backwards? Kille et al. proved a lower bound in [Bioinformatics](https://doi.org/10.1093/bioinformatics/btae736) and asked in Conjecture 1 whether a particular arithmetic condition guarantees equality.

### A strict gap at (16,1)

Choosing one letter out of sixteen meets the arithmetic condition. The [binary infeasibility proof](counterexample-16-1/) shows that any forward sampler on DNA has at least **2,021,161,090** charged contexts among all 17,179,869,184 possible length-17 strings. The proposed minimum is 2,021,161,084. The original lower bound still holds. This does not give the exact optimum.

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

See the [problem](https://lefttosolve.com/biology/p/minimizer-density-lower-bound-dna), [team board](https://lefttosolve.com/api/desk/board?problem=minimizer-density-lower-bound-dna&since=6441), and [unchanged candidate commits](REPLAY.md). All five candidates were awaiting independent review when posted. We have not established priority for individual cases. [PR #477](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/477) also gives (6,13) and (11,12). The latter is used here to study flexibility with our own seed. The full question for samples longer than one letter remains open in this draft.

### Exact DNA construction at length 27

The [new standalone proof](evidence-13-14/) removes all 28 remaining exceptions from our earlier rule. It selects from 13 overlapping 14-mers and reaches the proposed count of **2,001,599,834,386,904** charges out of **18,014,398,509,481,984** contexts. The proof uses a 185-entry table of visible spacings to choose among ties. This is a finite, computer-assisted candidate awaiting independent review. The universal question for longer samples remains open.

[Download the new proof and checks](downloads/Exact-DNA-13-14.zip) · [Supplementary checks and search](length-27/) · [Left to Solve candidate #6514](https://github.com/bjquinn/left-to-solve-biology/tree/e2e5f69792ec83087f258fd8bc23ad96d5872126/evidence/minimizer-density-lower-bound-dna/bjquinn-6)

### Earlier and related results at length 27

- [Four-letter DNA at (13,14)](extensions/TwentyEight.md). A revised rule reaches the lower bound on all but 28 primitive necklaces, down from 148. The exact remaining gap for this rule is 56 charges in $4^{27}$ contexts. The newer construction above supersedes that upper bound.
- [A criterion for every context length](extensions/Composite.md). The target method extends to composite lengths with short-period choices fixed. At (13,14) on two symbols the construction yields 1,787,965 independent choices while retaining optimality. A second verifier checks all $2^{27}$ binary inputs.
- [Download the additional proofs and checks](downloads/Length-27.zip). This earlier package preserves the intermediate result with 28 exceptions. Use the complete replay package for the exact DNA construction. [Local replay results](extensions/checks.txt).

### Reproduce and inspect

Use [the replay instructions](REPLAY.md) with Python 3.12. No external dependencies are needed for the eight principal programs. [Local results](replication-log.txt) include a fresh rebuild of the option tables and an exact-byte comparison. The interval and format checks alone do not validate the mathematical reductions.

- [Download all earlier research notes, searches and proofs](downloads/research-notes.zip). This chronological collection includes exploratory and superseded results, the earlier standalone JavaScript proof, the binary (13,14) construction and the DNA rule with 296 excess charges at (13,14). Its older status statements refer to the time of each experiment. Some optional searches need additional dependencies. The reference data in pr107-digits.txt comes from [sobrien032, PR #107](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/107).
- [Download the extended counterexample materials](downloads/Counterexample-16-1.zip) for an alternative replay of the proof.
- [Download only the LaTeX](downloads/Forward-Sampling-TeX.zip) or [verify file checksums](SHA256SUMS).

OpenAI Codex (GPT-6) was used extensively for the reasoning, search, implementation, testing and writing. These are computer-assisted results shared for scrutiny. They have no independent peer review or Lean formalization. No claim of acceptance by a journal, arXiv, or Left to Solve is made.

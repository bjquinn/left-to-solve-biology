# Choosing better fragments while preserving optimal density

Research supplement to [the paper](../Forward-Sampling.pdf), 13 December 2026. Austin Quinn (primary author) · BJ Quinn (secondary contributor). Local computer-assisted results, independent review pending.

A fixed preference for less repetitive fragments can be used on every flexible window at once. A window is flagged if its selected fragment contains five or more identical letters in a row. The same selected position can persist through several windows. We therefore also count when a **new** flagged position is selected. This second measure is closer to the behavior of an index that emits each position once.

| Positions to choose from | Fragment length | Relative decrease in flagged windows | Relative decrease in newly selected flagged positions |
|---:|---:|---:|---:|
| 8 | 9 | 9.8724% | 0.4636% |
| 3 | 16 | 0.7501% | 0.0086% |
| 11 | 12 | 15.4535% | 0.1516% |
| 14 | 15 | 15.2549% | 0.0320% |

Each row compares the original table in this repository with the new preference rule, at exactly the same optimal sampling density on independent uniform DNA. The original and revised rates refer to the same kind of event within each column. The paper's 6.67% and 5.23% figures measure earlier, more restricted families. No result here estimates an improvement in search accuracy, memory, or runtime on actual genomes. A new position can still hold a fragment identical to an earlier one.

The [proof](Proof.md) has two main results.

* For a **fixed set of optimal target positions** on every rotation class, a single rule can minimize any fixed fragment score separately at every window. This extends the earlier construction using one level of independent switches. Different windows can now have linked choices.
* For the lifted two-symbol construction, changes in the number of new flagged positions cancel on all circles except those with a unique smallest letter. This explains why the second column of reductions is much smaller. The result also identifies the minimum number of such events within the stated family.

## Try the selector

The four compressed tables are included. Use Python 3.12 and the standard library. Run `python -I picker.py` or import from a script beside picker.py.

```python
from picker import choose, options, starts

word = "AACGAAAAAGTCGTCA"
print(options(word))              # (0, 7)
print(choose(word))               # 7
print(word[7:16])                 # AAGTCGTCA
print(list(starts(word * 3)))     # absolute positions, once apiece
```

The input uses uppercase A, C, G and T. Offsets are zero-based. The optional arguments w and k select a row above. The default score flags a five-letter run. Any fixed, deterministic function of the fragment alone with totally ordered values can be supplied as score. Smaller is preferred, with equal scores resolved to the left. Changing the score function between windows can invalidate the theorem. The files implement a reference selector. They provide no claim of production throughput.

The (14,15) dictionary stores the equivalent of 268,435,456 pairs encoded as bytes using 904,948 bytes. Each layer stores pairs of child identifiers and deduplicates identical pairs. The lookup starts with the last bit of the input mask and walks one layer per symbol. The packing program expands the result and checks the entire digest. File size and in-memory usage are different metrics.

## Reproduce the calculations

For a quick test run `python -I test_picker.py`. To regenerate everything use a writable copy of the [research branch](https://github.com/bjquinn/left-to-solve-biology/tree/research/dna-forward-sampling) or the complete replay archive. The three smaller seeds are at its root. First create the large seed using Node.js in the adjacent length-29 directory. The commands below start inside score-optimal.

```sh
cd ../length-29
node verify29.mjs
cd ../score-optimal
node replay.mjs
python -I test_picker.py --compare
```

The replay needs roughly 550 MiB of additional disk space, plus memory for the tables. It regenerates pairs-*.bin and choice-*.dat in the working copy. Neither network access nor a search solver is needed. The compressed dictionaries in the download are sufficient to use the selector. No replay is required for that.

- **pairs.mjs** derives the common targets from the original binary rule, intersects the two completions for each mask and prunes unsupported choices. It verifies both extreme rules against every binary edge, checks their charge sums and checks the required alignment on every potential conflict.
- **entries.mjs** counts assignments by inclusion-exclusion on equality events and directly counts incoming changes. **automaton.mjs** counts via a suffix automaton and applies the rotation identity. Each checks exact integer counts. The scripts compare with [expected.json](expected.json).
- **pack.mjs** creates the four compressed dictionaries and expands them back. **test_picker.py** checks a separate Python reader against every realizable mask at (8,9) and a reproducible sample at the other sizes. It also tests forwardness on synthetic streams under four scores.
- [checks.txt](checks.txt) records results from a complete local replay. The optimum for (11,12) had also been reported independently in [PR #477](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/477). Here we use our own seed. Other antecedents include [PR #46](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/46), [PR #407](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/407), and the [original necklace bound](https://doi.org/10.1093/bioinformatics/btae736).

OpenAI Codex (GPT-6) was used extensively for reasoning, program construction, testing and writing. These results have no claim of independent priority, peer review, formal verification or acceptance by Left to Solve.

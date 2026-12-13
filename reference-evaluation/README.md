# Do fewer repetitive samples make a smaller index?

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research supplement · 13 December 2026. [Download the offline explorer](Explore.html) and open it in a browser. All figures are local computational results awaiting independent review.

**The effect on an index is small.** At eight positions and sample length nine, avoiding runs of five identical letters reduced flagged windows by 9.04% on roundworm and 9.58% on fruit fly. The corresponding decreases in newly emitted flagged positions were 0.24% and 0.37%. All emitted positions, including clean samples, fell by only 3,508 out of 17,889,328 and 8,169 out of 25,374,711. The mean number of stored positions returned for a sampled 9-letter key decreased by less than one in both assemblies.

These are exact counts for two reference files. They do not establish faster search, lower memory consumption, more accurate matching, or a benefit on other data. A position can be chosen in many overlapping windows. The [rotation argument](../score-optimal/Proof.md) explains this discrepancy under the uniform model. On individual sequences even the **total** number of positions emitted can increase.

## Results on the reference direction

A window contains w+k−1 letters and the rule chooses one of w overlapping fragments of length k. A flagged fragment has five or more consecutive copies of the same letter. The original seed is compared with the [published score rule](../score-optimal/) using the exact tables in [tables.json](tables.json). Each percentage divides by the original count for that same event. The last column is the signed change in the number of all emitted positions.

| Assembly | (w,k) | Windows | Drop in flagged windows | Flagged positions before | Flagged positions after | Drop in flagged positions | Change in all positions |
|---|---|---:|---:|---:|---:|---:|---:|
| ce11 | (8,9) | 100,286,296 | 9.0367% | 1,817,061 | 1,812,644 | 0.2431% | -3,508 |
| ce11 | (3,16) | 100,286,282 | 0.5884% | 6,793,603 | 6,793,404 | 0.0029% | +316 |
| ce11 | (11,12) | 100,286,254 | 10.9746% | 2,012,298 | 2,010,771 | 0.0759% | -8 |
| ce11 | (14,15) | 100,286,212 | 10.0713% | 1,975,495 | 1,975,104 | 0.0198% | +99 |
| dm6 | (8,9) | 142,536,394 | 9.5778% | 1,246,072 | 1,241,458 | 0.3703% | -8,169 |
| dm6 | (3,16) | 142,531,510 | 0.5535% | 4,732,599 | 4,732,256 | 0.0072% | +404 |
| dm6 | (11,12) | 142,521,742 | 11.7221% | 1,398,279 | 1,395,688 | 0.1853% | +10 |
| dm6 | (14,15) | 142,507,090 | 11.4238% | 1,378,165 | 1,377,145 | 0.0740% | +49 |

We counted an emission at the first eligible window of a contiguous stretch and whenever the selected absolute position changed. Advances were nonnegative in every scan. Uniform-source optimality gives a mathematical baseline, with no guarantee that the sampling density stays fixed on these particular sequences.

[observations.json](observations.json) includes the reference and reverse-complement directions. Treat the two orientations as a sensitivity check on the same data. They are separate runs, with no strand canonicalization. The published rule reduced flagged position counts in all 16 comparisons. Whole-record counts can be inspected for [roundworm](ce11-by-record.csv) and [fruit fly](dm6-by-record.csv). Only records with at least one eligible window appear in the CSV for a particular parameter pair. The results apply to pooled counts, with no claim that every record benefits.

## Exact-match lookup counts

For (8,9) in the reference direction, index the selected positions by their exact nine-letter strings. For a key t write c(t) for its list length and q(t) for its number of occurrences across all contiguous nine-letter words. Three quantities are shown.

1. **Sampled query.** Choose an emitted position uniformly and look up its key. The mean list length, including the query position, is $\sum_t c(t)^2/\sum_t c(t)$.
2. **All-word query.** Choose a nine-letter occurrence uniformly, including occurrences the selector skipped. Its mean list length is $\sum_t q(t)c(t)/\sum_t q(t)$. Empty lists count as zero.
3. **Nonempty.** Fraction of all-word queries with a nonempty list. This is a property of the stored keys in the same text. It is not an estimate of alignment sensitivity.

| Assembly | Scope | Rule | Positions | Sampled query | All-word query | Nonempty |
|---|---|---|---:|---:|---:|---:|
| ce11 | whole | seed | 17,889,328 | 1635.035 | 380.102 | 31.3706% |
| ce11 | whole | published | 17,885,820 | 1634.258 | 379.712 | 31.3712% |
| ce11 | whole | stable | 17,888,759 | 1634.572 | 379.930 | 31.3707% |
| ce11 | chrX | seed | 3,156,064 | 249.099 | 56.840 | 29.9285% |
| ce11 | chrX | published | 3,155,419 | 248.965 | 56.782 | 29.9314% |
| ce11 | chrX | stable | 3,156,011 | 249.018 | 56.814 | 29.9291% |
| ce11 | chrX | rare | 3,155,693 | 248.916 | 56.770 | 29.9303% |
| dm6 | whole | seed | 25,374,711 | 1054.444 | 247.852 | 28.8897% |
| dm6 | whole | published | 25,366,542 | 1053.974 | 247.727 | 28.8905% |
| dm6 | whole | stable | 25,374,555 | 1054.237 | 247.814 | 28.8897% |
| dm6 | chrX | seed | 4,193,565 | 217.004 | 59.729 | 28.0245% |
| dm6 | chrX | published | 4,192,001 | 216.814 | 59.692 | 28.0252% |
| dm6 | chrX | stable | 4,193,559 | 216.932 | 59.718 | 28.0241% |
| dm6 | chrX | rare | 4,192,765 | 216.657 | 59.664 | 28.0237% |

The original and published rules use the same candidate pairs. **Seed** reproduces the starting selector. **Published** minimizes the five-letter flag and breaks ties to the left. **Stable** minimizes the same flag and keeps the seed on ties. A stable choice changes exactly those windows where the flag improves. In the additional **rare** experiment the score is the number of occurrences of that fragment outside records whose names begin with chrX. Counts there include every eligible nine-letter occurrence. Only the primary chrX record is used for the lookup evaluation. The score uses no chrX counts. This exploratory comparison was designed after seeing the original assembly counts. This split does not test transfer to another species or another assembly. [lookups.json](lookups.json) records the raw integer numerators and denominators.

The seed tie convention is forward as well. On an edge where an arbitrary pair of choices could go backward, the two windows see the same aligned pair of fragments. Strict scores give the same winner and equal scores revert to the forward seed at both ends. The pinned singleton case remains unchanged. This also shows that the stable rule changes as few seed decisions as possible among rules minimizing the flag in each window of this family.

## Inputs and methods

We used complete soft-masked reference assemblies from UCSC. The [ce11 directory](https://hgdownload.soe.ucsc.edu/goldenPath/ce11/bigZips/) provides the February 2013 WBcel235 roundworm assembly, with 7 records and 100,286,401 letters. The [dm6 directory](https://hgdownload.soe.ucsc.edu/goldenPath/dm6/bigZips/) provides the August 2014 fruit-fly assembly, with 1,870 records and 143,726,002 letters. The program reads chromFa.tar.gz for ce11 and dm6.fa.gz for dm6. These inputs are external and are not redistributed. Both compressed files passed the provider MD5 checks and the names and lengths matched the corresponding chrom.sizes indexes. The [download script](prepare.py) fixes the SHA-256 digests as well.

We fold letter case. Every symbol outside A, C, G, T breaks a stretch. We never cross a gap or a record boundary, and we treat each record as linear. All masks and lookups were deterministic. The full reference counts were independently recomputed in NumPy using explicit position arrays, packed bit slices and cumulative run counts. A separate histogram implementation regenerated all 14 lookup summaries. Both methods used the same decoded records and canonical seed tables. These are implementation cross-checks by the same contributor. No independent reviewer is implied.

## Replay

Use a writable copy of the [full research archive](../downloads/Forward-Sampling-Research.zip) or the research branch. Use Python 3.12 with NumPy and Node.js. Budget about 1.5 GiB of free space, plus working memory. The commands regenerate derived tables and reports. Run them in a scratch copy. Start inside this directory.

```sh
cd ../length-29
node verify29.mjs
cd ../score-optimal
node replay.mjs
cd ../reference-evaluation
python -I prepare.py --fetch
node benchmark.mjs
node lookups.mjs
python -I recheck.py
python -I check_lookups.py
python -I verify.py
```

Only the preparation step needs network access. When both source files are already present you can omit the fetch option. The prepared files use codes 0 through 3 for A, C, G, T, 4 for all other symbols and 5 at record joins. The JavaScript benchmark uses rolling masks. The lookup program uses half-window tables. The NumPy checks take longer and compare every reported aggregate. The explorer is a self-contained display of the archived results. [Verification log](checks.txt).

Prepared with extensive use of OpenAI Codex (GPT-6) for research, programming, validation and writing. The general conjecture for longer samples remains open in this work.

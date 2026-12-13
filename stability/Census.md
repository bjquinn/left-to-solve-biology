# What can a different choice of sample save?

[All counts](census.json) · [Edit-by-edit program](census.mjs) · [Position-by-position program](by_position.mjs) · [Verification output](census-checks.txt)

**A changed letter inside a stored fragment always destroys that particular entry.** If the sampler still chooses the position, it now stores different text. If it stops choosing the position, the old entry is gone as well. On these two files that simple observation accounts for over 95% of lost entries under the original rule.

## Exhaustive comparison

For each site, try the other three letters separately and return to the unchanged reference before the next edit. The index contains one entry per distinct selected position, with its nine-letter text. Compare old entries against the new index at the same positions. Sum the missing entries across substitutions. Several old entries can disappear in a single trial.

Each run covers all valid A,C,G,T segments of length at least 16. A shorter segment yields no picks and contributes zero lost entries under any substitution. Gaps and record boundaries stay fixed. The reference orientations together have 242,859,425 eligible sites, hence **728,578,275 edits per rule**. We also checked the reverse complements separately. The rules are directional.

| Reference | Eligible sites | Edits | Original losses | Stable fragment losses | Relative decrease |
|---|---:|---:|---:|---:|---:|
| Roundworm ce11 | 100,286,401 | 300,859,203 | 503,797,838 | 503,681,494 | 0.02309% |
| Fruit fly dm6 | 142,573,024 | 427,719,072 | 716,304,174 | 716,037,352 | 0.03725% |
| ce11 reverse complement | 100,286,401 | 300,859,203 | 503,756,174 | 503,646,400 | 0.02179% |
| dm6 reverse complement | 142,573,024 | 427,719,072 | 716,228,029 | 715,974,879 | 0.03534% |

For the two reference orientations, the reductions of 116,344 and 266,822 entries work out to about **0.39 and 0.62 fewer losses per thousand edits**. The earlier [systematic subsample](isolated.json) gave 0.0258% and 0.0368% relative decreases. All those subsample counts were recovered inside the full pass.

## A counting identity and bound for any forward rule

Let W be the number of valid windows and P the number of stored positions before editing. Let k be the fragment length, w the number of choices, and q the alphabet size. Each window has length w+k−1. Let M count old position-and-text entries lost over all isolated single substitutions on the given text.

For each stored entry, all (q−1)k edits inside its text lose the entry. Write E for losses caused by edits **outside** that entry. Then

    M = (q−1)kP + E
    0 ≤ E ≤ (q−1)(wP−W).

To prove the upper bound, suppose h windows originally select the entry. Forwardness means they are consecutive, since the chosen absolute positions cannot decrease. Any edit missing even one of these windows leaves that window selecting the same entry. Their intersection has length w+k−h and contains the entire k-letter fragment. That leaves only w−h possible external edit sites. Summing over entries, the h values sum to W. This argument includes the ends of finite segments.

For fixed P each term in the first summand is unavoidable. Comparing two rules can also change P on a particular file. It is useful to separate this effect from susceptibility to nearby edits.

| Reference and rule | P | Inside losses, 27P | Outside losses, E |
|---|---:|---:|---:|
| ce11 original | 17,889,328 | 483,011,856 | 20,785,982 |
| ce11 stable fragment | 17,887,766 | 482,969,682 | 20,711,812 |
| dm6 original | 25,374,711 | 685,117,197 | 31,186,977 |
| dm6 stable fragment | 25,371,472 | 685,029,744 | 31,007,608 |

Inside losses accounted for 95.87% and 95.65% of the original totals. Outside losses fell by 0.357% and 0.575% respectively. The remaining reductions of 42,174 and 87,453 inside losses are exactly 27 times the smaller number of stored positions. A shorter list of entries can lose fewer entries for that reason alone.

## Two ways to count

* [census.mjs](census.mjs) sweeps over edit sites. It evaluates four possible letters at the center of each local block and records the positions selected before and after each edit. At boundaries it clips the block to valid sequence. It compares with a direct string implementation on **every** boundary site and a deterministic subset of interior sites. It also checks the earlier one-in-101 trials and the total number of windows and segments.
* [by_position.mjs](by_position.mjs) follows each original position p through its consecutive supporting windows, from start L through R. The only possible outside edit sites are R through p−1 and p+9 through L+15. For each replacement it searches all valid windows capable of selecting p that include the edit. An unchanged window cannot newly select p. The implementation maintains a rolling buffer of eight windows, clips to valid starts at both boundaries and checks the exact external site budget from the bound above.

The second program reproduced all twelve totals for missing entries and outside losses across three rules, two orientations and two references. Both programs use the same prepared files and tables. These checks by the same author serve different purposes from independent review.

In [census.json](census.json), `lost` and `gained` count selected positions without testing text. `missing` is M, `direct` is the inside contribution, and `outside` is E. `uncovered` counts originally covered letters without an intact shared entry covering them after the edit. `noLoss` counts substitutions with no original entry missing. `boundary` counts sites lacking a full 33-letter neighborhood, `checks` counts direct string trials per rule and `sampleSites` counts the earlier systematically sampled sites. The position-based cross-check covers the main missing-entry metric. Auxiliary fields are checked on subsets.

## Replay

Follow the [preparation instructions](README.md#replay) to obtain the reference files. The published JSON files suffice for the remaining comparisons. From this directory run the following with Node.js. Each command uses four worker threads. The check option keeps the published data intact. Omit it to regenerate census.json.

```sh
node census.mjs --check
node by_position.mjs
```

These counts are exact for the specified inputs and edit model. They do not establish better search speed, alignment sensitivity, or performance on a new reference. Whether any of the rules minimizes the sequence-level metric remains open in this work.

# How often does one changed letter disrupt a sample?

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research supplement · 13 December 2026 · Local verification only

[Mathematical proof](Proof.md) · [Offline interactive examples](Explore.html) · [Run the picker](picker.py) · [Check log](checks.txt)

A sliding window looks at 16 letters and chooses a short stretch to remember. Many overlapping windows can point to the same stretch. Here we ask how often a single edit changes that choice, while keeping the original rate of change as the window slides on uniform input.

**The distinction between a window and a stored entry matters.** For nine-letter samples, the rule optimized to preserve the sample lost about 1.2% fewer picks in individual windows. When repeated picks of the same position were counted once, the reduction in lost entries was only 0.023% on the roundworm reference and 0.037% on the fruit fly reference across [every eligible single substitution](Census.md). The results give little reason on their own to expect an appreciable improvement in a search tool.

To try an example, download [Explore.html](Explore.html) and open it locally in a browser. It contains all three width-8 tables. Select a position and a replacement letter, or try **Original wins** to see a counterexample to pointwise improvement. The display numbers positions from 1. The code and proof use zero-based offsets.

## Exact comparison on uniform input

For each possible window, change any one letter to one of its three alternatives. There are 206,158,430,208 directed edits. A **move** occurs when the selected start changes. A **fragment loss** occurs when the start moves or the selected text at the original start changes. A match at a different position does not rescue the pick under this definition.

| Choices of start | Sample length | Rule | Moves | Fragment losses |
|---:|---:|---|---:|---:|
| 8 | 9 | Original | 48,321,083,772 | 123,627,697,518 |
| 8 | 9 | Stable position | **46,436,087,654** | 122,251,298,514 |
| 8 | 9 | Stable fragment | 46,602,703,342 | **122,148,917,390** |
| 16 | 1 | Original | 40,910,845,316 | 40,997,069,832 |
| 16 | 1 | Stable position | **37,670,233,440** | **37,756,457,956** |

The bold values are proved minima **within the specified choice lists**, allowing dependence on all the letters. The original rules come from the [width-8 construction](../score-optimal/) and [width-16 binary optimum](../binary-optimum/). For width 8 the best move rate drops from 23.43881% to 22.52447%, a relative decrease of 3.901%. The best fragment loss rate drops from 59.96733% to 59.25002%, a relative decrease of 1.196%. At width 16 the best move rate decreases by 7.921% relative to the original.

The number of changes when sliding over all 4¹⁷ contexts stays at 3,031,741,624 for width 8 and 2,021,161,878 for width 16. Width 8 attains the density lower bound. At width 16 the unrestricted lower bound is still 788 changes below the construction. A one-window modification can evade [both screening tests](../support-16/) at a cost of exactly six extra directed moves in the edit count. [Section 4 of the proof](Proof.md#4-exact-cost-of-escaping-both-width-16-tests) establishes minimality within the lists. This modified rule ties the width-16 sliding count.

## Two complete reference files

We used the same [UCSC files, coding and boundaries](../reference-evaluation/) as in the earlier benchmark. All 48 possible substitutions were evaluated for every valid window, separately for the reference and reverse complement. The optimized rules were computed under the uniform model. Neither file was used for fitting. The table gives relative reductions compared with each original rule on the reference orientation. Different columns use different objectives.

| File | Valid windows | Width 8, moves | Width 8, fragment losses | Width 16, moves |
|---|---:|---:|---:|---:|
| Roundworm ce11 | 100,286,296 | 4.144% | 1.250% | 9.207% |
| Fruit fly dm6 | 142,536,394 | 4.044% | 1.224% | 7.950% |

On the unedited references the width-8 fragment rule emitted 1,562 and 3,239 fewer distinct positions respectively. The width-16 position rule emitted 275 and 156 **more** positions. Equal density on uniform input does not force equal counts on a particular file.

[observed.json](observed.json) reports both orientations, all five rules, total emitted positions and the two edit counts. The JavaScript program uses histograms, accounting separately for edits that remove a sole minimum. It also makes 587,568 and 834,720 explicit single-edit checks per rule per orientation on systematic subsets. A separate NumPy implementation reproduced all 20 rows from the same inputs and lookup tables.

## What survives after repeated positions are counted once?

The [complete count and general bound](Census.md) cover 728,578,275 edits on the reference orientations. More than 95% of losses under the original rule occurred inside the nine letters being stored. Two implementations agreed on all twelve totals, including the reverse complements. The table below preserves the earlier systematic sample as a separate check.

### Systematic subsample

For width 8, start with an index of distinct pairs of position and nine-letter text. Consider a single edit to the reference. Count how many old pairs disappear, including cases where the position survives with changed text. Reset to the original before each edit. The table sums lost pairs **across edits**. An index entry affected by several separate trials counts once per trial.

| Reference | Sites | Edits | Lost pairs, original | Lost pairs, stable fragment | Fewer lost pairs |
|---|---:|---:|---:|---:|---:|
| ce11 | 992,934 | 2,978,802 | 4,987,530 | 4,986,242 | 1,288 (0.0258%) |
| dm6 | 1,410,914 | 4,232,742 | 7,091,711 | 7,089,102 | 2,609 (0.0368%) |

We visited encoded array indices 16, 117, 218, …, including separator bytes when computing indices. We kept sites having 16 valid letters on each side and tried every other letter. The reverse complement uses the same sites. These are systematic trials, without a random sampling or population inference claim.

For an edit at position 16 within a block of 33, only window starts 1 through 16 see it. Starts 0 and 17 give the adjacent unaffected choices. Since each rule moves forward, an earlier window cannot choose a position beyond the left neighbor, and a later one cannot choose before the right neighbor. The two neighbors therefore suffice to account for duplicates and preserved coverage. The rightmost letter at 32 can only be covered inside the block by an unchanged neighbor and cannot contribute a loss. A direct implementation with longer flanks checks the first admitted site and every 4,096th admitted site thereafter.

[isolated.json](isolated.json) also records old positions lost regardless of text, new positions gained, and originally covered letters left without coverage by any unchanged pair. The data do not measure speed, search sensitivity or accuracy. Multiple nearby edits, insertions, deletions and matching the same text at another position are outside this test.

## Replay

Use the full research checkout or unzipped archive. Start in this directory with Python 3.10 or later and assertions enabled. The exact mathematical verification uses only the standard library. No network access or solver is needed.

```sh
python -I -B verify.py
python -I -B escape.py
```

The first program compares all reported counts to [uniform.json](uniform.json) and verifies feasible flows bounding each optimum. The second checks the changed rule against both test implementations. Optional regeneration takes a new output directory, for example `python -I -B search.py regenerated`. A lookup from Python in this directory is `from picker import choose` followed by `choose("CCAACTAAGTACGCAA", 8, "fragment")`.

For the reference experiments use a scratch copy, Node.js and Python with NumPy. The preparation step downloads the two public files and checks them. Omit the fetch flag if already available. The Node programs regenerate the two reference JSON files. The NumPy program cross-checks the full window results.

```sh
cd ../reference-evaluation
python -I prepare.py --fetch
cd ../stability
node benchmark.mjs
node isolated.mjs
python -I -B recheck.py
node census.mjs --check
node by_position.mjs
```

## Context

[Kille et al.](https://doi.org/10.1093/bioinformatics/btae736) study density bounds for forward sampling. Work on [local k-mer selection](https://academic.oup.com/bioinformatics/article/38/20/4659/6432031) and [parameterized syncmers](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645665/) studies conservation and the effects of sequence changes. Our exact objective concerns one uniformly chosen substitution in a 16-letter window under specified constraints. The separate index trials ask how well the window objective translates to distinct entries. The different objectives and error models preclude a direct ranking against those methods.

Prepared with extensive use of OpenAI Codex (GPT-6) for research, programming, validation and writing. All checks here were performed by the same contributor. No independent sign-off or priority claim is implied.

# Forward sampling on DNA

Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Working draft · 14 December 2026. The [evidence table](README.md) links to the submitted contributions and their contributor review records. The research supplements are checked locally. No peer review, Lean formalization, settlement or priority is claimed. The paper discloses use of Codex. Source article https://doi.org/10.1093/bioinformatics/btae736

Start with the [illustrated overview](DNA-in-one-page.pdf) or [draft 8](Forward-Sampling.pdf). Run commands from the directory containing this guide. Check SHA256SUMS before regenerating any outputs. On a system with GNU coreutils, use `sha256sum -c SHA256SUMS`.

## A test on 163 windows

The [direct comparison proof](overlap-test-16/) and both size checks are in the [standalone package](downloads/Forward-Sampling-Overlap-Test.zip). From its root, run these three commands and the nine commands in the next section for the supporting results.

    python -I -B overlap-test-16/test.py
    python -I -B overlap-test-16/proof.py
    node overlap-test-16/alternate.mjs

## A five-letter test saves 211 moves

From the repository or the [offline package](downloads/Forward-Sampling-Five-Letter-Test.zip), run the following with assertions on. See the [construction](five-word-16/), [extremal calculation](five-word-16/Overlap.md) and [classification](efficient-edits-16/).

    python -I -B counterexample-16-1/run.py
    node binary-optimum/crosscheck.mjs
    python -I -B five-word-16/sampler.py
    node five-word-16/count.mjs
    python -I -B five-word-16/screen.py
    node five-word-16/optimum.mjs
    python -I -B five-word-16/alternate.py
    python -I -B connected-edits-16/verify.py
    python -I -B efficient-edits-16/run.py

## A two-letter test saves 116 moves

See the [new upper bound](pair-rule-16/) and the [recorded checks](pair-rule-16/checks.txt). From the repository or [standalone ZIP](downloads/Forward-Sampling-Two-Letter-Test.zip) root, verify the old endpoints, the new count, and the reconstruction of all 103 rows.

    python -I -B counterexample-16-1/run.py
    node binary-optimum/crosscheck.mjs
    python -I -B pair-rule-16/sampler.py
    node pair-rule-16/count.mjs
    python -I -B pair-rule-16/slides.py
    python -I -B pair-rule-16/derive.py

## Fewer rotation comparisons

The [proof and precise condition](circular-16/Placements.md) build on the three certificates in the next section. See the [test results](circular-16/placement-checks.txt). All files for both sections are in the [circular-order package](downloads/Forward-Sampling-Circular-Order.zip). The candidate checker tests agreement on rotations. Verify forwardness separately.

    python -I -B circular-16/placements.py
    node circular-16/cover.mjs
    python -I -B circular-16/one-edit.py
    node circular-16/screen.mjs --demo

## Circular order with no extra short-list agreements

See the [new proof](circular-16/), [routing argument](circular-16/Routing.md) and [recorded checks](circular-16/checks.txt). The [separate ZIP](downloads/Forward-Sampling-Circular-Order.zip) includes all files needed for these checks. The Python and JavaScript proof readers are alternatives. Omit --native to use Python without python-sat.

    python -I -B circular-16/paths.py
    node circular-16/subsets.mjs
    python -I -B circular-16/audit.py
    python -I -B circular-16/weights.py
    python -I -B circular-16/routes.py
    python -I -B circular-16/example.py
    node circular-16/replay.mjs a
    node circular-16/replay.mjs b
    node circular-16/replay.mjs c
    python -I -B circular-16/obstruction.py a --native
    python -I -B circular-16/obstruction.py b --native
    python -I -B circular-16/obstruction.py c --native
    node binary-optimum/crosscheck.mjs

## Circular order after removing one letter

See the [proof and hypotheses](cyclic-order-16/) and [recorded checks](cyclic-order-16/checks.txt). The path and example programs use the Python standard library. The proof readers independently rebuild the assignment constraints. The faster Python command uses python-sat. Omit --native to use standard Python only.

    python -I -B cyclic-order-16/paths.py
    python -I -B cyclic-order-16/example.py
    node cyclic-order-16/replay.mjs
    python -I -B cyclic-order-16/obstruction.py --native

## Choosing an order for an arbitrary partition

The [general proof](many-groups-16/Proof.md) uses the two-group bounds below. The [recorded checks](many-groups-16/checks.txt) include a recursion over partitions, comparisons of every order on small examples, and independent counts of the move probabilities.

    python -I -B many-groups-16/grouping.py
    python -I -B many-groups-16/test.py

## Costs based on separated ones

The [binary proof](two-groups-16/Spacing.md) uses the four cases in the next section and the additional case named low. See the [combined checks](two-groups-16/spacing-checks.txt). The Python checker can run with the standard library alone by omitting --native. The faster option shown uses python-sat.

    python -I -B two-groups-16/spacing.py
    node two-groups-16/replay.mjs low
    python -I -B two-groups-16/verify.py low --native

## Choosing an order for two groups

The [two-group proof](two-groups-16/Proof.md) uses a lower bound based on nonneighboring positions. The [recorded checks](two-groups-16/checks.txt) include direct shift counts, 1,694 interleavings and both readers on all four exclusions. Python verification uses the standard library by default. With python-sat installed, adding --native to each verify.py command uses faster propagation.

    python -I -B two-groups-16/optimum.py
    python -I -B two-groups-16/test.py
    node two-groups-16/replay.mjs separated
    node two-groups-16/replay.mjs four
    node two-groups-16/replay.mjs tight
    node two-groups-16/replay.mjs five
    python -I -B two-groups-16/verify.py separated
    python -I -B two-groups-16/verify.py four
    python -I -B two-groups-16/verify.py tight
    python -I -B two-groups-16/verify.py five

## Combining the first table with the remaining letters

The [priority result](priority-join-16/) uses the earlier binary bounds and four new finite exclusions. The [recorded checks](priority-join-16/checks.txt) include both readers and the direct price comparison.

    python -I -B priority-join-16/optimum.py
    python -I -B priority-join-16/test.py
    node priority-join-16/replay.mjs boundary
    node priority-join-16/replay.mjs second
    node priority-join-16/replay.mjs adjacent
    node priority-join-16/replay.mjs pair
    python -I -B priority-join-16/verify.py boundary
    python -I -B priority-join-16/verify.py second
    python -I -B priority-join-16/verify.py adjacent
    python -I -B priority-join-16/verify.py pair

## All circular binary pair weights

The [complete formula](binary-complete-16/) and [lower bound](binary-complete-16/Proof.md) build on the earlier results below. The [recorded output](binary-complete-16/checks.txt) includes independent price calculations, both rectangle proofs and both readers of all fourteen new exclusions.

    python -I -B binary-complete-16/optimum.py
    node binary-complete-16/direct.mjs
    python -I -B binary-complete-16/test.py
    python -I -B binary-complete-16/rectangles.py
    node binary-complete-16/rectangles.mjs
    node binary-complete-16/replay.mjs first
    node binary-complete-16/replay.mjs second
    node binary-complete-16/replay.mjs third
    node binary-complete-16/replay.mjs rise
    node binary-complete-16/replay.mjs four
    node binary-complete-16/replay.mjs six
    node binary-complete-16/replay.mjs eleven
    node binary-complete-16/replay.mjs ridge
    node binary-complete-16/replay.mjs alone
    node binary-complete-16/replay.mjs short
    node binary-complete-16/replay.mjs raise2
    node binary-complete-16/replay.mjs raise3
    node binary-complete-16/replay.mjs raise5
    node binary-complete-16/replay.mjs raise4

## When the sixth sampling rule helps

The [formula for repeat-weight ratios of at least 3](phase-16/) uses the earlier tables and exclusions below. The [proof](phase-16/Proof.md) includes one new exclusion. See the [recorded output](phase-16/checks.txt) for agreement between direct scores and the rotation census and for two certificate checks.

    python -I -B phase-16/phase.py
    node phase-16/direct.mjs
    python -I -B phase-16/test.py
    node phase-16/replay.mjs residue
    python -I -B phase-16/verify.py residue

## Six optimal rules for strongly unequal repeat weights

The [six-rule formula](six-rules-16/) and its [proof](six-rules-16/Proof.md) build on the three sections below. These commands check the table, boundaries and ten exclusions. The [recorded output](six-rules-16/checks.txt) includes the separate Python proof reader.

    python -I -B six-rules-16/six.py
    node six-rules-16/direct.mjs
    python -I -B six-rules-16/test.py
    node six-rules-16/replay.mjs linear
    node six-rules-16/replay.mjs constant
    node six-rules-16/replay.mjs minusone
    node six-rules-16/replay.mjs minustwo
    node six-rules-16/replay.mjs minusthree
    node six-rules-16/replay.mjs fourth
    node six-rules-16/replay.mjs threeones
    node six-rules-16/replay.mjs onetwo
    node six-rules-16/replay.mjs zeros
    node six-rules-16/replay.mjs bottom

## The exact switch for large change weights

The [proof and new tables](high-change-16/) use the earlier exclusions described below. Compare the two score calculations, check the boundary cases and replay the eight new exclusions from the root of the research checkout. The [log](high-change-16/checks.txt) includes the Python replays.

    python -I -B high-change-16/compare.py
    node high-change-16/direct.mjs
    python -I -B high-change-16/test.py
    node high-change-16/replay.mjs tail3
    node high-change-16/replay.mjs tail2
    node high-change-16/replay.mjs tail1
    node high-change-16/replay.mjs peak
    node high-change-16/replay.mjs pair
    node high-change-16/replay.mjs split
    node high-change-16/replay.mjs carry
    node high-change-16/replay.mjs last

## Unequal repeat weights and optimal priority sampling

The [unequal-weight theorem](unequal-16/) uses the earlier binary exclusions in the two sections below. The [priority formula](unequal-16/Priority.md) follows by summing over the possible fillings of a binary pattern. Run the four numerical checks and the six additional proof checks from the repository root. See the [recorded output](unequal-16/checks.txt) for both proof readers.

    python -I -B unequal-16/scores.py
    node unequal-16/direct.mjs
    node unequal-16/four.mjs
    python -I -B unequal-16/test.py
    node unequal-16/replay.mjs two
    node unequal-16/replay.mjs three
    node unequal-16/replay.mjs edge
    node unequal-16/replay.mjs four
    node unequal-16/replay.mjs five
    node unequal-16/replay.mjs border

## Exact binary minimum for weighted changes on a circle

The [alternation proof](alternation-16/) uses the six exclusions below together with the earlier alternating exclusion. The first three commands verify the table, exact switch comparisons, weighted examples and a four-letter consequence. The [recorded output](alternation-16/checks.txt) includes a second implementation of each new exclusion.

    python -I -B alternation-16/scores.py
    node alternation-16/direct.mjs
    node alternation-16/four.mjs
    node six-exceptions/replay.mjs --alternating
    node alternation-16/replay.mjs 1
    node alternation-16/replay.mjs 2-9
    node alternation-16/replay.mjs 2-10-5
    node alternation-16/replay.mjs 2-11-1
    node alternation-16/replay.mjs 3-7
    node alternation-16/replay.mjs 4-4

## Six binary exceptions and weights on neighboring letters

The [classification](six-exceptions/) includes three explicit rules. The first command checks the classification. The second checks a different exclusion needed for the [weighted binary result](six-exceptions/Prices.md). Each regenerates the constraints before replaying the deductions. For Python alternatives see the [instructions](six-exceptions/README.md#reproduction).

    node six-exceptions/replay.mjs
    node six-exceptions/replay.mjs --alternating

The following commands check examples for the binary formula and the [priority order](six-exceptions/Priority.md) on larger alphabets. The results also use the earlier [frequency threshold proof](threshold-16/). See the [recorded output](six-exceptions/checks.txt).

    python -I -B six-exceptions/prices.py
    node six-exceptions/prices.mjs
    python -I -B six-exceptions/priority.py
    node six-exceptions/priority.mjs
    python -I -B six-exceptions/swaps.py

## Letter counts and independent changes at width 16

The [proof](histogram-16/) is separate from draft 8. It permits different anchor letters on different supports. The last two commands are alternative replays of the same contradiction, using Python 3.10 or later and Node.js respectively.

    python -I -B histogram-16/weights.py
    python -I -B histogram-16/audit.py
    python -I -B histogram-16/switches.py
    node histogram-16/switches.mjs
    python -I -B histogram-16/obstruction.py
    node histogram-16/replay.mjs

## When successive letters are correlated

The [repeat model](histogram-16/Repeat.md) uses the same table. The first check derives the changes and verifies both polynomials by counting runs. The second tracks the last concrete letter and repeat count instead.

    python -I -B histogram-16/repeat.py
    node histogram-16/repeat.mjs

The [extension](histogram-16/Refresh.md) handles unequal frequencies and mixtures. The second check enumerates the relevant four-letter words for the two-source example.

    python -I -B histogram-16/refresh.py
    node histogram-16/refresh.mjs

## Exact counts of independent choices

[Supplement on independent choices](independent/). For a quick check of the counting proof use Python 3.12 with assertions. The second command runs both counting programs and the separate synthetic-source checks, using Node.js and Python.

    python -I -B independent/symbolic.py
    python -I -B independent/check.py

## Five-letter supplement

See the [counting argument, sets and finite proofs](five-letters/). Run the following from the repository root. The last check can take several minutes.

    python -I -B five-letters/verify.py
    node five-letters/window.mjs
    node five-letters/window.mjs 230

## Separate paper on reverse-complement symmetry

Read the [paper](symmetric/Reverse-Complements.pdf) and [check descriptions](symmetric/). These commands use the Python standard library and Node.js. The final command checks all 24,137,569 rank assignments against the recorded table.

    python -I -B symmetric/odd.py
    python -I -B symmetric/width.py
    node symmetric/direct.mjs

## Supplement to draft 5 on universal hitting sets

The [coverage result](hitting-17/) uses the original binary table to construct a 16 KiB membership file. The second program needs only that file. The third verifies the minimum edit count from the specified binary starting set. Use the Python 3.12 standard library with assertions enabled. The strict comparison to forward sampling also uses the original counterexample check listed below.

    python -I -B hitting-17/flags.py
    python -I -B hitting-17/audit.py
    python -I -B hitting-17/distance.py

## Find a check by section

| Draft 8 section | What to inspect |
|---|---|
| 1–3 | [Infeasibility trace](counterexample-16-1/), [exact binary rule](binary-optimum/), [weighted bound](weighted-16/), [two-letter test](pair-rule-16/), [five-letter test](five-word-16/) and [163-window test](overlap-test-16/) |
| 4 | [Infinite family](multiples-of-17/). Its long proof needs Python-SAT. |
| 5–6 | [Sorting](projection/), [sharp edit rates](connected-edits-16/) and [equality cases](efficient-edits-16/) |
| 7–10 | [Choice checker](check_choices.py), [weighted rule](evidence-3-16/), [runs](run_bias.py), [independent count](check_run_bias.py), [width 10](evidence-10-11/) and [width 12](evidence-12-13/) |
| 11–13 | [Composite lengths](extensions/Composite.md), [width 13](evidence-13-14/), [width 14](evidence-14-15/) and [alternative choices](length-29/) |
| 14–16 | [Scores](score-optimal/), [edits](stability/), [reference scans](reference-evaluation/) and [distinct entries](stability/Census.md) |
| 17 | [Exact binary threshold](threshold-16/) and [first exclusion](skew-16/) |
| 18 | [Width 15](evidence-15-16/) and [independent program](optimal-31/) |
| 19 | [Third-order bound](three-runs/Proof.md), [numerical intervals](three-runs/scan.txt) and [comparison rule](ordered-31/) |
| 20 | Submission links, disclosures and replay instructions. |

To build the documents, use `tectonic main.tex` with a TeX bundle and `python -I overview.py` with ReportLab installed. The latter checks the illustrated example and writes DNA-in-one-page.pdf by default. Neither renderer is needed to verify the proofs. Draft 8 links to the [fixed evidence revision](https://github.com/bjquinn/left-to-solve-biology/tree/65bbfd4da51facb182ac70fb157db6cec619522b).

## Exact solution for fifteen choices at length 31

[The certificate](evidence-15-16/) and [separate checks](optimal-31/) replace the earlier upper bound. The first program is the standalone submission. Each other program is optional. Node.js needs space for a 1 GiB table. The Python programs use only the standard library.

    python -I -B evidence-15-16/run.py
    node optimal-31/direct.mjs
    python -I -B optimal-31/delta.py
    python -I -B optimal-31/markov.py
    python -I -B optimal-31/repeated.py

## Earlier upper bound at length 31

See [the proof and two output logs](length-31/). The first command runs a standalone Python check on a shared tree. The second uses only Node.js built-ins and expands the table in memory. It needs a 1 GiB buffer. It lists 31 exceptional binary circles. This is an upper bound on the optimum.

    python -I -B length-31/run.py
    node length-31/direct.mjs

## The ordered scan for repeated letters

The [supplement](ordered-31/) includes [proofs](ordered-31/Proof.md) and two ways to calculate the move counts. The third program verifies the small case at width three. All three use Python 3.12 and its standard library.

    python -I -B ordered-31/rules.py
    python -I -B ordered-31/enumerate_rates.py
    python -I -B ordered-31/small.py

## Unrestricted bounds for persistent sources

The [third-order proof](three-runs/Proof.md) uses the same model. The scripts give [exact rates](three-runs/scan.txt), a finite search over triple colorings and [another count](three-runs/check.txt). Both use the Python 3.12 standard library.

    python -I -B three-runs/scan.py
    python -I -B three-runs/check.py

## Core checks

In an extracted copy, use Python 3.12 with assertions enabled. The following standard library checks require no installation or network access. The long proof for the infinite family requires an additional run described below.

    python -I counterexample-16-1/run.py
    python -I binary-optimum/verify.py
    python -I binary-optimum/obstruction.py
    python -I weighted-16/obstruction.py
    python -I weighted-16/weights.py
    python -I multiples-of-17/counts.py
    python -I check_choices.py
    python -I run_bias.py
    python -I check_run_bias.py
    python -I evidence-3-16/run.py
    python -I evidence-10-11/run.py
    python -I evidence-12-13/run.py
    python -I evidence-13-14/run.py
    python -I evidence-14-15/run.py

The counterexample checker replays the exact 0-1 proof and outputs a rigorous lower bound on the minimum, strictly greater than the proposed value. The upper endpoint 1 in the original candidate is trivial. The separate binary-optimum supplement gives the improved DNA upper bound 2021161878 / 17179869184, exact in its stated family. For a second implementation run node binary-optimum/crosscheck.mjs. Its optional search.py requires python-sat. The five evidence folders each explain their own finite reduction. The Python replay checks do not replace scrutiny of the mathematical arguments.

The choice checker verifies 321091678, 2933666758 and 734406335048 independent binary decisions on actual DNA windows, respectively. An optional run of 'python -I switches.py' regenerates the three options files in place from the included seed files. SHA256SUMS covers the full package except the checksum list itself. All masks use zero for letters equal to the window minimum, one for larger letters, most significant bit first. Each options byte has the smaller offset in the high nibble and the larger offset in the low nibble. If they coincide the choice is forced. A seed byte is one offset. The all-one mask has no corresponding DNA window.

The function pick(window,C) in run_bias.py uses the bytes of options-8-9.bin to avoid selecting a 9-mer with a run of five identical letters when the other option is clean. Each of the two counting scripts reproduces the reduction from 78992294 to 73724118 flagged windows out of 4294967296. A flagged window is not a count of unique sampled sites. This is an exact calculation on the uniform model, without a claim about measured genome-index performance.

## Exact frequency threshold and priority order

See the [proof](threshold-16/) and [results log](threshold-16/checks.txt). This supplement reuses the existing skew-16 proof files and the binary-optimum offset table. Use the first two commands with Python alone, the third with Node.js and the fourth with python-sat==1.9.dev27. The two proof replays are alternatives.

    python -I -B threshold-16/obstruction.py
    python -I -B threshold-16/measure.py
    node threshold-16/direct.mjs
    python -I -B threshold-16/audit.py

## Dominant letters and large alphabets

This [supplement](skew-16/) follows Draft 4. The first two commands use the standard library. The third needs Node.js. The optional fourth check uses python-sat==1.9.dev27. See [the results](skew-16/checks.txt).

    python -I -B skew-16/obstruction.py
    python -I -B skew-16/measure.py
    node skew-16/direct.mjs
    python -I -B skew-16/audit.py

## Sorting by rank after grouping the letters

See the [proof and measurements](projection/) for the prerequisite binary and stability checks. The numerical comparisons use Node.js and Python with NumPy.

    node projection/count.mjs
    python -I -B projection/audit.py
    node projection/small.mjs

## Connected changes to a width-16 rule

The [connected edit bound](connected-edits-16/) comes with a [self-contained download](downloads/Forward-Sampling-Connected-Edits.zip) and [recorded output](connected-edits-16/checks.txt). Run these commands at the repository root or at the root of the extracted package. The two middle checks validate the signed prices. The final two check the limit of the price method and demonstrate the connected groups on specific edits.

    python -I -B counterexample-16-1/run.py
    node binary-optimum/crosscheck.mjs
    python -I -B connected-edits-16/verify.py
    node connected-edits-16/audit.mjs
    python -I -B connected-edits-16/sharp.py
    python -I -B connected-edits-16/components.py

## Distance from the width-16 rule

The [new distance bound](edit-bound/) uses the original binary contradiction and the reference table verified above. Run the following with Python 3.10 or later and assertions enabled. These use only the standard library. The optional discovery program needs additional packages and is described in the note.

    python -I -B edit-bound/verify.py
    python -I -B edit-bound/audit.py
    python -I -B edit-bound/screen.py --demo

## Single-letter edits

For the [proof and results](stability/) use Python 3.10 or later with assertions on. The two checks need only the standard library.

    python -I -B stability/verify.py
    python -I -B stability/escape.py

To reproduce the separate reference counts on ce11 and dm6, use a scratch checkout with Node.js, Python and NumPy. The preparation step can reuse previously downloaded inputs. See the supplement for details.

    cd reference-evaluation
    python -I prepare.py --fetch
    cd ../stability
    node benchmark.mjs
    node isolated.mjs
    python -I -B recheck.py
    node census.mjs --check
    node by_position.mjs
    cd ..

Open stability/Explore.html locally to compare individual edits without installing software.

## Screening tests for width 16

Run these commands with Python 3.10 or later and assertions enabled. The two obstruction checks can take several minutes apiece. Each directory contains a separate proof and test. The first counting program serves both.

    python -I support-16/counts.py
    python -I support-16/obstruction.py
    python -I support-16/crosscheck.py
    python -I support-16/screen.py
    python -I support-16/demo.py
    python -I support-16/five-copies/obstruction.py
    python -I support-16/five-copies/crosscheck.py
    python -I support-16/five-copies/screen.py
    python -I support-16/five-copies/demo.py

Each directory also has an optional audit.mjs. Run it with Node.js for an independent count of distinct windows.

## Separate proof for multiples of 17

The counts.py example check above does not replay the scaled theorem. For its full 505109-line proof, install python-sat==1.9.dev27 in a dedicated environment, then run python -I multiples-of-17/replay.py. This can take tens of minutes or longer. See multiples-of-17/README.md. No extra dependencies are needed for weighted-16.

## Reference assemblies

Open reference-evaluation/Explore.html locally to inspect the results or run python -I reference-evaluation/verify.py to verify the result files. To repeat the two full assembly scans, follow reference-evaluation/README.md. The raw assemblies are not bundled. Regenerating the benchmark requires two public UCSC downloads or the same files already available, plus Python with NumPy and Node.js.

## Research supplement on scoring fragments

Read score-optimal/README.md for the updated window and entry counts. The selector and its four compressed tables work without external packages. From the archive root run the following.

    python -I score-optimal/picker.py
    python -I score-optimal/test_picker.py

To replay all four counts, first generate selected29.bin using the length-29 instructions below. Then run the following from a writable copy of the archive root.

    node score-optimal/replay.mjs
    python -I score-optimal/test_picker.py --compare

This supplement extends the families in the paper and distinguishes windows from newly selected positions. The PDF records the earlier, more restricted calculations.

## Length 29 (Section 13)

The last Python command checks every binary transition and the exact DNA multiplicities. See evidence-14-15/README.md for the reduction. For the alternative choices and two uniform-source counts use a writable copy, with 512 MiB available for generated files and extra room for the programs. The first three supplementary checks use Node.js. The last comparison uses Python with NumPy.

    cd length-29
    node verify29.mjs
    node runs29.mjs selected29.bin alternate29.bin
    node again29.mjs
    python -I compare.py
    cd ..

See length-29/README.md and length-29/checks.txt for the scope and replay output.

## Length 27 (Sections 11 and 12)

The command for evidence-13-14 verifies the four-letter case (13,14) by a finite partition of the inputs. Read the proof in evidence-13-14/README.md to review coverage. The Python checker embeds both required tables. The 28 exceptions described in extensions/TwentyEight.md belong to an earlier rule.

For a separate two-symbol result, see extensions/Composite.md. The optional Node.js checks below cover the binary option table, the four-letter rule on selected inputs and the restricted ternary test, respectively. Run them from the archive root. See length-27/README.md for their scope and the optional SAT search. The search and table generation are unnecessary for verification.

    node extensions/check_flex27.mjs
    node length-27/check27c.mjs
    node length-27/isolated27.mjs

The additional log files are extensions/checks.txt and the logs in length-27/. The earlier replication-log.txt covers the first release. The searches in the historical downloads may require additional dependencies.

## Fixed public snapshots

* counterexample-16-1 https://github.com/bjquinn/left-to-solve-biology/tree/35fbcea2df232e981750e2eef93984af98b49af1/evidence/minimizer-density-lower-bound-dna/bjquinn-2
* evidence-3-16 https://github.com/bjquinn/left-to-solve-biology/tree/968c4fb45f4edbed3f21ae409ba30a639e0031a0/evidence/minimizer-density-lower-bound-dna/bjquinn-3
* evidence-10-11 https://github.com/bjquinn/left-to-solve-biology/tree/e0685d5e7f6b0992f1c53ce09c0678b4986bb88a/evidence/minimizer-density-lower-bound-dna/bjquinn-4
* evidence-12-13 https://github.com/bjquinn/left-to-solve-biology/tree/3ddc8a50d68bd67ca727df75a6adacc54ce485de/evidence/minimizer-density-lower-bound-dna/bjquinn-5
* evidence-13-14 https://github.com/bjquinn/left-to-solve-biology/tree/e2e5f69792ec83087f258fd8bc23ad96d5872126/evidence/minimizer-density-lower-bound-dna/bjquinn-6
* evidence-14-15 https://github.com/bjquinn/left-to-solve-biology/tree/d3a6c75e963fe16ed8178b89dc902e49e8334e65/evidence/minimizer-density-lower-bound-dna/bjquinn-7
* evidence-15-16 https://github.com/bjquinn/left-to-solve-biology/tree/9cd97bf5ecad5838eeabe361ffec2ee609e02096/evidence/minimizer-density-lower-bound-dna/bjquinn-8

# An exact sampler at (14,15) and alternatives at the same density

Read the [proof and standalone certificate](../evidence-14-15/) first. This directory adds the discovery program, two exact uniform-source calculations, and a check that the two versions of the offset table agree. All work is subject to independent review. The binary mask approach builds on [PR #46](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/46) and [PR #407](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/407).

## Reproduce the result

Use a writable copy of this directory with 512 MiB of free space for two generated tables and extra room for the programs. Run from this directory. The first three commands need only Node.js. The last comparison uses Python 3.12 with NumPy. For the independent Python proof, only Python 3.12 is needed.

    node verify29.mjs
    node runs29.mjs selected29.bin alternate29.bin
    node again29.mjs
    python -I compare.py

The first command expands the ordering and tie rules using direct29.json, large29.json and tie29-relative-prefix.json. Across the binary length-28 masks there are respectively 16,822, 93,238 and 656,320 visits to these three lookups. For every transition the verifier checks the direction of motion, then it compares the total charge count to the bound and checks the final table hash. The two-symbol check has 536,870,912 edges and 55,538,372 charges. The second and third commands reproduce the counts below.

The Python certificate in the sibling directory uses a compressed table with its first letter at bit zero. JavaScript has the first letter at bit 27. The comparison script reverses all 28 bits, then tests all 268,435,456 entries for equality. See checks.txt for local results. No data generated at replay time are needed for the standalone check.

## Why independent alternatives work

Traverse masks in increasing numerical order, skipping the two constant masks and the two pinned singleton endpoints. Never admit a mask with an already admitted immediate predecessor or successor in the overlap graph. At each remaining mask test offsets from 0 to 13 and keep the first alternative that preserves the two incident forward inequalities and their total charge for **both** possible closing bits. In detail, with original offset x, alternative y and preceding and following offsets a,c, require a <= y+1, y <= c+1 and

    [a != x+1] + [x != c+1] = [a != y+1] + [y != c+1].

Square brackets indicate a true or false comparison valued at one or zero. The same bit closes both ends of a 28-letter mask on a circle of length 29. Exhaustively check the conditions again after the choices are fixed. There are 18,776,409 accepted masks, representing **4,913,547,064,593,932** actual DNA words when counted by their minima. This is a lower bound on the number of freely assignable words. No optimality of the greedy selection of masks is claimed.

Every nonconstant binary circle has period 29, and two different rotations cannot have the same 28-bit prefix. Indeed the fixed weight determines the missing bit. No accepted masks are adjacent, so a choice never changes the neighbors used in another check. Thus the local cost identities add, preserving three charges per nonconstant circle for any combination of the choices. When a unique smallest letter is hidden, both incident edges stay charged by the pinned endpoints for any replacement. Constant DNA circles have a fixed offset. Independent decisions can therefore be made even for distinct DNA words sharing a mask. Use the same decision each time the same actual word appears.

## Avoiding a run of five or more identical letters

Call a selected 15-mer flagged if it contains five consecutive identical letters. For each actual 28-letter word use the alternate offset precisely when that changes a flagged sample to an unflagged one. The primary calculation factors the counts over runs of one-bits in the mask. Each such run can use b larger symbols independently of other runs. Zero-bits all use the minimum. A run-length recurrence counts assignments that avoid a forbidden block of five within the sample. To count the gain, subtract the number clean in both samples from the number clean in the alternative. For the joint calculation, a five-letter block is forbidden only if entirely inside at least one sample. This matters when the two samples overlap by fewer than four letters.

The second program uses a state machine scanning the entire window for joint counts. It remembers the length of the last run, capped at four, and checks which endpoints belong to forbidden blocks. Each count stays within the exact integer range of JavaScript numbers. The total number of words and the count of independently selectable words use BigInt.

| Quantity | Count |
|---|---:|
| All length-28 DNA windows | 72,057,594,037,927,936 |
| Flagged under the original rule | 2,797,902,454,524,144 |
| Flagged after the change | 2,651,574,430,650,480 |
| Windows improved | 146,328,023,873,664 |
| Distinct masks with an improvement | 5,016,558 |

This gives a **5.23% relative reduction** in flagged windows under the uniform model at unchanged sampling density. Different windows can choose the same genomic site. This calculation provides no speed, memory, accuracy or real-genome measurement.

## Optional discovery code

In separate scratch copies, use Python with python-sat installed. Run `python search29.py`, `python large29.py` and `python tie_wider.py 14 exact relative` for the three table searches. The scripts are exploratory and overwrite files. Different solver builds may produce other solutions or time out. The last search tests a stronger condition at the end that is unnecessary. The supplied tables are the witnesses. Do not mix search outputs with the verified tables. The hashes in the checks refer to the supplied witnesses.

The method in verify29.mjs splits at minimum letters and compares the lengths of the resulting tokens, then their preceding tokens. It extends the lookback for two- and three-letter tokens and uses special choices in ties. The search is a way to build the table. The correctness proof is the much simpler finite mask test in the sibling directory. OpenAI Codex (GPT-6) contributed to the research and writing.

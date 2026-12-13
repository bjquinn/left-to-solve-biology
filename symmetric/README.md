# The cost of reverse-complement symmetry at odd lengths

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026 · [Eight-page research paper](Reverse-Complements.pdf)**

Suppose a DNA index marks some words of length three. If it marks AAC, it must also mark GTT, the word read on the other strand. Which sets guarantee that no sufficiently long string can avoid every mark?

**The smallest such set has 30 of the 64 triples.** We give a formula for every finite alphabet with complementary pairs. On DNA the best possible guarantee with 30 marks is a hit in every 11-letter string. Every smaller collection misses arbitrarily long strings. The [paper](Reverse-Complements.pdf) gives the proof.

## DNA at every window width

| Starts per window | Letters in a window | Minimum number of triples, counting both orientations |
|---:|---:|---:|
| 1 | 3 | 64 |
| 2 | 4 | 52 |
| 3 or 4 | 5 or 6 | 38 |
| 5 or 6 | 7 or 8 | 34 |
| 7 or 8 | 9 or 10 | 32 |
| 9 or more | 11 or more | 30 |

To use the [listed sets](width.txt), take the third field on the requested row as a hexadecimal integer. Use row 9 for any larger width. Map A,T,C,G to 0,1,2,3 in that order. For digits a,b,c, read bit $16a+4b+c$, counting from zero at the least significant bit. A one means the triple is marked. For example, the last set can be tested in Python as follows.

~~~python
def marked(triple):
    a, b, c = ("ATCG".index(x) for x in triple)
    return bool((0xcfff444440774055 >> (16*a + 4*b + c)) & 1)
~~~

## What changes at larger odd lengths?

A decycling set of $n$-letter words hits every sufficiently long string. Without symmetry the minimum $N(q,n)$ counts rotation classes, also called necklaces. For a fixed-point-free complement on $q=2h$ letters and every odd $n\ge3$ we obtain the lower bound

$$
\tau_{\mathrm{RC}}(q,n)\ \ge\
N(q,n)+\sum_{\substack{g\mid n\\g<n}}
 q^{(g-1)/2}h\left(\varphi(n/g)+h-1\right).
$$

Here $\varphi$ is Euler’s totient. For DNA words of length 17 the extra term is **34**. For length 27 it is **1,630**. The bound at three is exact. We also obtain exact binary minima of 12 and 28 at lengths five and seven. The general odd-length minimum is open here.

If a specific waiting limit is imposed, a different argument on page 7 applies. For example, our earlier [directed hitting set](../hitting-17/) achieves 2,021,161,084 flags with a hit in every 32-letter string. Treating both orientations equally requires at least **2,021,161,088** at this waiting limit. The two lower bounds use different conditions. They cannot simply be added.

These results address the question in [Marçais, Elder and Kingsford, Section 6](https://doi.org/10.1093/bioinformatics/btae629). We use [Babanskyy’s parity theorem](https://hexagonmath.org/2611.00240v1) as the starting point, specifically the argument using paths between fixed states. That preprint gives an odd-length extra term of at least $q$. Here we count the two-fixed-state classes and add obstructions using two distinct complementary pairs. The prescribed-window question relates to [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736).

## Reproduce

Run these from this directory. The Python checks require only Python 3.12 with assertions enabled.

    python -I -B odd.py
    python -I -B width.py
    node direct.mjs

* [odd.py](odd.py) checks the general constructions on finite ranges, verifies both binary certificates and prints the counts in [odd.txt](odd.txt). The proof for arbitrary sizes is in the paper.
* [width.py](width.py) minimizes the exact rank formula for DNA triples after separating two pairs of variables. Its [output](width.txt) includes a set and the ranks for each width.
* [direct.mjs](direct.mjs) separately enumerates all $17^6=24{,}137{,}569$ rank assignments. It counts one representative of every reverse-complement pair, recomputes the minima and verifies the nine sets by counting walks. It needs Node.js with no additional packages. See [direct.txt](direct.txt).

[paper.py](paper.py) builds the PDF. It takes a DejaVu font directory and an optional output path as arguments. It uses ReportLab 4.4.9 and the regular and bold versions of DejaVu Sans and Serif. The mathematical checks do not need ReportLab.

This is a separate working paper with local checks. No peer review, priority, submission to a journal or practical performance claim is implied. OpenAI Codex assisted with the proofs, search, checks and writing. These results concern symmetric sets of words. The unrestricted four-letter forward optimum from [the original paper](../Forward-Sampling.pdf) remains open.

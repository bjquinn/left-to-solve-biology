# When does a change to a tied rule help?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 13 December 2026**

Take a string of four possible symbols. A rule chooses one of the sixteen positions in each window. When the window advances, the chosen position may remain fixed or move right. We minimize the probability of moving right.

The [reference rule](../binary-optimum/) has many alternatives with the same score on uniform independent input. Here we optimize over the following family. For each concrete word of length 16, allow its reference choice and any replacement that alone is forward and preserves the uniform score. Require the combined rule to be forward on **all** words, even words of probability zero. The [classification of choices](Switches.md) describes this family.

* For **independent, identically distributed symbols** the reference rule minimizes the expected move rate within the family, even if some symbols are rare or absent.
* When a symbol **repeats with probability p** and otherwise changes to one of the other three uniformly, just nine table entries matter for choosing an optimum. One set of eight changes helps below $p=1/4$. A different single change helps above it. Both improvements are strict for $0<p<1$ away from the threshold.
* For **any stationary source**, the optimum in this family can be found by solving separate problems involving at most eight words each.

The order of the four symbols is fixed throughout. The previous [independent-input result](../weighted-16/) considers a different family and also optimizes the order. These results leave the unrestricted uniform gap of 788 moves open.

The [extension to unequal frequencies and mixtures](Refresh.md) gives an example where counting adjacent repeats detects a difference that all letter counts and the positions of two chosen letters miss.

## Cost of changing one word

Use the smallest symbol of each word as its minimum. Encode each occurrence of the minimum by zero and each larger symbol by one, with the leftmost bit most significant. For the resulting mask $u$ the reference offset is $T[u]$. Offsets start at zero. A shift from offset $a$ to $d$ requires $a\le 1+d$ and costs $[a\le d]$.

Let $U$ be a changeable nonconstant word with old offset $a$ and new offset $x$. Write $L$ and $R$ for the symbols immediately before and after the window. Relative to the minimum of $U$, group 0 contains the minimum and group 1 all larger symbols. A smaller outside symbol forces a move independently of this change. Removing an end of $U$ leaves at least one minimum, by the classification.

For $g=0,1$, prepend bit $g$ to the first fifteen bits of $u$ to get a predecessor mask. Let $l_g$ be its reference offset. Similarly, append $g$ to the last fifteen bits for successor offset $r_g$. Define

$$d_g=[l_g\le x]-[l_g\le a].$$

For each of the 6,226 nonconstant masks that admit a change, the finite check gives

$$[x\le r_g]-[a\le r_g]=-d_g.$$

In a stationary source, incoming and outgoing shifts have the same distribution when shifted one time step. Thus the expected cost difference from changing this one word is

$$c(U)=\sum_{g=0}^1 d_g\bigl(\Pr(L\in g,U)-\Pr(U,R\in g)\bigr).$$

Here the letter $U$ inside a probability means that the window equals that particular word. No conditioning on a zero-probability word is necessary.

For a constant word below the greatest symbol the change from 4 to 0 removes one charge on a larger incoming symbol and adds one on a larger outgoing symbol. The constant self-loop stays charged. This gives the same formula with $d_0=0$ and $d_1=-1$. Every choice on the greatest constant has identical cost.

## Combining changes

Only shifts where both endpoint decisions change can require a correction to the sum of the individual costs. From the [interaction calculation](Switches.md), the components are disjoint and have just three forms.

1. For an isolated decision, choose the cheaper option.
2. In each complete bipartite component, changes on opposite sides cannot coexist. Add up the negative costs on each side and take all negative choices on the side with the smaller sum. Each side has at most four words.
3. In the remaining two-word components, let $s,t$ be the individual costs and $q$ the probability of that particular 17-symbol shift. The four possible costs are $0,s,t,s+t+q$. Choose a minimum.

These comparisons are exact because the shift cost depends only on its endpoints. In particular, for independent identically distributed input, left and right factors agree for every word. All individual costs vanish and the corrections are nonnegative. This proves the first claim.

## The symmetric repeat model

Start uniformly and use the same transition law at each step, independently of earlier history given the current symbol. The probability of a repeat is $p$, and that of each specific change is $h=(1-p)/3$. The transition matrix is symmetric, so the reversed chain obeys the same law.

Given a word of positive probability, the preceding symbol depends only on the first symbol, and the following one depends only on the last. In a group of size $m$, the probability is $mh$ plus $p-h$ if the corresponding end symbol belongs to the group. Writing $f$ and $e$ for the first and last mask bits gives

$$c(U)=\Pr(U)(p-h)(d_f-d_e).$$

This equality also holds when the word has probability zero. Constants have zero cost. Checking the nonconstant choices gives exactly the following nonzero coefficients.

| Mask (decimal) | Old offset | New offset | $d_f-d_e$ |
|---:|---:|---:|---:|
| 23 | 2 | 0 | +1 |
| 31 | 6 | 0 | +1 |
| 191 | 5 | 0 | +1 |
| 343 | 5 | 0 | +1 |
| 351 | 4 | 0 | +1 |
| 1367 | 2 | 0 | +1 |
| 4095 | 3 | 0 | +1 |
| 5461 | 1 | 0 | +1 |
| 5463 | 0 | 12 | −1 |

Below one quarter, change all words with masks in the first eight rows. Above one quarter, change all words in the last row. At equality keep the original. Within either chosen set, no two masks can be consecutive, so all negative costs can be taken together, with no correction. This attains the lower bound given by the sum of all negative individual costs. Every listed word has positive probability for $0<p<1$.

## Size of the improvement

Every listed mask starts with zero and ends with one. Suppose it has $k$ ones in $j$ runs. Fix a minimum with $b$ larger symbols. The probability of this mask with this minimum is

$$\frac14 p^{16-k-j}(bh)^j h^{j-1}\bigl(p+(b-1)h\bigr)^{k-j}.$$

The first symbol fixes the minimum. There are $16-k-j$ repeated zeros, $j$ entries to a run of ones, $j-1$ returns to zero and $k-j$ steps within runs of ones. Sum over $b=1,2,3$ and all selected masks, then multiply by $|p-h|$ for the expected reduction. The improvement vanishes at both endpoints and at $1/4$.

| Repeat probability | Original move rate | Revised rate | Fewer moves per million shifts |
|---:|---:|---:|---:|
| 0.10 | 0.118734092227 | 0.118733002839 | 1.08939 |
| 0.20 | 0.117965188087 | 0.117961549857 | 3.63823 |
| 0.25 | 0.117647105246 | 0.117647105246 | 0 |
| 0.40 | 0.117245800461 | 0.117245720219 | 0.08024 |
| 0.50 | 0.117902002659 | 0.117901971940 | 0.03072 |

These are small changes in a probability model. No real-data or runtime improvement has been established.

## Exact checks

[Python](repeat.py) finds the masks, checks the signs and compares the formula with the change in total move probability, coefficient by coefficient in $p^i h^{16-i}/4$. It counts runs of bits in 17-symbol shifts. If an end is the unique minimum, a move is forced and the unused all-ones table entry cannot affect the result.

[JavaScript](repeat.mjs) counts prefixes by their last concrete symbol and number of repeats. It compares the two sets of coefficients with the values found in Python and checks the total at each repeat count against $4\binom{16}{i}3^{16-i}$. Both original and changed tables give 2,021,161,878 charged shifts under uniform counting.

    python -I -B repeat.py
    node repeat.mjs

[Recorded output](checks.txt) · [Letter-count supplement](README.md). Both checks and this note were developed with extensive OpenAI Codex assistance. Independent review is pending.

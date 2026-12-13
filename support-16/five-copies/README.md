# A second test confined to five through thirteen copies

This is an alternative to the [main screening test](../README.md). It has the same conclusion and a separate certificate. It only asks questions on windows with **five through thirteen copies** of the chosen reference letter. Other windows need only obey forwardness.

For DNA, one reference letter per exact support gives **25,362,577 distinct windows** in all, about 0.59052% of the 4,294,967,296 possible inputs. There are 1,914,222 per three-letter support and 17,705,689 on the four-letter support. These windows need not be a subset of the first test. A rule that beats the table must escape both tests. Either test alone is sufficient to exclude an improvement if all five supports have a passing choice of anchor.

## Why the argument still works

Use the proof in [the main note](../README.md), with the following changes.

* Keep only circles with **three through twelve** ones. We are proving a lower bound. Discarding the other circles' nonnegative excess is safe. The weighted flags, caps and all small-circle comparisons are unchanged.
* For seven through twelve ones take the same prescribed list of fillings, each non-anchor letter occurring at least twice. On the assumption of less than the target excess, some filling in the list must cost two on every one of these circles, chosen separately per circle.
* A binary window with twelve ones enters only through a circle with twelve ones. The hypothetical circle with thirteen ones is absent from the certificate. Use the chosen filling's offset without any comparison to another circle. The shared high masks can therefore have only seven through eleven ones. Together with the three through six ones for small masks, this is exactly the stated range of possible anchor counts.
* This system has 9,263,290 clauses. The checker retains 492,489. The comparison list now contains 16,713 high masks with active threshold literals on both sides. The Python and JavaScript counts agree. The proof uses the same 89-unit contradiction and the same filling counts, checked by the [shared counting program](../counts.py).

## Replay

From this directory, with assertions enabled, run the following. The Python programs use only the standard library. The obstruction check can take several minutes. Node.js is only needed for the last cross-check.

    python -I ../counts.py
    python -I obstruction.py
    python -I crosscheck.py
    python -I screen.py
    python -I demo.py
    node audit.mjs

The [local checks](checks.txt) have not received external sign-off. The scope, use of OpenAI Codex (GPT-6) and attribution are the same as in the main note.

# What can a sampler gain from the letters themselves?

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · Research supplement · 13 December 2026**

[Proof and algorithm](Proof.md) · [Exact calculation](scan.py) · [Independent counting method](check.py) · [Previous result](../ordered-31/)

Imagine a window sliding along a string. At every step a rule chooses one of the fragments in the window. It can keep the same starting position or move forward. A move costs one, however far it goes. Our question is how rarely the rule can move when the same letter often repeats.

A **run** is a maximal block of one letter. Our rule reads up to four runs. The first three run labels give one decision, and the last three give another when there is a fourth run. It combines the decisions using the positions where the letters change. It needs just a few integers and a small fixed classification of triples.

## What we can prove

Start with a uniform random letter. Each new letter repeats the last with probability $p$, otherwise it is uniform among the other letters. A window offers $w$ overlapping fragments of length $w+1$. The bounds apply to every deterministic forward rule on that window, including rules using a different offset for every possible string.

* **Two letters, every width.** We determine the optimum through third order as $p$ approaches 1. This means that our rule and the best possible rule differ by at most a constant times $(1-p)^4$ for fixed width. The [earlier result](../optimal-31/Repeated.md) controlled the difference through second order.
* **Four letters, width 15.** At $p=0.995$ our expected rate is within **2.62 moves per million shifts** of the unrestricted optimum. At $p=0.999$ the gap is below **0.017 per million**. These are upper bounds on the possible improvement. The exact optimum remains open.
* **Four letters, every width.** We optimize how our two choices are assigned to the 36 possible triples of run labels for the third-order term. An exact maximum-cut check covers all assignments up to swapping the colors. This optimality statement concerns the stated family of rules.

## Width 15 on four letters

Here the window is 30 letters long. Each move decision depends on the two overlapping windows of a 31-letter string. Smaller probabilities are better.

| Repeat probability | [Uniform-optimal table](../optimal-31/) | [First descent](../ordered-31/) | New rule | Lower bound for all rules from Section 5 |
|---:|---:|---:|---:|---:|
| 25% | 0.096774194 | 0.375000159 | 0.744791658 | — |
| 95% | 0.286544487 | 0.281092846 | 0.282931241 | — |
| 99% | 0.761919166 | 0.758205169 | 0.758205016 | — |
| 99.5% | 0.872163549 | 0.870009117 | 0.870008627 | 0.870006016 |
| 99.9% | 0.972901295 | 0.972415962 | 0.972415955 | 0.972415938 |

The new rule beats the first descent scan above approximately **98.978%** repeats until both tie at 100%. For uniform independent letters the earlier exact table is far better. Constant windows explain why all rates approach one in the last regime. When every letter is the same, the offset stays the same while the window slides.

The model makes the change locations independent. It does not describe all correlations in real sequences. These comparisons predict expected moves under the model. No saving in wall time or index size on real data has been demonstrated.

## Checks

From the repository root use Python 3.12 with the standard library.

    python -I -B three-runs/scan.py
    python -I -B three-runs/check.py

[scan.py](scan.py) groups inputs by their first four changes, then counts all continuations. It also uses the [earlier histogram](../optimal-31/markov.txt) for the table comparison. To regenerate that histogram, run the [original program](../optimal-31/markov.py). The [printed values](scan.txt) use rational calculations, with decimal rates rounded to 12 places. A displayed gap of zero at this precision can be a small positive number.

[check.py](check.py) counts positions in each of the two windows as it reads the change indicators. It reconstructs the choices from the absolute positions on a path, tests 1,119,019 assignments of change positions and modes and directly checks 653,564 small strings. It also verifies the maximum cut. See the [replay log](check.txt) for the integer counts, including all $4^{31}$ inputs at width 15.

This extends the mathematical model of the [previous supplement](../ordered-31/) and uses the forwardness condition of [Kille et al.](https://doi.org/10.1093/bioinformatics/btae736). The uniform-input Left to Solve evidence has its own review process. This supplement is separate. OpenAI Codex (gpt-6.3-astra) developed the arguments, programs and text for this study. No independent review or priority is claimed for these results.

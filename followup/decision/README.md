# Where should 100 review slots go?

**Musa Emin Ozdem** · ScienceToStartup · 30 December 2026

A reviewer can inspect 100 of 1,577 final flags. A useful inspection here finds a question that still needed a first answer under the stopping rule **and** ended in a wrong unanimous vote. The published tables give subject totals but leave the overlap unknown. Assume equal costs, no closure log and uniform draws without replacement within each subject.

Allocating every slot to Law gives the highest minimum expected count. Yet a random draw from all flags can beat it. A different allocation gives up some of that minimum to beat the random draw on every overlap allowed by the selected margins.

| Primary ensemble, 100 slots | Expected useful inspections | Smallest expected gain over a pooled draw |
|---|---:|---:|
| Draw from all flags | 18.45–30.44 | 0 |
| Rank subjects by wrong votes among flags | 13.37–46.08 | −14.33 |
| Maximize the minimum count, all Law | **29.10–32.38** | −0.32 |
| Maximize the minimum gain, fixed quotas | 24.26–33.28 | **+1.81** |
| Maximize the minimum gain, randomized quotas | 24.01–33.31 | **+2.01** |

The fixed quotas are **59 Law, 14 Engineering, 12 Psychology, 9 Chemistry and 6 Physics**. For randomized quotas, start with each subject’s proportional share of 100 slots. Shift the expected slots for Health and Economics to Law. Round the cumulative quotas down after adding the same uniform random offset in [0, 1). Take successive differences. Every draw uses exactly 100 slots.

The comparison uses the **same table** for both policies. For example, Law can have 142 useful flags while all other subjects together have 322. Then all Law yields 100 × 142 / 488 = 29.10 in expectation, against 100 × 464 / 1,577 = 29.42 for a pooled draw. These are bounds on averages over draws. A single draw can fall outside them.

## What the margins identify

Use [Wang et al., Tables 1 and 3](https://aclanthology.org/2026.emnlp-main.830.pdf) at α = .05. Assume the same calibrated histories under adaptive stopping and silent continuation. In each subject let F be flags, W and C wrong and correct flags, and U unresolved cases. Let A count places for unresolved cases outside the flags. Where the final set cannot be empty, only cases without consensus qualify. Otherwise use every unflagged case. The [derivation and rounding exceptions](../../docs/methods.md) matter.

The target count lies between `max(0, U − A − C)` and `min(U, W)`. Fill outside places and correct flags first to attain the lower endpoint, or wrong flags first for the upper. Each subject can attain either independently under these constraints. [Allocations and adverse counts](allocations.csv) give witnesses for each comparison. Lottery slots are expectations.

With x expected slots, each target is drawn with probability x/F. Subtract the pooled probability p. Multiply the difference by the lower target count when nonnegative and by the upper count otherwise. Sum across subjects. This worst gain has decreasing marginal returns. Taking the highest remaining marginal return maximizes it. Fixed quotas use whole slots. The lottery can split a slot in expectation at x = pF.

**When does the advantage disappear?** In the separate five-round ensemble (Tables 15 and 17), the best lottery’s minimum expected gain rounds to 0.99 at 100 slots. Drop the nonempty-set restriction and the guarantee falls to zero. Every subject’s feasible target-rate interval then contains 20%. A mixture of admissible integer endpoint tables can give every subject that mean rate. Every quota plan then ties the pool on average across the mixture, ruling out strict gains on every table. No single table needs exactly 20% in every subject. [Five budgets and both constraint sets](budgets.csv)

These are retrospective bounds using aggregate benchmark labels. They do not establish correction rates, actual deliveries or a safe routing rule for new work. With closure logs, filter directly for open cases first. No subject coverage or fairness constraint was imposed.

## Check and cite

Run `python3 -B followup/decision/check.py` offline from the repository root with Python 3.11 and its standard library. The [check](check.py) rebuilds [both tables](quotas.py), recovers counts from the pinned rates, enumerates endpoint combinations, verifies fixed optima by dynamic programming and checks every lottery offset against its expected quotas. A separate upper bound certifies the lottery optima.

Cite Musa Emin Ozdem (2026), *Where should 100 review slots go?*, exploratory supplement to [Who Is Still Waiting?](https://doi.org/10.5281/zenodo.25777504), and [Wang et al.](https://doi.org/10.18653/2026.emnlp-main.830). OpenAI Codex agents developed, ran and checked the analysis and drafted this note for Musa Emin Ozdem. No independent human review is claimed.

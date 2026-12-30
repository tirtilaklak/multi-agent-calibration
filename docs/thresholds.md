# Two more wrong answers on the list. Which two?

**Musa Emin Ozdem** · 30 December 2026 · Supplement to [Who Is Still Waiting?](https://doi.org/10.5281/zenodo.25777504)

A manager changes the rule for sending an answer to review. The old list contains 465 wrong agreements. The new one contains 467. It would be tempting to ask who picked up the two extra cases.

In fact **39 wrong agreements enter and 37 leave**. The difference matters to anyone with work already assigned. Across right and wrong agreements, 500 assignments change status even though the list grows by 230.

## When the total reveals every change in count

I used [Wang et al., Appendix J and Table 13](https://aclanthology.org/2026.emnlp-main.830.pdf#page=19) and the subject denominators in [Table 3](https://aclanthology.org/2026.emnlp-main.830.pdf#page=8). The comparison covers the 4,020 unanimous agreements at round 3 in the primary ensemble. The remaining 138 questions are outside this calculation. Wrong and correct refer to the final agreement. No human was assigned a case in this analysis.

Both rules look at the largest probability in the same ten-option vector. The fixed rule refers a case when that value is below .95. The tuned Top-1 rule uses a threshold selected for each subject and round. Both act on equality. Within a subject, increasing the threshold can only add referrals. Decreasing it can only remove them. Tied scores stay together. This identifies the count moving each way without revealing the names.

| From fixed .95 to tuned Top-1 | Wrong | Correct | Enter | Leave |
|---|---:|---:|---:|---:|
| Engineering | +5 | +68 | 73 | 0 |
| Law | +17 | +76 | 93 | 0 |
| Chemistry | −7 | −23 | 0 | 30 |
| Physics | −16 | −37 | 0 | 53 |
| Math | −14 | −38 | 0 | 52 |
| Economics | +7 | +43 | 50 | 0 |
| Health | +9 | +111 | 120 | 0 |
| Psychology | +1 | +28 | 29 | 0 |
| **All** | **+2** | **+228** | **365** | **135** |

Of the 1,386 cases on the old list, 1,251 stay. Add 365 to those to get the new 1,616. The 135 that leave include 37 wrong and 98 correct agreements. The same 2,269 cases stay off both lists. These overlaps follow from nested thresholds on common scores. They would require new evidence if the two policies elicited different scores or broke ties differently.

## What a second option tells us

The [report, Table 2](https://sciencetostartup.com/research/multi-agent-calibration/paper.pdf#page=6), compares fixed .95 with a **different** alternative. The set rule flags a case when at least two options clear the conformal cutoff. The report gives the minimum number that must change, 325. The optional `changed_max` column in [policies.csv](../results/policies.csv) uses only counts. Its sum of 1,583 is an outer ceiling. The rule itself removes some of those possibilities.

Let the second largest probability be *s*. A flag requires *s* ≥ 1 − *q*, using the quantile in [Table 1](https://aclanthology.org/2026.emnlp-main.830.pdf#page=7) at α = .05. Allow .0005 on either side of the printed quantile.

- In Engineering and Law, the option cutoff is at most .0055. If the largest mass falls below .95, the other nine share more than .05. At least one has more than .05/9, so every fixed referral is flagged. The lists gain exactly 62 and 86 cases respectively.
- In Math, retaining two options gives the second at least .2595. The first then has at most .7405. Every flag is a fixed referral. Exactly 17 wrong and 36 correct agreements leave. The count-only ceilings for those two movements were 25 and 44.
- In the other five subjects these implications do not settle the overlap. For an option cutoff between .05/9 and .05, take a maximum of .95 or just below it. Spreading the remainder evenly across nine options can keep the second below the cutoff. Putting the remainder on one other option raises it above the cutoff. All four binary pairings can occur under these simple score constraints.

| Subject | Fewest changes | Count ceiling | Ceiling with scores |
|---|---:|---:|---:|
| Engineering | 62 | 274 | 62 |
| Law | 86 | 122 | 86 |
| Chemistry | 44 | 170 | 170 |
| Physics | 10 | 140 | 140 |
| Math | 53 | 69 | 53 |
| Economics | 8 | 232 | 232 |
| Health | 57 | 279 | 279 |
| Psychology | 5 | 297 | 297 |
| **All** | **325** | **1,583** | **1,319** |

For lists of sizes *x* and *y* among *n* agreements of one subject and grade, the number of changes equals *x* + *y* minus twice their overlap. The count ceiling uses the smallest possible overlap, max(0, *x* + *y* − *n*). Where one list contains the other, the overlap is the size of the smaller list. Each extra shared case removes two changes. With a net addition of 191 only odd totals are possible. The 1,319 ceiling uses this pair of rules alone. Other information about realized debates may narrow it further.

The 500 changes in the first comparison cannot tell us whether there were more or fewer changes in the second. Neither comparison tells us which questions had already closed, what the first released answer said, or how often a reviewer would correct it.

## Reproduce this supplement

Run `python3 -B src/thresholds.py` and `python3 -B -m unittest discover -s tests -v` at the repository root. [top1.csv](../data/top1.csv) transcribes the two Top-1 rejection percentages by subject in Table 13. [margins.csv](../data/margins.csv) supplies the other inputs. Each percentage must resolve to a single integer on the relevant denominator. Do not recover the totals from rounded aggregate percentages. [thresholds.csv](../results/thresholds.csv) reports both directions and the count and score ceilings. The tests include equality at .95, a grid of small probability vectors, opposite changes within one subject and a fresh comparison with the saved rows.

This exploratory supplement followed publication of the [version 1.0.0 archive](https://github.com/tirtilaklak/multi-agent-calibration/releases/tag/v1.0.0). The original tables and report are unchanged. Codex agents developed the calculation, drafted this note and independently reconstructed the counts from the source paper. The author’s earlier independent review concerned the report. [License and terms](../LICENSE).

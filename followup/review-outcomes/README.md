# How many mistakes did a second model fix?

**Musa Emin Ozdem · ScienceToStartup · 1 January 2027**

A team can check 100 answers. It can spend every check on questions still waiting for an answer or save 20 for answers released earlier. A second model may fix mistakes in either group. It may also change a correct answer to a wrong one.

On these questions, **each model gave up seven net corrections on pending answers to gain two on earlier answers**. That left five fewer correct answers overall. The result uses the single answer stored for each question in BIG-Bench Hard. When we credited all the choices accepted by the original geometry task, the gap grew to six. We have no human review times for these questions.

## What changed in the 100 checks?

We replayed 1,250 recorded debates under the [original allocation rules](../corrections/). The four lists contained 144 distinct questions. Each model saw the question and one proposed answer. We reused that judgment wherever the question appeared. The open-only list and either reservation shared 80 questions. No answer went to a real user.

| Policy | Wrong proposals in the archive | Sol fixes | Sol new errors | Sol net | Terra fixes | Terra new errors | Terra net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Open flags only | 54 | 23 | 0 | 23 | 25 | 3 | 22 |
| Pool all final flags | 47 | 17 | 0 | 17 | 19 | 3 | 16 |
| Reserve 20 for flagged earlier answers | 48 | 18 | 0 | 18 | 20 | 3 | 17 |
| Reserve 20 for any earlier answer | 48 | 18 | 0 | 18 | 20 | 3 | 17 |

The two reservations shared 97 of 100 questions and gave the same totals here. At equal cost per check, either would tie open-only if fixing an earlier error were worth 3.5 times as much as fixing a pending one. This calculation weights the seven net pending corrections lost against the two earlier ones gained. No one measured how much those corrections were worth.

We also withheld the proposal and asked each model for a fresh answer. On open flags, Sol fixed 28 mistakes and introduced five, for the same net gain of 23. Terra fixed 26 and introduced six, a net gain of 20. A net count can hide a change in who gets a wrong answer. [Scores](results/policy.csv) · [Shared cases and differences](results/comparisons.csv) · [Paired decisions](results/matched.csv)

## Why the answer key changes the decision

Our earlier calculation asked which list exposed the most wrong answers. The [single-letter benchmark](https://github.com/suzgunmirac/BIG-Bench-Hard/blob/9ee07bd481feebf959a6b59d61ea57bdcf30964d/bbh/geometric_shapes.json) and [debate archive](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/tree/9d071ea5a8a898892a74bc4656f21c42357c74ab) agree on all 250 geometry questions. But [Zijie J. Wang’s original BIG-bench task](https://github.com/google/BIG-bench/blob/092b196c1f8f14a54bbc62f24759d43bde46dd3b/bigbench/benchmark_tasks/geometric_shapes/task.json) credits two choices on 50 of them. It accepts either circle or ellipse in 25 cases and either rectangle or trapezoid in 25.

We found this after scoring. We kept the planned calculation and repeated it with the original choice scores for geometry alone. The queues and judgments stayed fixed. The open-only list contained 19 questions with two accepted choices. Twelve archived proposals already had source credit. Both models chose a source-accepted alternative on all 19. This reduced the opening error count by 12 and increased net corrections by seven.

| Policy | Pending errors under original geometry scores | Earlier errors | Sol net | Terra net |
|---|---:|---:|---:|---:|
| Open flags only | 42 | 0 | 30 | 29 |
| Pool all final flags | 31 | 2 | 22 | 21 |
| Either reservation | 33 | 3 | 24 | 23 |

The earlier [2.75 threshold](../corrections/) was specific to counting exposed errors with one accepted letter. With the original choice scores, both reservations expose more errors in **each** group than pooling does. A reservation now ties open-only at a weight of 3 for each earlier **error exposed**, since it trades nine pending errors for three earlier ones. For **net corrections** by either model, the tie is at 4, since it trades eight pending corrections for two earlier ones. [Exposure counts](results/exposures.csv) · [Source matching code](geometry.py)

## What happens as the budget grows?

The secondary run covered all 922 questions the four allocation rules could ever select. Of these, 503 were open flags and 419 were earlier releases. The 328 remaining questions stayed in the original population. We kept the 144 first-run decisions and collected 778 more per model and condition. At 200 checks with the single-letter key, Sol had 41 net corrections on open flags and 40 under either reservation. At 600, open-only had used all 503 eligible cases. Its 68 net corrections trailed the reservations’ 73, but it also used 97 fewer checks.

All eight primary packets passed. One of the 32 additional packets failed the format check. Terra placed square brackets around all 97 codes in review packet 9. We withhold that entire extended review series under the plan. A [separate check](sensitivity.md) removes the brackets and changes no answer. We made no repeat request.

| All 922 eligible questions, archive key | Fixes | New errors | Net |
|---|---:|---:|---:|
| Sol, proposal shown | 90 | 2 | 88 |
| Sol, proposal withheld | 103 | 11 | 92 |
| Terra, proposal withheld | 101 | 14 | 87 |
| Terra, proposal shown, bracket check only | 93 | 7 | 86 |

These are repeated views of one set of answers. The models may have encountered public questions before. Questions shared a context within each packet, so the number of questions overstates the number of independent model runs. Leave-one-task checks without refilling slots kept the main reservation difference negative for both models. They leave unequal denominators. [Task counts](results/tasks.csv) · [Omissions](results/omit.csv) · [Distinct cases](results/union.csv)

## What did people do in two other studies?

[Khan and colleagues](https://proceedings.mlr.press/v235/khan24a.html) assigned an AI consultant a position to defend. In the released Experiment 8, 21 human judges made 477 consultancy decisions on 47 reading questions. They chose the right answer against 155 of 239 wrong positions. They also chose the wrong answer against 19 of 238 right positions. That gives **136 net improvements relative to the assigned positions**. The experiment deliberately assigned a mix of right and wrong positions. It supplies submission timestamps but no start time for each judgment. We cannot derive active review hours from it. [Counts](results/human_consultant.csv)

[Parrish and colleagues](https://aclanthology.org/2022.lnls-1.3/) recorded both decisions and elapsed times. Different workers answered the same reading question with a passage alone or with competing arguments and supporting excerpts. We calculated what would happen if one randomly selected argument-aided answer replaced a randomly selected passage-only answer on each question. No worker saw the other worker’s answer.

Across 1,472 questions, the calculation gave 22.46 fixes and 18.33 new errors per 100 replacements. The unrounded difference was **4.12 net per 100**. Counting time from the passage opening to submission gives 2.50 net replacements per elapsed hour. Counting from the task start gives 1.15. These are hypothetical substitutions of observed answers. Neither study tested our queues, and neither rate estimates how quickly people could correct these model proposals. [Calculations and limitations](methods.md#human-studies) · [Clock comparisons](results/human_replacement.csv)

## Verify the work

Run this offline from this directory with Python 3.11 and the standard library.

~~~sh
python3.11 -IBO verify.py
~~~

The check reconstructs selection and verifies aggregate arithmetic. To reproduce the external human tables or run the same comparison with your own model decisions, see [sources and instructions](methods.md). The original judgments and benchmark text stay out of this release.

OpenAI Codex prepared this follow-up for Musa Emin Ozdem. GPT-6.2 Sol and GPT-6.1 Terra answered the model packets. We analyzed published human data separately. No independent human reviewer checked these 922 cases. [Parent report](https://doi.org/10.5281/zenodo.25777504)

## What if the team picked 100 pending flags at random?

Consider two ways to select 100 of the 503 pending flags. One takes the highest-ranked 100. The other samples uniformly without replacement. Sol made 23 net corrections on the first 100 ranked flags. A uniform draw of 100 from all 503 pending flags would average **13.52** using the same recorded decisions. Reserving 20 places for earlier answers produced 18. That exceeds the random average and falls short of the ranked list on equally weighted net corrections. The replay measures neither review time nor user benefit.

Sol fixed 70 answers and introduced two errors in the 503. The other 431 contribute zero to the net. Multiply 68 by 100/503 for the mean. Counting every possible draw without replacement gives a **10.58%** chance of reaching at least 18 net corrections. This is the probability under the specified draw, conditional on the recorded judgments. It does not estimate how often a new model run would succeed.

Under the separate [bracket interpretation](sensitivity.md), Terra averaged 12.92 over uniform draws, with a 14.32% chance of reaching 17. Its ranked result was 22. The unmodified format rule still excludes Terra’s extended review series. The [policy table](results/policy.csv) supplies all counts. We held the single-letter archive key and model decisions fixed. A different question order or grading key could change them.

Run `python3.11 -IBO decision_check.py` in this folder for the [offline calculation](decision_check.py). This exploratory check uses existing records. OpenAI Codex prepared it for Musa Emin Ozdem with input from GPT-6.2 Sol and GPT-6.1 Terra.

### Reuse check

An explicitly empty set of accepted answers now gives neither choice credit. Omitting the set still selects the archive key. The geometry comparison now reads the option heading on its own line. The earlier archive extractor still checks its pinned source and scans the full prompt for parenthesized letters. A new source with such letters in the question could fail that earlier step. The original geometry check already requires a credited answer, so it cannot pass an empty set to the scorer. The released counts are unchanged.

## What happens when we refill the queue?

Removing a question family can leave different numbers of empty places in the two queues. We removed one family at a time and reranked the remaining cases. Both policies then used 100 checks. One selected the first 100 pending answers. The other selected the first 80 and added 20 earlier answers. We reused Sol’s saved judgments and the original ranking signals.

| Family removed | All pending | Reserve 20 | Difference |
|---|---:|---:|---:|
| None | 23 | 18 | 5 |
| Shuffled objects | 16 | 14 | 2 |
| Logical deduction | 21 | 17 | 4 |
| Geometry | 33 | 27 | 6 |
| Adjective order | 23 | 18 | 5 |
| Translation errors | 22 | 20 | 2 |

All values count net corrections under the archive answer key. The smallest margin falls from five to two. With the original geometry credit it falls from six to one. The [comparison table](Refill.csv) also gives the expected result of a uniform sample of 100 remaining pending answers. The five reduced workloads overlap. The model saw the original packets, so this cannot tell us how it would answer freshly assembled packets.

Run `python3.11 -IBO Check-refill.py` here to check the arithmetic from [48 aggregate rows](Refill-aggregates.csv). A separate [replay](refill.py) takes the four paths below after the [source steps](methods.md). It needs ten local review replies in the format used by review.py. Our individual replies stay private. New replies can give different totals. Terra’s extended review failed the original format rule and is excluded here.

~~~sh
python3.11 -IB refill.py "$work/debates.gz" "$work/shapes.json" "$work/bbh.json" "$work/answers"
~~~

*Exploratory follow-up, 1 January 2027. OpenAI Codex prepared this check for Musa Emin Ozdem after a suggestion from GPT-6.1 Terra. No new human judgments enter the comparison.*

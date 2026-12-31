# Which final flags still need a first answer?

**Musa Emin Ozdem** · ScienceToStartup · 30 December 2026

A team that can inspect 100 questions needs to know which ones still await an answer. In a replay of 8,942 held-out debates, **2,092 of 5,597 final flags concerned earlier releases**. Drawing 100 flags at random would find 29.44 open questions with a wrong final vote on average. Removing earlier releases first raises that expectation to 47.02.

That filter belongs on a queue for first answers. **Of the 2,092 earlier releases, 342 were wrong.** A team auditing earlier mistakes would want to keep them. In one of those 342 cases the final unanimous vote was correct. These are simulated releases on real model histories. No one delivered or reviewed an answer in this experiment.

## What the histories tell us

[Zhang et al.](https://arxiv.org/abs/2610.08901) released [three rounds of Qwen3-4B votes and token entropy](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/tree/9d071ea5a8a898892a74bc4656f21c42357c74ab) for 12,032 [MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) questions. These are different runs on a shared benchmark. [Wang et al.](https://github.com/amazon-science/conformal-multi-agent-deliberation) exclude generated logs from their repository. This replay tests the [counting argument](../../docs/methods.md) with a new rule. It cannot recover the original overlap or evaluate either paper’s scoring method.

If all three agents give the same valid answer and mean token entropy falls strictly below the cutoff, keep just that answer. Otherwise keep every option. The first single answer closes the case. Continue reading the remaining rounds without releasing a second answer. Flag a final unanimous vote if it fails the cutoff.

With separate 5% cutoffs, 4,519 questions remained open. The totals alone put earlier closures among flags between **1,078 and 2,096**. At most 4,519 flags can be open. At least 3,501 must be open because only 1,018 questions lacked a valid unanimous final vote. The histories put 1,014 of those 1,018 in the open queue. That leaves 3,505 open flags, including 1,648 wrong final votes.

## How much the rule matters

Each entry in the last four columns counts open questions with wrong final votes per 100 inspections. Random draws are expectations without replacement. Rankings take the highest final entropy first. The last two columns exclude earlier releases before selecting.

| Cutoff rule | Closed / flags | Random | Ranked | Open random | Open ranked |
|---|---:|---:|---:|---:|---:|
| Separate per round | 2,092 / 5,597 | 29.44 | 43 | 47.02 | 47 |
| One for the full history | 14 / 5,602 | 35.51 | 44 | 35.59 | 44 |
| Divide 5% equally across rounds¹ | 1,392 / 6,947 | 31.80 | 44 | 39.77 | 44 |

| Cutoff rule | First releases | Wrong first releases | Wrong / all questions | Wrong / releases |
|---|---:|---:|---:|---:|
| Separate per round | 4,423 | 822 | 9.19% | 18.58% |
| One for the full history | 2,336 | 475 | 5.31% | 20.33% |
| Divide 5% equally across rounds¹ | 2,369 | 256 | 2.86% | 10.81% |

The 5% setting concerns errors across **all questions**. Applied separately, the three rounds would release 432, 390 and 475 wrong answers in isolation. Taking the first qualifying answer across rounds creates more opportunities to err. One common cutoff released no answers in round 0. It reduced the number of errors but increased their share among releases. No guarantee for a new population follows from this split.

¹ Added after the [local analysis plan](plan.md). Other exploratory checks in [results.csv](results.csv) keep one row per normalized stem, omit questions with any invalid or missing vote, or rotate the calibration quarter. With one row per stem, separate cutoffs put 2,031 earlier releases among 5,411 flags. Rotations overlap and cannot count as independent replications. The 10% comparison was planned.

## Reproduce the replay

Run here with Python 3.11 and its standard library. The first two commands work offline. The third verifies the pinned 31 MB download and reconstructs the entire [derived table](histories.csv) in memory. Supply a local copy of the compressed source as an argument to avoid the download.

```sh
python3 -B check.py
python3 -B replay.py
python3 -B extract.py
```

The CSV uses zero-based source indices. Group questions by case-folded stem with whitespace trimmed and collapsed. The first index in each group identifies it. Divide the first byte of the stem’s SHA-256 digest by 64 and round down to get the fold. Fold 0 supplies 3,090 calibration questions. The other folds supply 8,942 evaluation questions. No group crosses the split among the 11,641 distinct stems. Similar wording can still cross the split.

Each character in `votes` records a unanimous correct vote (C), a unanimous wrong vote (W) or no valid unanimity (`-`). There were 468 missing and six out-of-range votes across 304 questions. All questions remain in the primary comparison. Columns `h0` through `h2` hold mean token entropy by round.

For calibration, assign each question its entropy on a wrong unanimous round and infinity otherwise. Separate cutoffs take the 154th smallest value in each round, using floor((3,090 + 1) × .05). The common cutoff takes the same rank after minimizing over each question’s rounds. The equal split uses rank 51 per round. Test grades never set a cutoff or rank a case. The release rule treats C and W identically.

To check the primary overlap with the original repository tools, run here in a shell with process substitution.

```bash
python3 -B ../check.py --traces <(python3 -B replay.py --traces) --last 2
```

Cite Musa Emin Ozdem (2026), *Which final flags still need a first answer?*, exploratory supplement to [Who Is Still Waiting?](https://doi.org/10.5281/zenodo.25777504). Credit the [SAUCE authors](SAUCE-LICENSE.txt) and [MMLU-Pro authors](https://arxiv.org/abs/2406.01574). The extract omits questions, choices, reference letters and generated responses. The [upstream notices](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/blob/9d071ea5a8a898892a74bc4656f21c42357c74ab/NOTICE.md) identify the underlying rights. OpenAI Codex agents designed and ran this extension and drafted the note for Musa Emin Ozdem. No independent human check is claimed.

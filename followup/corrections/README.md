# Should a reviewer save 20 places for corrections?

**Musa Emin Ozdem** · ScienceToStartup · 30 December 2026

**[Grading update · 1 January 2027](../review-outcomes/)** These tables use the single answer in BIG-Bench Hard. The original geometry task accepts a second option on 50 questions. Crediting both lowers the open-queue count from 54 to 42 at 100 checks. Either reservation then exposes more errors in each group than pooling does. The new comparison also measures what two models corrected.

A reviewer can check 100 questions. Some answers are waiting to go out. Others went out earlier in the simulation. Saving 20 places for that second group exposed three earlier mistakes while leaving nine more wrong proposals unchecked.

We applied the [previous MMLU-Pro thresholds](../history-check/README.md) to 1,250 recorded debates on five BIG-Bench Hard tasks. Each question costs one place. The counts below describe wrong answers a reviewer would see if they inspected every selected case. No one reviewed, delivered or corrected answers in this replay.

| Which questions get the 100 places? | Pending checks | Earlier checks | Wrong pending answers | Wrong earlier answers |
|---|---:|---:|---:|---:|
| Highest-entropy final flags, regardless of earlier release | 78 | 22 | 43 | 4 |
| Open flags only | 100 | 0 | 54 | 0 |
| Reserve 20 for earlier releases with a final flag | 80 | 20 | 45 | 3 |
| Reserve 20 for any earlier release | 80 | 20 | 45 | 3 |

**With one accepted letter at this budget, pooling and open checks can each win.** Suppose a team assigns a constant value to finding an earlier error relative to finding a pending error. Pooling finds four earlier errors at a cost of eleven pending ones. Above a value of 2.75, pooling wins. Below it, open cases win. At 2.75 those two policies tie. Neither reservation wins at any nonnegative weight. This interpretation assumes equal inspection costs and a linear value for each kind of error.

At 200 places, reserving 40 for flagged earlier releases found 77 wrong proposals and six wrong earlier answers. Pooling found 73 and six. The preference changes with capacity. A requirement to inspect some minimum number of earlier answers would change the decision too.

## Does 2.75 hold across tasks?

*Additional analysis from 1 January 2027. OpenAI Codex prepared the calculation and tests for Musa Emin Ozdem.*

Which policy puts the most valuable errors in front of a reviewer? For each policy, add the number of pending errors it exposes to the number of earlier errors it exposes multiplied by their relative value. The largest total wins. Each check costs the same. Finding an error only puts it in front of a reviewer. The archive has no measurements of how often people would fix it or introduce another mistake. A policy that exposes more errors could yield fewer net corrections per hour.

Suppose an earlier mistake counts twice as much as one still in the queue. With 100 checks and all five tasks, checking pending answers alone wins. Leave out adjective order and reserving 20 checks for earlier flagged answers wins. Leave out translation errors and pooling wins instead.

Using the strict parser, round-specific cutoffs and 100 checks, we left out each task in turn. The highest weight at which pending answers alone still win or tie is 3, 9/4, 9/4, 9/5 and 2/3 for omissions 0 through 4 respectively. For example, with task 4 omitted, pending checks alone expose 45 errors. Pooling exposes 43 pending errors and three earlier ones. They tie when each earlier error counts for 2/3 of a pending error. With all tasks and the more permissive answer parser, the threshold is 17/7. These are comparisons of the same archived debates. A team choosing a policy still needs to measure what reviewers actually correct.

The [weight ranges](policy_ranges.csv) cover all 32 combinations of parser, cutoffs, task set and budget in the original results. For each policy we ask when its pending errors plus its weighted earlier errors meet or exceed the other three totals. Both endpoints count. `inf` means there is no upper limit and `never` means the policy cannot tie or beat all three alternatives. This additional calculation followed the planned analysis.

Run `python3.11 -IB policy_ranges.py` and `python3.11 -IB test_ranges.py` from this folder to check the ranges, including ties at the points where the preferred policy changes.

## Which earlier mistakes were visible?

Among the 1,250 questions, the first two rounds produced 419 early releases, 43 wrong. Of those errors, 40 had a final flag. Another 503 final flags concerned open questions. For the early queue we planned to prioritize a release when at least two valid final votes differed from it. **This never happened** under the original answer format. The ranking fell back to the mean token entropy when the answer qualified. The two reservations gave the same counts at 100 places. They differed at 50 and 200.

For pending cases, ranking by final entropy found 54 wrong answers against 24.06 expected from 100 uniformly drawn open flags. With the reservation open to any earlier release, omitting each task in turn cost two to nine pending errors and found one to four earlier mistakes. The [full results](results.csv) include separate uniform expectations using the same queue capacities.

## What travels to a new benchmark?

We kept the earlier [5% rule](../history-check/results.csv) without recalibration. A valid unanimous vote qualifies when its mean token entropy falls strictly below the threshold for that round. The first qualifying answer closes the case. Later votes remain observable. A final flag requires a valid unanimous final vote at or above its threshold. We grade an earlier case on the first release and an open case on its final proposed answer. The rule is our simulation. The source authors supplied the model votes and answer keys.

Using the alternative shared threshold across rounds left just two earlier releases and neither was wrong. The rule allowing any early release therefore spent two places on earlier answers and returned 18 to open cases. It found 46 wrong proposals against 47 from the open queue.

Parsing mattered. Of 11,250 stored answers, 31 were missing and 1,954 more failed the original single-letter rule. Accepting [formatted letters](parsing.md) reduced the latter count to 260. Using separate thresholds again, the open queue found 56 pending errors. Reserving 20 for any earlier release found 43 pending errors and four earlier ones.

The [population table](population.csv) numbers the tasks from 0 through 4 in this order. They cover tracking shuffled objects, logical deduction, geometric shapes, adjective order and translation errors. Each supplies 250 debates. All 1,250 prompts were distinct after normalizing case and whitespace. None matched an exact normalized prompt among the 11,641 distinct MMLU-Pro prompts. The two archives share a model and collection process. Similar questions could recur.

## Reproduce the comparison

Run here with Python 3.11 and the standard library in a checkout of this repository. The first two commands work offline. The third verifies the compressed archive and rebuilds [both readings of the ballots](ballots.csv). The fourth checks prompt overlap using both archives. For local files, give the third command the BBH gzip path and the fourth the BBH and MMLU-Pro gzip paths in that order.

~~~sh
python3.11 -IBO check.py
python3.11 -IBO replay.py
python3.11 -IBO rebuild.py
python3.11 -IBO overlap.py
~~~

The [plan](plan.md) and [local record](record.txt) document what was chosen before scoring. The value comparison and exact prompt check were added after scoring. In the ballot table C and W denote correct and wrong unanimous votes. A dash means no valid unanimity. Columns d0 and d1 count final votes against that round's answer, with −1 for no valid unanimous answer. Columns h0 through h2 give mean token entropy. The selection rules never use correctness. Ties go to the lower source index.

An outside team can [run a masked review](pilot.md) and measure actual fixes, new errors and active minutes. The supplied selection tool works locally without answer keys.

[Zhang and colleagues](https://arxiv.org/abs/2610.08901) released the [SAUCE Qwen3-4B histories](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/tree/9d071ea5a8a898892a74bc4656f21c42357c74ab). Credit the [BIG-Bench Hard authors](https://github.com/suzgunmirac/BIG-Bench-Hard) and [source notices](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/blob/9d071ea5a8a898892a74bc4656f21c42357c74ab/NOTICE.md). The [SAUCE license](../history-check/SAUCE-LICENSE.txt) covers their contributions. The extract includes no question text, answers or reference letters. OpenAI Codex prepared this supplement to [Who Is Still Waiting?](https://doi.org/10.5281/zenodo.25777504) for Musa Emin Ozdem.

*1 January 2027. GPT-6.2 Sol and GPT-6.1 Terra reviewed selected passages and calculations. These automated checks add no independent human observations.*

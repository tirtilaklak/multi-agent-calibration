# Spend 100 checks once

Musa Emin Ozdem · 30 December 2026 Pacific time

We read the earlier MMLU-Pro results and the new archive's description and checksums before writing this local plan. No BBH records were opened for this analysis before saving it. The plan has no external timestamp. It is a prospective choice of how to analyze recorded votes, not a registered field experiment.

Use all 1,250 Debate histories from [SAUCE on BIG-Bench Hard](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/tree/9d071ea5a8a898892a74bc4656f21c42357c74ab) with no tuning. Apply the previous [5% MMLU-Pro cutoffs](../history-check/results.csv), separate by round in the primary analysis and shared across the path as a sensitivity. Keep the first unanimous valid vote whose entropy falls strictly below its cutoff. Observe all remaining rounds silently. A flag requires a valid unanimous final vote at or above the final cutoff.

Treat one inspected question as one slot. A slot can find a wrong proposed first answer on an open flag, or a wrong earlier release, never both. Measure each against the archive key. Do not count a correction, a time saving or an actual prevented error. Compare four policies on the same histories.

1. Rank all final flags by descending final entropy. Check the first 100.
2. Take 100 open flags, ordered the same way.
3. Take 80 open flags and reserve 20 places for earlier releases among the final flags.
4. Take 80 open flags and reserve 20 places for any release before the final round, including those that receive no flag.

In both reserved groups, prioritize cases where at least two valid final votes differ from the first answer, then higher entropy at the first release. Fill unused slots from the other eligible queue if possible. Break ties by increasing source index. Omit final-round releases from the earlier queue. Also compute expected counts with uniform draws for each policy, 50 and 200 total slots at the same fractions, five task-specific population counts, and the effect of dropping one task at a time. Record missing or invalid answers. No benchmark material beyond aggregate statistics and voting indicators will be redistributed.

The main comparison is policy 4 versus policy 2. How many wrong earlier releases would be available for correction per additional wrong proposal left uninspected? Report both counts separately and compare the result with policy 3. Report reversals and failures, including queues too small to fill.

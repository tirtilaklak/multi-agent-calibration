# Analysis plan

Musa Emin Ozdem · 30 December 2026 · Exploratory analysis of an existing release

This local plan precedes downloading and scoring the debate file. It is not a public preregistration. Source selection followed a search of public dataset cards. SAUCE supplies three rounds of three agents with a continuous uncertainty signal and reference answers. Use every MMLU-Pro Debate record at [9d071ea](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/tree/9d071ea5a8a898892a74bc4656f21c42357c74ab). No new model calls.

Group identical normalized question stems by trimming and collapsing whitespace and case-folding. Use the first quarter of SHA-256 space for calibration and the rest for evaluation. Keep every round. Require all three parsed answers to be valid and identical for unanimity. Missing parses prevent unanimity. Report missing or invalid inputs. Use the stored mean token entropy for each round.

Consider a singleton only for unanimous votes with entropy strictly below a cutoff. Otherwise retain all options. For each round, calibrate on the kth smallest entropy of wrong unanimous votes. Use k = floor((n + 1) × .05), where n counts every calibration question. Release none at k = 0 and permit all unanimous votes if fewer than k are wrong. Stop on the first singleton and continue observing silently. Compare with one common cutoff calibrated on each question's minimum entropy over its wrong unanimous rounds. Check sensitivity at .10.

In evaluation, count wrong first releases among all questions and among first releases. Count final unanimous non-singletons by earlier closure and final grade. Also grade the earlier answers separately. Check the realized overlap against the count bounds. At 100 slots compare uniform sampling of final flags, highest final entropy, uniform sampling after excluding closures, and highest final entropy after excluding closures. Use equal inclusion probabilities within ties. Count still-open flags with wrong final votes. Leave slots empty if necessary. Report adverse results too. No review intervention or correction is observed.

# What a second answer changes

1 January 2027 · Local analysis plan for a masked model comparison

The published 100-slot replay measured how many wrong proposals each queue selected. A second reader may fix a mistake or replace a correct answer with a wrong one. We will score both changes against the archived key. The team has seen the original ballots and their published counts. We fixed this local plan before collecting new answers. It has no independent timestamp. These are old benchmark questions, and prior model exposure is possible.

## Assignment

Use [the archived SAUCE BBH debates](https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/tree/9d071ea5a8a898892a74bc4656f21c42357c74ab) and [Musa Emin Ozdem’s original code](https://github.com/tirtilaklak/multi-agent-calibration/tree/6ba62941b30d7a5b14a0726137da88e6edc458e4/followup/corrections). Rebuild the strict single-letter ballots and apply the original round-specific 5% cutoffs. Keep each question’s first unanimous qualifying answer before the last round. On open flags, use the final unanimous answer.

Compare all four policies at 100 slots. The primary contrast is reserving 20 places for any earlier answer minus checking open flags alone. The other choices pool all final flags or reserve 20 checks for earlier answers with a final flag. Keep ties in source order. Score a second budget of 50 with the same judgments and a ten-slot reservation. All its cases belong to the 100-slot union.

Take all 144 distinct selected questions across the five tasks. Shuffle once by a fixed hash of the source index and split the ordered list in half. Keep order and batch membership matched. Assign different opaque codes in each arm. Withhold the answer key, agent identities, queue and selection data. The review arm shows the proposed letter and asks for a final answer. The replacement arm asks for a fresh answer with no proposal. The public questions retain their original names and options. Preserve the wording inside each question.

Give each of GPT-6.2 Sol and GPT-6.1 Terra the four text packets separately in fresh sessions with medium reasoning, Standard service and no tools. One response per packet and model. Stop after eight attempted packets. Record failures and deviations. Preserve raw output locally. No retries to improve performance. A transport failure with no response may be resubmitted and logged. Any extension beyond these 144 questions is a separate analysis.

## Evaluation

Parse one opaque code and one listed option or ? per line. Ignore blank lines, surrounding whitespace and an enclosing Markdown code fence. Record any missing, extra, unparseable, invalid or duplicate answer. Withhold the affected model and arm’s scores if either packet fails validation. No substitution or manual correction of a judgment.

For each model and arm, reuse each response across all queues that selected the question. A changed answer earns +1 for wrong to right or −1 for right to wrong. Give zero for a change between wrong options, no change or abstention. An abstention leaves the original in place. Use the exact archived key without post hoc adjudication. Report gains, harms, abstentions and net for pending and earlier cases, including their total per scheduled 100. Earlier and pending answers carry equal weight in the primary comparison. Report all six pairwise policy differences with shared counts. Compare the same cases across arms and models. Keep models separate. Break down scores by task and show the sensitivity of the primary contrast to removing each task's contribution without refilling slots. Report common-case overlap. The repeated policy views are paired, and the two batches in each arm are too few for reliable inference about new model runs.

Any displayed hourly scenario must specify an assumed clock. Neither batch turnaround nor token generation measures human review time. These results describe a model exercise with fixed questions. No participant performed this study, no answer went to a user and the human field protocol remains separate.

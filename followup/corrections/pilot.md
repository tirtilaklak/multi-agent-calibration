# Would the same allocation help a working reviewer?

This is a proposed offline trial for an outside team with access to a new batch of questions and independent reviewers. No participant has run it here.

## Before grading

Use previously unseen questions with independent reference answers. Work in a sandbox with no delivery to real users. Choose the release rule, answer format, budget, number of batches, stopping rule, assessor procedure and relative importance of a corrected earlier answer before opening the keys. Save those choices, the batch digest and the order files locally. Report departures and exclusions.

Build a local CSV in this order. Assign integer IDs in a fixed order before scoring. Keep the lookup private. A flag is a valid final unanimous answer that fails the cutoff. Set early to 1 if an answer qualified before the final round. These two columns can both equal 1. Supply the final mean token entropy for everyone. Only for early cases, record the entropy at the first qualifying round and how many valid final votes differed from the earlier answer.

Synthetic format example, with no outcomes

~~~csv
index,flag,early,final_entropy,release_entropy,dissent
0,1,0,0.35,,
1,1,1,0.32,0.15,2
2,0,1,0.02,0.04,1
3,0,0,0.11,,
~~~

Run from this folder. Choose a capacity divisible by five. Each command prints the selected IDs for one policy. Keep the four lists private. If a queue runs out, record unfilled places.

~~~sh
python3 -IB assign.py features.csv 100 flags
python3 -IB assign.py features.csv 100 open
python3 -IB assign.py features.csv 100 reserve_flags
python3 -IB assign.py features.csv 100 reserve_all
~~~

## One inspection per question

Take the union of the four lists. Randomize its order and assign each question once to a qualified reviewer. Hide the policy, score, other votes and key. Show the question and one proposed answer, using the first release on an earlier case or the last unanimous vote on an open case. Ask for a final answer or abstention. Log active seconds. A second independent assessor should check the proposal and reviewer's answer against the reference while masked to the policy. Lock a resolution rule for disputed references in advance.

Use the same recorded judgment for every policy that chose that question. This isolates selection. It assumes the decision does not depend on the queue label or order. It cannot measure the effect of context, waiting time or sending a correction.

## Count both gains and harms

Count wrong proposals changed to a correct answer and correct proposals changed to a wrong answer separately. Do the same for earlier answers. Include unresolved cases, abstentions and empty slots. A wrong proposal left untouched earns no credit. Report the four counts per 100 scheduled places and per active hour. The latter is a rate, not a comparison of fixed-duration shifts. Compare policies within each batch and report batch differences, including negative results. Avoid treating four views of a shared assessment as independent reviews.

For public replication give aggregate counts, uncertainty, batch count, thresholds, reviewer qualifications and code revision. Retain no personal details here. The tool reads only the local feature file and does not submit results.

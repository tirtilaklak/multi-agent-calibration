# Reconstructing the margins

Use the [proceedings PDF](https://aclanthology.org/2026.emnlp-main.830.pdf), SHA-256 2374b46cb98f47e2dc6d47fda3d61636c4c0a25366afbdadd4245ebe89fb8fc4. The PDF is linked, not distributed. The [implementation snapshot](https://github.com/amazon-science/conformal-multi-agent-deliberation/tree/e425e23d7130d757e8027710d8ee47535e74b4e7) distinguishes continued evaluation from a loop that breaks when a singleton is found. Generated run files are absent there. This study reads the published summaries of continued and stopped decisions under the explicit common-history assumption.

## Input columns in margins.csv

- Ensemble and domain select one row per subject. Use the .05 columns throughout. Primary uses rounds 0 through 3. Secondary uses 0 through 4.
- Tables 1 and 15, PDF pages 7 and 22, supply space-separated percentages in round order for cumulative_pct and new_accuracy_pct. The latter denominator is the difference of cumulative counts in consecutive rounds, starting from zero. q_final is the last round threshold in the same column.
- Tables 3 and 17, pages 8 and 22, supply n, wrong and correct unanimous counts and their separate rejection percentages. Nonunanimous count is n minus both consensus groups. Table 3 specifies more than one option. Table 17 uses the term non-singleton. Its minimum is valid under either treatment of the empty set. Its upper bounds use the weaker interpretation, allowing empty sets to go unflagged in Math.
- Table 13, page 21, supplies fixed_wrong_pct and fixed_correct_pct. Only the primary comparison is available. A blank field is unavailable. No rate is inferred from an overall average.

## Three independent ways to check

For Chemistry only 446 of 566 is consistent with 78.8 percent. There are 120 open places. 52 of 63 wrong agreements and 93 of 494 right agreements are flagged. Even putting 120 of these on the open list leaves 25. To see the other end, let all nine nonunanimous cases be open. Then 111 flags are waiting and 34 closed. See results/witnesses.csv. Both assignments are artificial bookkeeping examples.

For each subject set F to the number of flags, U to the unresolved count and A to the number without consensus. No final singleton can simultaneously be flagged. At least max(0,F−U) flags already closed. Where q_final minus .0005 is at least .9, a distribution on ten options has some probability above or equal to the threshold 1−q. An unresolved question must then have several options. At least max(0,U−A) flags are still open. Else use zero or the pigeonhole lower bound U−(n−F), whichever is larger. Dropping the threshold restriction everywhere gives an upper bound on closures of 972 in the primary data. These extrema hold for the specified table model. Unused information such as set-size means could further restrict them.

The tests enumerate every assignment in tiny tables, then use a second algorithm on the actual margins. The latter adds possible pairs of waiting and wrong counts, one subject at a time. A bitset records every reachable grade. No gap between the two reported endpoints survives. This check validates the frontier in the chosen model, without simulating any debate.

## Interpretation and deviations

Each primary rate or threshold used for the closure bounds can be checked directly against the source rows. All final flag counts were computed within subjects and grades, never from pooled percentages. Reconstructing a one-decimal rate uses exact fractions, retaining ties. Three intermediate rates fail that model. Law and Health's round 2 cumulative rates have no feasible integer, which also prevents finding their round 3 increments. Chemistry's round 0 accuracy has no solution with 245 new resolutions. The program leaves those fields blank. No allegation about the cause follows.

The timestamped plan anticipated a comparison with a manager who retains closure status. The no-empty-set sharpening, joint frontier and detailed Math example are additional exploratory checks. The primary floor requires none of them. There is no reported correction count or tested human review intervention. A 5-minute slot for each of 89 already-closed cases would represent 445 minutes of scheduling, only under the assumption that each was assigned such a slot. Reopening may be useful.

Do not add the secondary group to the primary. Do not silently interpret reported agreement as independence, a calibrated probability of correctness or proof of persuasion. There is no cost-matched causal comparison of speaking versus staying silent here. Other benchmarks were left out to keep the ten-option argument and subject comparison fixed.

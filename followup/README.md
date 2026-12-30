# Who still needs a first answer?

A final flag means all agents agree and the final prediction set contains several options. To decide whom to call back, a reviewer also needs to know whether the system sent an answer earlier. The published tables let us bound how often a first-singleton rule **would have closed** a flagged case. They cannot show who received an answer or whether it was wrong.

Run from the repository root with Python 3.9 or later. No packages or model calls are needed.

```sh
python3 -B followup/check.py
python3 -B -m unittest followup.test_check -v
python3 -B src/trace.py followup/pair.jsonl --last 1
```

In the [invented pair](pair.jsonl), both debates end with unanimous agreement and two options. Case A had one option in round 0, so it closed then. Case B had two options throughout and still needs review. Only the first round distinguishes them.

## What the published counts allow

[Wang et al., Tables 1 and 3, equation 7 and §5.3](https://aclanthology.org/2026.emnlp-main.830.pdf) distinguish adaptive stopping from the final diagnostic. The calculation assumes the same questions and calibrated histories under both rules, with silent continuation through round 3. The bounds below use only the final margins at α = .05. Each benchmark stands alone. **LogiQA’s intermediate rates conflict under direct rounding**, so its interval describes what the selected margins alone imply.

| Benchmark | Questions | Final flags | Flags on earlier closures |
|---|---:|---:|---:|
| MMLU-Pro, eight subjects | 4,158 | 1,577 | 89–193 |
| LogiQA | 4,339 | 3,274–3,276 | 48–212 |
| GPQA Extended | 273 | 172 | 0–15 |

At least **5.6%** of MMLU-Pro flags concern earlier closures. In each subject, subtract unresolved cases from flags and keep positive differences. Pooling first gives 53 because spare capacity in one subject can mask a shortage elsewhere.

The ceiling of 193 relies on **nonempty final sets in seven subjects**. With K options, some probability is at least 1/K. Equation 7 includes it if the lower rounding edge of q is at least 1 − 1/K. Then every unresolved unanimous case has multiple options and must be flagged. Math fails this guarantee. Allow empty sets everywhere and the ceiling rises to 972. Both four-option benchmarks pass the .75 threshold.

[The script](check.py) takes the additional benchmarks directly from the printed rates. LogiQA permits 1,113–1,117 resolutions. Its wrong agreements yield 946 flags and correct agreements yield 2,328–2,330. The script keeps all 15 combinations. GPQA Extended has 177 unresolved cases, enough to accommodate every flag. Neither extension uses individual model outputs.

## Can one sequence of counts reproduce Table 1?

[The round check](check.py) treats each printed percentage as a pooled fraction rounded to one decimal place, allowing ties. It carries forward only cumulative counts that also fit the accuracy among newly resolved cases in every round so far.

At α = .05, LogiQA allows 632–635 resolutions through round 0 and 983–985 through round 1. Round 2’s 24.8% implies 1,074–1,078 cumulative resolutions. That leaves 89–95 new resolutions. No integer number correct with any of those denominators rounds to 80.7%. The 15 combinations above fit the selected final margins only. The published percentages alone cannot explain the discrepancy.

GPQA Extended admits one sequence at .05. In rounds 0 through 3, the correct counts among new resolutions are 46/48, 29/32, 7/7 and 6/9. Both benchmarks admit a complete sequence at .10. A fit does not verify that the two tables used the same histories.

## Changing the error level

Table 3 gives no flag rates at α = .10. If the final votes and scores stay fixed, every .10 flag is also a .05 flag because the .10 sets are subsets. Where nonemptiness holds, subtract the number without consensus from the smallest possible unresolved count to get a floor on waiting flags, bounded below by zero. Subtract that floor from the .05 flag ceiling and cap the result at the number resolved at .10. In Math the .10 cutoff exceeds one half, so no two options can qualify.

These conservative limits allow up to 853 previously closed flags on MMLU-Pro, 1,249 on LogiQA and 60 on GPQA Extended. They do not establish a positive minimum of earlier closures at .10.

## Check a complete pipeline export

```sh
python3 -B followup/check.py --traces followup/pair.jsonl --last 1
```

Replace the fixture with [complete private histories](../docs/traces.md) and set `--last 3` for the primary pipeline. For each run and subject, `prior_flag` counts flags with a singleton before the last round. `no_prior_flag` counts flags still waiting. The other columns cover unflagged cases. Compare with [the subject bounds](../results/domains.csv) only after matching the original split and margins. Missing continuations fail the check. No original debate logs were available for this comparison.

Keep the first answer and delivery time separately. Continue silently without sending a second answer. At equal reviewer time, compare final flags with uncertainty at release. Count early errors corrected by the deadline, new errors and delays. A flag arriving after the deadline can support a later audit only.

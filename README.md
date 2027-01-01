# Who Is Still Waiting?

**Review Queues After Multi-Agent Debate**  
[Musa Emin Ozdem](https://orcid.org/0009-0002-9130-9101) · ScienceToStartup · Technical report 1.0

[NIH contributors to the paper](CREDITS.md)

**[Try a two-minute decision](https://sciencetostartup.com/research/tools/participate/queues/)** Who is still waiting? This voluntary exercise uses a fictional case. Adults may try it once and keep their answer private.

**[How many mistakes did a second model fix?](followup/review-outcomes/)** With 100 checks and the archive key, GPT-6.2 Sol gained 23 correct answers on open flags and GPT-6.1 Terra gained 22. Reserving 20 checks for earlier answers cost both models five net corrections. Crediting every choice accepted by the original geometry task widened the gap to six. The human studies used different questions.

**[Who gets the next 100 checks?](followup/corrections/)** The original replay counted 54 wrong proposals on 100 open flags with a single accepted letter. Crediting the original geometry alternatives reduces that count to 42 and changes which queue exposes the most valuable errors.

**[Which final flags still need a first answer?](followup/history-check/)** In a replay of 8,942 debates, 2,092 of 5,597 final flags concerned cases that had closed earlier. Of those earlier answers, 342 were wrong. A different cutoff left just 14 earlier closures among 5,602 flags.

[Paper](paper/paper.pdf) · [Study and interactive comparison](https://sciencetostartup.com/research/multi-agent-calibration/) · [DOI](https://doi.org/10.5281/zenodo.25777504) · [Browse the derived tables](https://huggingface.co/datasets/muse26/debate-review-queues)

A reviewer gets 145 Chemistry questions. The agents agreed on each answer, but the prediction sets still included alternatives. Only 120 questions in the subject could still be open. Where did the extra 25 come from?

Wang and colleagues measured two things. A question can close the first time the prediction set has one answer. In a separate analysis the researchers let the debate run to its last round and flagged unanimous cases with several options remaining. They explain how the two readings can differ. This study asks how often they **must** differ.

| Published configuration | Questions | Final flags | Minimum closed, pooled | Minimum closed, by subject |
|---|---:|---:|---:|---:|
| Four rounds, eight subjects | 4,158 | 1,577 | 53 | **89** |
| Five rounds, five subjects | 2,928 | 987 | 80 | **88** |

The two rows may reuse questions. Keep them separate. In the main row, the rule for constructing a set narrows the number already closed to 89–193 under the selected constraints. No member of the list can be identified from these tables. A wrong final agreement can follow a correct earlier answer. Review requires a way to reopen a case and a record of what was actually sent.

**[New analysis · Where should 100 review slots go?](followup/decision/README.md)** · [Reproduce offline](followup/decision/check.py)

## Two histories behind the same review flag

[Follow-up analysis and checks](followup/README.md) · [Companion essay](https://musaeminozdem.com/writing/the-people-who-already-hung-up)

The plan records a same-day freeze. Its timestamp cannot establish which results the analysts had seen.

OpenAI Codex agents prepared the follow-up for Musa Emin Ozdem. It has not had independent human review. The linked paper records the original contributions.

[Eight studies of agent evaluation](https://sciencetostartup.com/research/agent-evaluation/)

[SWE-CI](https://sciencetostartup.com/research/when-the-pass-count-holds/) · [SREGym](https://sciencetostartup.com/research/sre-incident-diagnosis/) · [RSIBench](https://sciencetostartup.com/research/recursive-self-improvement/) · [Ramsey checkpoints](https://sciencetostartup.com/research/scientific-discovery/) · [WebArena-Pro](https://sciencetostartup.com/research/computer-use/) · [DuplexWorld-Omni](https://sciencetostartup.com/research/multimodal-agents/) · [DivEMT and QE4PE](https://sciencetostartup.com/research/economically-valuable-knowledge-work/) · [MMLU-Pro debate](https://sciencetostartup.com/research/multi-agent-calibration/)

## Reproduce in a minute

Use Python 3.9 or later. There are no package dependencies, model calls or online data pulls. From the root of a fresh copy, run the tests first to compare the shipped CSVs to a fresh reconstruction.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B src/queues.py
shasum -a 256 -c SHA256SUMS
```

On a GNU system, use `sha256sum -c SHA256SUMS`. [The run log](docs/expected.txt) includes the intentional warnings. Three intermediate percentages cannot be inverted by ordinary direct rounding. Two further differences require one of those missing counts. The final margins needed for the headline are unique. No imputation is used.

- [Published percentages](data/margins.csv) and [edition, extraction and exclusions](docs/methods.md)
- [Round audit](results/rounds.csv), [bounds by subject](results/domains.csv), [summary](results/summary.csv)
- [Constructed endpoint counts](results/witnesses.csv) and [bounds when queue size is known](results/frontier.csv)
- [Conformal vs fixed .95](results/policies.csv). The net addition is 191. At least 258 questions enter and 67 leave.
- [Analysis plan](PROTOCOL.md) and [timestamp verification](provenance/README.md). This is a retrospective study. The authors' article and earlier calculations were already available.

## What happens to work already assigned?

A [follow-up calculation](docs/thresholds.md) compares two thresholds applied to the same final scores. The review list gains just two wrong agreements overall. In fact 39 enter and 37 leave. Across all final agreements **500 cases change status**. For the separate multi-option comparison in the paper, using the score rules tightens the count-only ceiling from 1,583 to 1,319. The minimum stays 325. Run `python3 -B src/thresholds.py` for the [additional table](results/thresholds.csv). This supplement is on the main branch, after [v1.0.0](https://github.com/tirtilaklak/multi-agent-calibration/releases/tag/v1.0.0).

## Use the check on a new debate

```sh
python3 -B src/trace.py data/example.jsonl --last 2
```

The [example](data/example.jsonl) contains four invented traces to exercise the code. A case that closed in round 0 can still produce a flag in round 2. The output labels it already_closed. The other rows show a last-round resolution, ordinary review and an empty-set anomaly. [Trace contract](docs/traces.md) explains the fields and why the command rejects incomplete histories. Do not manufacture continuations for stopped cases.

## Source, credit and terms

Start with Mengdie Flora Wang and colleagues, [From Debate to Decision](https://doi.org/10.18653/2026.emnlp-main.830), especially Tables 1, 3, 13, 15 and 17. This repository contains a secondary analysis. It includes no questions or model logs from MMLU-Pro. The method for bounding overlapping counts is established. The report quantifies what follows for these particular policies and tables. It has not been peer reviewed.

Musa Emin Ozdem directed the study and independently reviewed denominators, the Chemistry calculation and interpretation. OpenAI Codex agents proposed the analysis, reviewed sources, prepared the data, wrote and tested code and drafted the report. One agent independently re-extracted the headline counts from the proceedings.

Please cite [the report](paper/citation.bib) and the source article. Original software is MIT licensed. The report, original figures, documentation and derived tables are CC BY 4.0 to the extent of the author's rights. [Terms](NOTICE.md).

**Collaboration.** Maintainers who retain complete shadow debates can test the interval. Open an issue with the subject, final round, number of questions, number still open and the count of final flags that had closed earlier. Omit prompts, personal details, keys and proprietary responses.

[Software license](LICENSE) · [Rights and attribution for other materials](NOTICE.md)

## Source check · 30 December 2026

Across 4,158 questions, the tables imply 1,577 final flags and 1,524 open cases. The minimum overlap with earlier closures is 53 when pooled and 89 when counted by subject. Chemistry contributes 25.

[Original source](https://aclanthology.org/2026.emnlp-main.830.pdf) · [Check the calculation](https://sciencetostartup.com/research/tools/evidence/#multi-agent-calibration) · [Study plan](https://sciencetostartup.com/research/tools/participate/protocol/)

"""Replay first release and final review on observed votes and token entropies."""
import csv
from fractions import Fraction
from hashlib import sha256
import io
import json
import sys
from itertools import groupby
from math import inf
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent
DIGEST = "02ec93339bc194c5cc9f2804fd798b51b71447444e58b074da9039b92ad9871c"


class Case(NamedTuple):
    index: int
    stem: int
    fold: int
    n_options: int
    votes: str
    missing: int
    invalid: int
    entropy: tuple


def load():
    data = (ROOT / "histories.csv").read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("histories digest mismatch")
    reader = csv.DictReader(io.StringIO(data.decode()))
    return [Case(int(r["index"]), int(r["stem"]), int(r["fold"]), int(r["n_options"]), r["votes"],
                 int(r["missing"]), int(r["invalid"]),
                 tuple(float(r[h]) for h in ("h0", "h1", "h2"))) for r in reader]


def calibrate(cal, percent, mode):
    k = (len(cal) + 1) * percent // (300 if mode == "split" else 100)
    if k == 0:
        return (-inf,) * 3
    # Each calibration case contributes one score, including non-errors (+infinity).
    wrong = [tuple(h if g == "W" else inf for h, g in zip(c.entropy, c.votes))
             for c in cal]
    if mode == "path":
        return (sorted(map(min, wrong))[k-1],) * 3
    if mode in ("round", "split"):
        return tuple(sorted(col)[k-1] for col in zip(*wrong))
    raise ValueError("unknown rule")


def replay(case, cuts):
    accepted = tuple(g != "-" and h < q
                     for g, h, q in zip(case.votes, case.entropy, cuts))
    first = accepted.index(True) if any(accepted) else None
    flag = case.votes[-1] != "-" and not accepted[-1]
    return first, flag, accepted


def review(flags, exclude_closed, rank, budget=100):
    # Each row holds final entropy, open status, and whether the final vote is wrong.
    eligible = [f for f in flags if not exclude_closed or f[1]]
    key = (lambda f: f[0]) if rank else (lambda f: 0)
    hits = Fraction(0)
    for _, group in groupby(sorted(eligible, key=key, reverse=True), key):
        tied = list(group)
        slots = min(len(tied), budget)
        hits += Fraction(slots * sum(o and w for _, o, w in tied), len(tied))
        budget -= slots
        if not budget:
            break
    return float(hits)


def score(rows, percent, mode, fold=0, sample="all"):
    cal = [c for c in rows if c.fold == fold]
    test = [c for c in rows if c.fold != fold]
    cuts = calibrate(cal, percent, mode)
    flags = []
    releases = first_errors = flag_first_errors = any_errors = nonunanimous = 0
    errors_by_round = [0, 0, 0]
    first_counts = [0, 0, 0]
    closed_wrong_to_right = 0
    for c in test:
        first, flag, accepted = replay(c, cuts)
        errors = [accept and grade == "W" for accept, grade in zip(accepted, c.votes)]
        for t, error in enumerate(errors):
            errors_by_round[t] += error
        any_errors += any(errors)
        if first is not None:
            first_counts[first] += 1
            closed_wrong_to_right += flag and errors[first] and c.votes[-1] == "C"
        releases += first is not None
        first_errors += first is not None and errors[first]
        nonunanimous += c.votes[-1] == "-"
        if flag:
            flags.append((c.entropy[-1], first is None, c.votes[-1] == "W"))
            flag_first_errors += first is not None and errors[first]
    n = len(test)
    unresolved = n - releases
    closed = sum(not o for _, o, _ in flags)
    low = max(0, len(flags) - unresolved)
    high = len(flags) - max(0, unresolved - nonunanimous)
    if not low <= closed <= high:
        raise ArithmeticError("realized overlap outside count bounds")
    out = dict(sample=sample, cal_fold=fold, percent=percent, rule=mode,
               cal_n=len(cal), test_n=n, cut0=cuts[0], cut1=cuts[1], cut2=cuts[2],
               wrong0=errors_by_round[0], wrong1=errors_by_round[1], wrong2=errors_by_round[2],
               any_wrong=any_errors, released=releases, first_wrong=first_errors,
               first0=first_counts[0], first1=first_counts[1], first2=first_counts[2],
               unresolved=unresolved, final_nonunanimous=nonunanimous,
               flags=len(flags), closed_min=low, closed_max=high, closed=closed,
               closed_first_wrong=flag_first_errors, closed_wrong_to_right=closed_wrong_to_right,
               closed_final_wrong=sum(not o and w for _, o, w in flags),
               open_flags=len(flags)-closed, open_final_wrong=sum(o and w for _, o, w in flags))
    for name, skip, rank in (("random", False, False), ("entropy", False, True),
                             ("open_random", True, False), ("open_entropy", True, True)):
        out[name] = f"{review(flags, skip, rank):.6f}"
    return out


def results(rows):
    for percent in (5, 10):
        for mode in ("round", "path"):
            yield score(rows, percent, mode)
    yield score(rows, 5, "split")
    for name, data, fold in [
        ("one_per_stem", [c for c in rows if c.index == c.stem], 0),
        ("valid", [c for c in rows if not (c.missing or c.invalid)], 0),
        *(("all", rows, f) for f in (1, 2, 3)),
    ]:
        for mode in ("round", "path"):
            yield score(data, 5, mode, fold, name)


def as_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def traces(rows):
    """Input to the original trace checker, for the primary holdout."""
    cuts = calibrate([c for c in rows if c.fold == 0], 5, "round")
    for c in rows:
        if c.fold != 0:
            for t, accepted in enumerate(replay(c, cuts)[2]):
                yield dict(run="SAUCE-round-5", domain="MMLU-Pro", case=str(c.index),
                           round=t, set_size=1 if accepted else c.n_options,
                           unanimous=c.votes[t] != "-")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(as_csv(list(results(load()))), end="")
    elif sys.argv[1:] == ["--traces"]:
        for record in traces(load()):
            print(json.dumps(record, separators=(",", ":")))
    else:
        raise SystemExit("usage: python3 replay.py [--traces]")

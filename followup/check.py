"""Reconstruct conditional counts or audit complete, privately held debate histories."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from src.queues import bounds, choices, compute
from src.trace import audit

# Wang et al., Tables 1 and 3. Each tuple gives n, cumulative singleton %,
# wrong consensus n and rejection %, correct consensus n and rejection %, q.
EXTRA = {
    'LogiQA': (4339, '25.7', 1042, '90.8', 3139, '74.2', '.977'),
    'GPQA Extended': (273, '35.2', 63, '87.3', 190, '61.6', '.990'),
}
# Table 1, round 3 at alpha .10. Cumulative singleton % and q.
HIGHER_ALPHA = {
    'Engineering': ('67.2', '.980'), 'Law': ('20.9', '.984'),
    'Chemistry': ('98.8', '.733'), 'Physics': ('99.8', '.537'),
    'Math': ('97.8', '.126'), 'Economics': ('94.3', '.852'),
    'Health': ('72.4', '.940'), 'Psychology': ('76.2', '.950'),
    'LogiQA': ('49.6', '.947'), 'GPQA Extended': ('51.6', '.963'),
}
# Table 1. First three cumulative singleton percentages and all four
# accuracies among newly resolved cases. Round 3 rates come from above.
ROUNDS = {
    ('LogiQA', '.05'): ('14.6 22.7 24.8', '91.0 89.1 80.7 81.1'),
    ('GPQA Extended', '.05'): ('17.6 29.3 31.9', '95.8 90.6 100 66.7'),
    ('LogiQA', '.10'): ('38.8 46.0 48.4', '87.6 84.6 75.0 74.5'),
    ('GPQA Extended', '.10'): ('23.4 38.1 48.7', '93.8 82.5 89.7 75.0'),
}
HALF_UNIT = Fraction(1, 2000)


def check_rounds(domain, alpha):
    """Keep a cumulative count only if every earlier rate can hold jointly."""
    early, accuracies = ROUNDS[domain, alpha]
    n, final = EXTRA[domain][:2]
    if alpha == '.10':
        final = HIGHER_ALPHA[domain][0]
    previous = {0}
    for i, (rate, accuracy) in enumerate(zip(early.split() + [final], accuracies.split())):
        cumulative = choices(n, rate)
        pairs = [(end, end-start) for end in cumulative for start in previous if end > start]
        increments = sorted({delta for _, delta in pairs})
        correct = {delta: choices(delta, accuracy) for delta in increments}
        previous = {end for end, delta in pairs if correct[delta]}
        yield dict(round=i, cumulative=cumulative, increments=increments,
                   correct=correct, reachable=sorted(previous), accuracy=accuracy)
        if not previous:
            break


def report_rounds():
    for domain, alpha in ROUNDS:
        rows = list(check_rounds(domain, alpha))
        last = rows[-1]
        if last['reachable']:
            print(domain, alpha, 'Table 1 admits integer counts through round 3')
        else:
            print(domain, alpha, 'Table 1 conflict at round', last['round'],
                  'new resolutions', last['increments'], 'cannot yield',
                  last['accuracy'] + '% accuracy. Only final margins used below.')



def nonempty(q, k):
    return Fraction(q) - HALF_UNIT >= 1 - Fraction(1, k)


def additional(domain):
    n, rate, w, wr, c, cr, q = EXTRA[domain]
    a = n - w - c
    for r, fw, fc in product(choices(n, rate), choices(w, wr), choices(c, cr)):
        interval = bounds(n, n-r, fw, fc, a, nonempty(q, 4))
        yield dict(domain=domain, n=n, resolved=r, flags=fw+fc,
                   no_consensus=a, wrong_flags=fw, correct_flags=fc, **interval)


def higher_alpha(domain, n, a, flags05):
    """Only outer bounds, assuming unchanged final scores and votes across alpha."""
    rate, q = HIGHER_ALPHA[domain]
    k = 4 if domain in EXTRA else 10
    # Two options cannot both have mass greater than one half.
    if Fraction(q) + HALF_UNIT < Fraction(1, 2):
        return 0, 0
    resolved = max(choices(n, rate))
    required = max(0, n-resolved-a) if nonempty(q, k) else 0
    if required > flags05:
        raise ValueError('incompatible nested margins')
    return required, min(resolved, flags05-required)


def cross_tab(records, last):
    groups = defaultdict(lambda: [0, 0, 0, 0])
    for row in audit(records, last):
        prior = row['first'] is not None and row['first'] < last
        groups[row['run'], row['domain']][2*int(prior)+int(row['flag'])] += 1
    return groups


def report():
    report_rounds()
    primary = [r for r in compute()['domains'] if r['ensemble'] == 'primary']
    loose = sum(bounds(r['n'], r['unresolved'], r['wrong_flags'], r['correct_flags'],
                       r['no_consensus'], False)['closed_max'] for r in primary)
    def total(key):
        return sum(r[key] for r in primary)
    print('MMLU-Pro .05, flags', total('flags'), 'pooled floor',
          max(0, total('flags')-total('unresolved')), 'by subject',
          total('closed_min'), 'to', total('closed_max'), 'relaxed ceiling', loose)
    for name, rows in [('MMLU-Pro', primary), *[(d, list(additional(d))) for d in EXTRA]]:
        if name != 'MMLU-Pro':
            print(name, '.05, combinations', len(rows), 'flags',
                  min(r['flags'] for r in rows), 'to', max(r['flags'] for r in rows),
                  'closed', min(r['closed_min'] for r in rows), 'to',
                  max(r['closed_max'] for r in rows))
        # For the two four-option benchmarks the rows are alternatives.
        limits = [higher_alpha(r['domain'], r['n'], r['no_consensus'], r['flags'])
                  for r in rows]
        floor = sum if name == 'MMLU-Pro' else min
        ceiling = sum if name == 'MMLU-Pro' else max
        print(name, '.10, flags at least', floor(x for x, _ in limits),
              'closed at most', ceiling(y for _, y in limits))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--traces', type=Path, help='complete JSONL histories')
    parser.add_argument('--last', type=int, help='final zero-based round')
    args = parser.parse_args()
    if (args.traces is None) != (args.last is None):
        parser.error('supply --traces and --last together')
    if not args.traces:
        report()
    with (args.traces or HERE/'pair.jsonl').open(encoding='utf8') as stream:
        groups = cross_tab((json.loads(line) for line in stream),
                           1 if args.last is None else args.last)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['run', 'domain', 'no_prior_no_flag', 'no_prior_flag',
                     'prior_no_flag', 'prior_flag'])
    for key, counts in sorted(groups.items()):
        writer.writerow([*key, *counts])


if __name__ == '__main__':
    main()

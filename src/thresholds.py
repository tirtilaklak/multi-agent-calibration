"""Round 3 referral changes, conditional on both gates seeing the same vector."""
import csv
from fractions import Fraction as Q
from pathlib import Path

if __package__:
    from .queues import ROOT, compute, count
else:
    from queues import ROOT, compute, count


def inclusion(q, labels=10, gate=Q(95, 100), rounding=Q(1, 2000)):
    """Sufficient nesting tests for the multi-option and maximum-score rules."""
    q = Q(q)
    if not (labels >= 2 and 0 < gate < 1 and 0 <= q <= 1 and rounding >= 0):
        raise ValueError("invalid threshold specification")
    # If max < gate, one of the remaining masses exceeds (1-gate)/(K-1).
    if 1 - q + rounding <= (1 - gate) / (labels - 1):
        return 'fixed_subset'
    # A second retained mass forces the maximum strictly below gate.
    if 1 - q - rounding > 1 - gate:
        return 'set_subset'
    return 'undetermined'


def changes(rows, qfinal, tuned):
    """Calculate grade-specific changes. A single tuned threshold applies per subject."""
    if len(rows) != 2 * len(qfinal) or set(qfinal) != set(tuned):
        raise ValueError("incomplete subject list")
    if {(r['domain'], r['truth']) for r in rows} != {
            (d, g) for d in qfinal for g in ('wrong', 'correct')}:
        raise ValueError("missing or duplicate grade")
    result = []
    signs = {}
    for row in rows:
        d, grade, f = row['domain'], row['truth'], row['fixed']
        x = row['conformal']
        k = count(row['consensus'], tuned[d][grade + '_pct'])
        delta = k - f
        if delta * signs.get(d, 0) < 0:
            raise ValueError("opposite directions under a shared threshold")
        if delta:
            signs[d] = delta
        relation = inclusion(qfinal[d])
        if (relation == 'fixed_subset' and f > x) or (relation == 'set_subset' and x > f):
            raise ValueError("margins incompatible with score inclusion")
        result.append(dict(domain=d, truth=grade, fixed=f, top1=k,
                           top1_in=max(delta, 0), top1_out=max(-delta, 0),
                           multi=x, inclusion=relation, multi_min=abs(x-f),
                           multi_ceiling_counts=row['changed_max'],
                           multi_ceiling_scores=(row['changed_max'] if relation ==
                                                 'undetermined' else abs(x-f))))
    return result


def build():
    with (ROOT / 'data/margins.csv').open(encoding='utf8') as f:
        q = {r['domain']: r['q_final'] for r in csv.DictReader(f)
             if r['ensemble'] == 'primary'}
    with (ROOT / 'data/top1.csv').open(encoding='utf8') as f:
        items = list(csv.DictReader(f))
    top = {r['domain']: r for r in items}
    if len(items) != len(top):
        raise ValueError("duplicate tuned row")
    return changes(compute()['policies'], q, top)


def export(rows, path):
    with Path(path).open('w', newline='', encoding='utf8') as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    result = build()
    export(result, ROOT / 'results/thresholds.csv')
    for key in ('fixed', 'top1', 'top1_in', 'top1_out', 'multi_min',
                'multi_ceiling_counts', 'multi_ceiling_scores'):
        print(key, sum(r[key] for r in result))

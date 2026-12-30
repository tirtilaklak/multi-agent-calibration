"""Fixed and randomized subject quotas under incomplete overlap information."""
import csv
import io
from collections import namedtuple
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
Row = namedtuple('Row', 'name flags wrong low high')
MODES = ('floor', 'advantage', 'wrong_rate')
BUDGETS = (25, 100, 250, 500, 750)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(group, relaxed=False):
    with (HERE / '../../results/domains.csv').open() as file:
        for r in csv.DictReader(file):
            if r['ensemble'] == group:
                n, f, u, w, c, a = (int(r[k]) for k in ('n','flags','unresolved',
                                                       'wrong_flags','correct_flags','no_consensus'))
                outside = n-f if relaxed or not int(r['empty_ruled_out']) else a
                yield Row(r['domain'], f, w, max(0, u-outside-c), min(w, u))


def gain(r, x, fraction):
    """Worst difference from a pooled draw on the SAME latent table."""
    change = F(x, r.flags) - fraction
    return change * (r.low if change >= 0 else r.high)


def policy(group, k, mode):
    total = sum(r.flags for r in group)
    require(mode in MODES and 0 <= k <= total, 'invalid policy or quota')
    p = F(k, total)
    # Each subject has at most three runs of nonincreasing marginal returns.
    runs = []
    for i, r in enumerate(group):
        a = int(r.flags*p)
        if mode == 'advantage':
            if a:
                runs.append((F(r.high, r.flags), i, a))
            if a < r.flags:
                runs.append((gain(r,a+1,p)-gain(r,a,p), i, 1))
            if a+1 < r.flags:
                runs.append((F(r.low, r.flags), i, r.flags-a-1))
        else:
            rate = F(r.low if mode == 'floor' else r.wrong, r.flags)
            runs.append((rate, i, r.flags))
    out = [0] * len(group)
    for _, i, count in sorted(runs, key=lambda a: (-a[0], group[a[1]].name)):
        take = min(k, count)
        out[i] += take
        k -= take
    return out


def lottery(group, k):
    """Optimal expected quotas. Shares have denominator dividing the total flag count."""
    total = sum(r.flags for r in group)
    require(0 <= k <= total, 'invalid lottery size')
    runs = []
    for i, r in enumerate(group):
        runs.append((F(r.high, r.flags), i, k*r.flags))
        runs.append((F(r.low, r.flags), i, (total-k)*r.flags))
    left = k*total
    out = [0]*len(group)
    for _, i, available in sorted(runs, key=lambda z: (-z[0], group[z[1]].name)):
        amount = min(available, left)
        out[i] += amount
        left -= amount
    return [F(x,total) for x in out]


def round_slots(xs, denominator, offset):
    """Choose one offset uniformly among integers 0 to denominator-1 before drawing flags."""
    require(0 <= offset < denominator, 'bad offset')
    cursor = offset
    for x in xs:
        step = x*denominator
        require(step == int(step) and step >= 0, 'bad expected quota')
        yield (cursor + int(step))//denominator - cursor//denominator
        cursor += int(step)


def metrics(group, xs):
    p = F(sum(xs), sum(r.flags for r in group))
    shares = [F(x, r.flags) for x, r in zip(xs, group)]
    witness = [r.low if s >= p else r.high for s, r in zip(shares, group)]
    lo = sum(s*r.low for s, r in zip(shares, group))
    hi = sum(s*r.high for s, r in zip(shares, group))
    delta = sum((s-p)*w for s, w in zip(shares, witness))
    return lo, hi, delta, witness


def encode(items):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=items[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(items)
    return stream.getvalue().encode()


def number(x):
    return f'{float(x):.6f}'


def tables():
    results, assignments = [], []
    for label in ('primary', 'secondary'):
        for relaxed in (False, True):
            group = list(rows(label, relaxed))
            for k in BUDGETS:
                p = F(k, sum(r.flags for r in group))
                info = dict(ensemble=label, constraints='counts_only' if relaxed else 'threshold',
                            budget=k)
                for mode in MODES + ('lottery','pooled'):
                    if mode == 'pooled':
                        lo = p*sum(r.low for r in group)
                        hi = p*sum(r.high for r in group)
                        delta = F(0)
                    else:
                        xs = lottery(group,k) if mode == 'lottery' else policy(group,k,mode)
                        lo, hi, delta, witness = metrics(group, xs)
                        for r, x, actual in zip(group, xs, witness):
                            assignments.append(dict(**info, policy=mode, subject=r.name,
                                                    slots=x, flags=r.flags, min_targets=r.low,
                                                    max_targets=r.high, adverse_targets=actual))
                    results.append(dict(**info, policy=mode, min_expected=number(lo),
                                        max_expected=number(hi), min_gain_vs_pool=number(delta)))
    return {'budgets.csv': encode(results), 'allocations.csv': encode(assignments)}


if __name__ == '__main__':
    for filename, contents in tables().items():
        (HERE / filename).write_bytes(contents)

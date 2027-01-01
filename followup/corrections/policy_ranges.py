"""Exact nonnegative value ranges for each review policy, including ties."""
import csv
import io
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ['parser', 'gate', 'omitted', 'budget']
POLICIES = ('open', 'flags', 'reserve_flags', 'reserve_all')


def interval(scores, name):
    """Find all w >= 0 with pending + w * earlier at least every alternative."""
    low, high = Fraction(0), None
    pending, earlier = scores[name]
    for other_pending, other_earlier in scores.values():
        extra = earlier - other_earlier
        cost = other_pending - pending
        if extra > 0:
            low = max(low, Fraction(cost, extra))
        elif extra < 0:
            ceiling = Fraction(cost, extra)
            high = ceiling if high is None else min(ceiling, high)
        elif cost > 0:
            return None
    return None if high is not None and high < low else (low, high)


def ranges(rows):
    groups = defaultdict(dict)
    for row in rows:
        key = tuple(row[k] for k in FIELDS)
        name = row['policy']
        if name in groups[key]:
            raise ValueError('Duplicate policy')
        n, checked, earlier = map(int, (row['budget'], row['checked'], row['earlier_checks']))
        p, e = int(row['wrong_open']), int(row['wrong_early'])
        if not (n == checked and 0 <= e <= earlier and 0 <= p <= n - earlier):
            raise ValueError('Inconsistent review counts')
        groups[key][name] = p, e
    if len(groups) != 32:
        raise ValueError('Expected 32 comparisons')
    for key, scores in groups.items():
        if set(scores) != set(POLICIES):
            raise ValueError('Missing policy')
        for name in POLICIES:
            pair = interval(scores, name)
            bounds = ('never', '') if pair is None else (pair[0], 'inf' if pair[1] is None else pair[1])
            yield (*key, name, *scores[name], *bounds)


def render():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(FIELDS + ['policy', 'wrong_open', 'wrong_early', 'min_weight', 'max_weight'])
    with (HERE/'results.csv').open(newline='') as source:
        writer.writerows(ranges(csv.DictReader(source)))
    return out.getvalue().encode()


if __name__ == '__main__':
    if sys.argv[1:] == ['--print']:
        sys.stdout.buffer.write(render())
    elif sys.argv[1:] or render() != (HERE/'policy_ranges.csv').read_bytes():
        raise SystemExit('Check policy_ranges.csv. Use --print to inspect the calculation.')
    else:
        print('Verified 128 exact policy ranges.')

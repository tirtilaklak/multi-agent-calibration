"""Rebuild the two 100-place queues from their public aggregate rows.
Standard library only. No call to a model or server.
"""
import csv
from collections import defaultdict
from pathlib import Path
from fractions import Fraction as F

root = Path(__file__).resolve().parent
def rows(name):
    with (root / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def check(ok):
    if not ok:
        raise ValueError('Inconsistent refill counts')

groups = defaultdict(dict)
for row in rows('Refill-aggregates.csv'):
    k = row['key'], row['omitted']
    name = row['group']
    check(name not in groups[k])
    n, f, h = (int(row[col]) for col in ('n','fixes','harms'))
    check(n >= f + h and min(f,h) >= 0)
    groups[k][name] = n, f - h
seen = set()
for row in rows('Refill.csv'):
    k = row['key'], row['omitted']
    check(k not in seen)
    seen.add(k)
    g = groups[k]
    abc = ('first80','next20','later')
    check(set(g)==set(abc)|{'early20'})
    check([g[s][0] for s in ('first80','next20','early20')] == [80,20,20])
    n = sum(g[s][0] for s in abc)
    mean = F(100*sum(g[s][1] for s in abc),n)
    top = g['first80'][1] + g['next20'][1]
    reserved = g['first80'][1] + g['early20'][1]
    check((n, top, reserved, top-reserved)==tuple(int(row[f]) for f in
          ('pending','ranked_net','reserved_net','lead')))
    check(abs(mean-F(row['uniform_mean']))<=F(1,2000000))
check(len(seen)==12 and set(groups)==seen)
for key,expected in [('archive',(503,68)),('source',(503,81))]:
    all_rows = [groups[key,'none'][s] for s in abc]
    check(tuple(map(sum,zip(*all_rows))) == expected)
    names = [o for k,o in seen if k==key and o!='none']
    check(len(names)==5)
    # Every pending case survives four of the five omissions.
    check(tuple(map(sum,zip(*(groups[key,o][s] for o in names for s in abc)))) ==
          tuple(4*x for x in expected))
print('Reconciled 12 comparisons and all 48 aggregate rows.')

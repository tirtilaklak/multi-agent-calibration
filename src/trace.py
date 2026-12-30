"""Audit full, continued debate traces, grouped by item. Never infer an absent final."""
import argparse
import csv
import json
import sys
from collections import defaultdict


def audit(records, last):
    if type(last) is not int or last<1:
        raise ValueError("specify a positive final round")
    groups = defaultdict(dict)
    for r in records:
        key = r['run'], r['domain'], r['case']
        if any(type(s) is not str or not s.strip() for s in key):
            raise ValueError("empty identifier")
        i = r['round']
        if type(i) is not int or not 0 <= i <= last or i in groups[key]:
            raise ValueError("unexpected or duplicate round")
        if type(r['set_size']) is not int or r['set_size'] < 0 or type(r['unanimous']) is not bool:
            raise ValueError("invalid observation")
        groups[key][i] = r
    if not groups:
        raise ValueError("no records")
    for key, rounds in sorted(groups.items()):
        if set(rounds)!=set(range(last+1)):
            raise ValueError("incomplete trace, cannot infer a missing continuation")
        first = next((i for i in range(last+1) if rounds[i]['set_size']==1),None)
        final = rounds[last]
        flag = final['unanimous'] and final['set_size']>1
        if first is not None:
            action = 'already_closed' if first<last else 'resolve_now'
        elif final['set_size']==0:
            action = 'manual_anomaly'
        else:
            action = 'review'
        yield dict(zip(('run','domain','case'),key),first=first,flag=flag,
                   flag_after_close=flag and first is not None,action=action)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('jsonl')
    p.add_argument('--last',required=True,type=int)
    args = p.parse_args()
    with open(args.jsonl,encoding='utf8') as src:
        result = list(audit((json.loads(line) for line in src),args.last))
    writer = csv.DictWriter(sys.stdout,fieldnames=list(result[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(result)

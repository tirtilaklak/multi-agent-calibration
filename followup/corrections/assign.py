"""Create a local review order from anonymous features with no answer keys."""
from pathlib import Path
import csv
import math
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import Record, queues

HEADER='index,flag,early,final_entropy,release_entropy,dissent'.split(',')


def bit(s):
    if s not in ('0','1'):
        raise ValueError('Use 0 or 1 for flag and early.')
    return s=='1'


def records(stream):
    reader=csv.reader(stream)
    if next(reader,[])!=HEADER:
        raise ValueError('Unexpected fields. Use the six fields in pilot.md.')
    seen=set()
    rows=[]
    for i,f,e,h,q,d in reader:
        idx=int(i)
        if idx<0 or idx in seen:
            raise ValueError('Use unique nonnegative integers.')
        seen.add(idx)
        a,b=bit(f),bit(e)
        if b and d not in ('0','1','2','3') or not b and (d or q):
            raise ValueError('Dissent and release entropy only apply to earlier releases.')
        r,s=float(h),float(q) if b else 0.0
        if not all(math.isfinite(x) and x>=0 for x in (r,s)):
            raise ValueError('Bad entropy.')
        rows.append(Record(idx,-1,0,0,a,b,r,s,b and int(d)>=2,False,False))
    if not rows:
        raise ValueError('No rows.')
    return rows


def assign(rows,budget,rule):
    if budget<5 or budget%5:
        raise ValueError('Budget must be a positive multiple of five.')
    blocks=dict(queues(rows,budget))[rule]
    # Deterministic order for a fixed-capacity trial. Use coded indices alone.
    return [r.i for pool,n in blocks for r in pool[:n]]


if __name__=='__main__':
    if len(sys.argv)!=4 or sys.argv[3] not in {'open','flags','reserve_all','reserve_flags'}:
        raise SystemExit('usage: python3 assign.py features.csv 100 open|flags|reserve_all|reserve_flags')
    with open(sys.argv[1],newline='') as f:
        selected=assign(records(f),int(sys.argv[2]),sys.argv[3])
    print(*selected,sep='\n')

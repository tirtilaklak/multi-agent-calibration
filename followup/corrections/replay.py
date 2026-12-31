"""Equal-capacity replay. No review interventions or outcomes are observed."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple
import csv
import io

HERE=Path(__file__).resolve().parent
INPUT="aff4ccbefdecd7c328f62c66ee61e795fefa12647a09aa09f0a22d6f13af321f"
CUTS="b914fb67f502612b0f93c508b1fc05e4713f62f07bb8da442c4565781ab0cfec"


class Record(NamedTuple):
    i:int
    task:int
    missing:int
    invalid:int
    flag:bool
    early:bool
    final_h:float
    release_h:float
    changed:bool
    open_error:bool
    correction:bool


def read(path,digest):
    b=path.read_bytes()
    if sha256(b).hexdigest()!=digest:
        raise ValueError(path.name+' changed')
    return list(csv.DictReader(io.StringIO(b.decode())))


def classify(v,h,d,cuts):
    j=next((i for i in range(3) if v[i]!='-' and h[i]<cuts[i]),3)
    flag=v[-1]!='-' and h[-1]>=cuts[-1]
    return (flag,j<2,h[-1],h[j] if j<2 else 0,j<2 and d[j]>=2,
            flag and j==3 and v[-1]=='W',j<2 and v[j]=='W')


def load():
    ballots=read(HERE/'ballots.csv',INPUT)
    previous=read(HERE.parent/'history-check'/'results.csv',CUTS)
    for parser in ('strict','formatted'):
        for row in previous[:2]:
            cuts=tuple(float(row['cut'+str(i)]) for i in range(3))
            records=[]
            for r in ballots:
                if r['parser']!=parser:
                    continue
                h=tuple(float(r['h'+str(i)]) for i in range(3))
                d=int(r['d0']),int(r['d1'])
                records.append(Record(int(r['index']),int(r['task']),int(r['missing']),
                                      int(r['invalid']),*classify(r['votes'],h,d,cuts)))
            yield parser,row['rule'],records


def allocate(o,e,budget):
    earlier=min(e,budget//5)
    now=min(o,budget-earlier)
    return now,min(e,budget-now)


def counts(rows):
    return [len(rows),sum(r.open_error for r in rows),sum(r.correction for r in rows)]


def population(rows):
    return [sum(r.missing for r in rows),sum(r.invalid for r in rows),
            *counts([r for r in rows if r.flag and not r.early])[:2],
            sum(r.early and r.flag for r in rows),
            sum(r.correction and r.flag for r in rows),
            sum(r.early for r in rows),sum(r.correction for r in rows),
            sum(r.changed for r in rows),sum(r.correction and r.changed for r in rows)]


def queues(rows,budget):
    flags=sorted((r for r in rows if r.flag),key=lambda r:(-r.final_h,r.i))
    opened=[r for r in flags if not r.early]
    earlier=sorted((r for r in rows if r.early),key=lambda r:(-r.changed,-r.release_h,r.i))
    yield 'flags',[(flags,min(len(flags),budget))]
    yield 'open',[(opened,min(len(opened),budget))]
    for rule,candidates in [('reserve_flags',[r for r in earlier if r.flag]),('reserve_all',earlier)]:
        n,m=allocate(len(opened),len(candidates),budget)
        yield rule,[(opened,n),(candidates,m)]


def yield_for(groups):
    selected=[r for rows,n in groups for r in rows[:n]]
    if len({r.i for r in selected})!=len(selected):
        raise ValueError('duplicate selection')
    expected=[sum(Fraction(n*counts(pool)[j],len(pool)) for pool,n in groups if n)
              for j in (1,2)]
    return [len(selected),sum(r.early for r in selected),
            *counts(selected)[1:],*(f'{float(v):.6f}' for v in expected)]


def table(fields,records):
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(fields.split())
    w.writerows(records)
    return buf.getvalue().encode()


def build():
    pop=[]
    results=[]
    for parser,gate,rows in load():
        for task in ['all',0,1,2,3,4]:
            group=[r for r in rows if task=='all' or r.task==task]
            pop.append([parser,gate,task,len(group),*population(group)])
            remain=[r for r in rows if task=='all' or r.task!=task]
            for slots in ([100,50,200] if task=='all' else [100]):
                for rule,groups in queues(remain,slots):
                    results.append([parser,gate,'' if task=='all' else task,slots,rule,*yield_for(groups)])
    return {
        'population.csv':table('parser gate task n missing invalid open_flags wrong_open '
            'early_flags wrong_early_flagged early wrong_early two_dissent wrong_two_dissent',pop),
        'results.csv':table('parser gate omitted budget policy checked earlier_checks wrong_open '
            'wrong_early uniform_wrong_open uniform_wrong_early',results)}


if __name__=='__main__':
    for fn,content in build().items():
        if (HERE/fn).read_bytes()!=content:
            raise ValueError(fn+' differs')
    print('Verified 128 policy comparisons and 24 population rows.')

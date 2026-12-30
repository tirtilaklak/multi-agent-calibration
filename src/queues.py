"""Finite margins for review lists. Python 3.9+, standard library only."""
import csv
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def choices(n, rate):
    """Integer count consistent with a percentage shown to one decimal, ties in."""
    p = Fraction(rate)
    if n <= 0 or not 0 <= p <= 100:
        raise ValueError((n, rate))
    return [k for k in range(n+1) if abs(100*k-n*p)*20 <= n]


def count(n, rate):
    options = choices(n, rate)
    if len(options) != 1:
        raise ValueError((n, rate, options))
    return options[0]


def bounds(n, u, w, c, a, nonempty):
    """w,c are flagged counts, a counts all cases without unanimous agreement."""
    if min(n, u, w, c, a) < 0 or u > n or w+c+a > n:
        raise ValueError('incompatible margins')
    f = w+c
    # Possible places for a waiting case outside the flagged list.
    other = a if nonempty else n-f
    lo, hi = max(0, u-other), min(f, u)
    if lo > hi:
        raise ValueError('impossible allocation of unresolved cases')
    return dict(closed_min=f-hi, closed_max=f-lo, waiting_min=lo, waiting_max=hi,
                wrong_waiting_min=max(0, lo-c), wrong_waiting_max=min(w, hi))


def witnesses(n, u, w, c, a, nonempty):
    """Construct counts in four columns. Each endpoint is a separate table."""
    b = bounds(n, u, w, c, a, nonempty)
    cols = [w, c, a, n-w-c-a]
    for endpoint, live, bad in [('fewest_waiting', b['waiting_min'], b['wrong_waiting_min']),
                                ('most_waiting', b['waiting_max'], b['wrong_waiting_max'])]:
        other = min(a, u-live)
        row = [bad, live-bad, other, u-live-other]
        if sum(row) != u or (nonempty and row[3]) or any(x < 0 or x > y for x,y in zip(row,cols)):
            raise ArithmeticError('invalid witness')
        for name, cells in [('waiting',row),('resolved',[y-x for x,y in zip(row,cols)])]:
            yield dict(endpoint=endpoint, status=name, flagged_wrong=cells[0], flagged_correct=cells[1],
                       no_consensus=cells[2], unflagged_consensus=cells[3])


def switch(n, x, y):
    if not (0 <= x <= n and 0 <= y <= n):
        raise ValueError('invalid comparison')
    return dict(conformal=x, fixed=y, net=x-y, added_min=max(x-y,0),
                removed_min=max(y-x,0), changed_min=abs(x-y),
                changed_max=min(x+y,2*n-x-y))


def frontier(group):
    """If only the size of the still-waiting flagged list is recovered."""
    low = sum(r['waiting_min'] for r in group)
    high = sum(r['waiting_max'] for r in group)
    least = sum(r['wrong_waiting_min'] for r in group)
    most = sum(r['wrong_waiting_max'] for r in group)
    max_correct = sum(min(r['correct_flags'],r['waiting_max']) for r in group)
    min_correct = sum(max(0,r['waiting_min']-r['wrong_flags']) for r in group)
    for h in range(low,high+1):
        yield dict(waiting_flags=h,wrong_min=max(least,h-max_correct),wrong_max=min(most,h-min_correct))


def compute():
    tables = {k:[] for k in ('domains','witnesses','rounds','policies','summary')}
    with (ROOT/'data/margins.csv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=13 or len({(r['ensemble'],r['domain']) for r in rows})!=13:
        raise ValueError('expected 13 distinct strata')
    for r in rows:
        key = {k:r[k] for k in ('ensemble','domain')}
        n, wc, cc = [int(r[k]) for k in ('n','wrong','correct')]
        a = n-wc-cc
        w = count(wc,r['wrong_flag_pct'])
        c = count(cc,r['correct_flag_pct'])
        cr = r['cumulative_pct'].split()
        ar = r['new_accuracy_pct'].split()
        if len(cr)!=len(ar) or len(cr)!={'primary':4,'secondary':5}[r['ensemble']]:
            raise ValueError(key)
        u = n-count(n,cr[-1])
        # Eq. 7. Lower edge of the printed q interval; largest of 10 masses >= .1.
        ne = Fraction(r['q_final'])-Fraction(1,2000) >= Fraction(9,10)
        args = n,u,w,c,a,ne
        b = bounds(*args)
        tables['domains'].append(dict(**key,n=n,resolved=n-u,unresolved=u,wrong_flags=w,
                correct_flags=c,flags=w+c,no_consensus=a,empty_ruled_out=int(ne),**b))
        tables['witnesses'].extend(dict(**key,**x) for x in witnesses(*args))
        previous = 0
        for i, (p, q) in enumerate(zip(cr,ar)):
            cum = choices(n,p)
            end = cum[0] if len(cum)==1 else None
            delta = end-previous if end is not None and previous is not None else None
            if delta is not None and delta <= 0:
                raise ValueError(key)
            good = choices(delta,q) if delta else []
            err = delta-good[0] if len(good)==1 else None
            note = ('check cumulative' if end is None else 'missing previous' if previous is None
                    else 'check accuracy' if err is None else 'ok')
            tables['rounds'].append(dict(**key,round=i,cumulative=end,new=delta,new_errors=err,status=note))
            previous = end
        if r['ensemble']=='primary':
            for label,base,x in [('wrong',wc,w),('correct',cc,c)]:
                y = count(base,r['fixed_'+label+'_pct'])
                tables['policies'].append(dict(**key,truth=label,consensus=base,**switch(base,x,y)))
    for ens in ('primary','secondary'):
        group = [r for r in tables['domains'] if r['ensemble']==ens]
        sums = {k:sum(r[k] for r in group) for k in group[0] if k not in ('domain','ensemble','empty_ruled_out')}
        tables['summary'].append(dict(ensemble=ens,**sums,pooled_min=max(0,sums['flags']-sums['unresolved'])))
    tables['frontier']=[dict(ensemble=e,**item) for e in ('primary','secondary') for item in frontier([x for x in tables['domains'] if x['ensemble']==e])]
    return tables


def export(folder):
    tables = compute()
    folder.mkdir(exist_ok=True,parents=True)
    for k,rows in tables.items():
        with (folder/(k+'.csv')).open('w',newline='',encoding='utf8') as out:
            writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    for row in tables['summary']:
        print(row['ensemble'],row['flags'],'flags,',row['closed_min'],'to',row['closed_max'],'resolved')
    for r in tables['rounds']:
        if r['status']!='ok':
            print(r['ensemble'],r['domain'],r['round'],r['status'])


if __name__=='__main__':
    export(ROOT/'results')

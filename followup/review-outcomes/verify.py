"""Offline checks of aggregate arithmetic and allocation. Raw decisions remain local."""
from pathlib import Path
import csv, sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from review import ballots, queues, code, listed_options
from review import packets, contrasts, grade, parse, check, CHECKPOINTS, PAIRS, MODELS, ARMS


def read(name):
    return list(csv.DictReader((HERE/(name+'.csv')).read_text().splitlines()))


def index(name,fields,num):
    rows=read('results/'+name)
    d={tuple(r[f] for f in fields.split()):r for r in rows}
    check(len(d)==len(rows)==num,name+' coverage or duplicate')
    return d


def sample(b,*arms):
    return 'primary' if b<=100 else ('brackets' if 'terra_review' in arms else 'extension')


def integrity(r):
    val={k:int(r[k]) for k in ('n','net','corrected','introduced','abstained','changed_wrong',
        'right_before','right_after','earlier','pending','earlier_net','pending_net',
        'pending_introduced','earlier_introduced','pending_corrected','earlier_corrected',
        'pending_abstained','earlier_abstained')}
    check(all(v>=0 for k,v in val.items() if not k.endswith('net')),'negative count')
    check(val['net']==val['corrected']-val['introduced']==val['right_after']-val['right_before'],
          'score accounting')
    check(val['introduced']<=val['right_before'] and val['changed_wrong']+val['corrected']<=
          val['n']-val['right_before'] and val['earlier']+val['pending']==val['n'],'support')
    for k in ('net','corrected','introduced','abstained'):
        check(val[k]==val['pending_'+k]+val['earlier_'+k],'subgroup sum')
    for k in ('pending','earlier'):
        check(val[k+'_net']==val[k+'_corrected']-val[k+'_introduced'],'subgroup score')
    return val


def models(rows):
    p=index('policy','key model arm budget policy',608)
    pairs=index('comparisons','key model arm budget left right',912)
    match=index('matched','key left right budget policy',608)
    tasks=index('tasks','key model arm budget policy task',320)
    omitted=index('omit','key model arm budget omitted',80)
    unions=index('union','key model arm budget task',96)
    ex=index('exposures','budget policy',76)
    lookup={r.i:r for r in rows}
    for b in CHECKPOINTS:
        q=queues(rows,b)
        union=set().union(*q.values())
        for rule,ids in q.items():
            z=ex[str(b),rule]
            check(len(ids)==int(z['n']) and len(set(ids))==len(ids),'queue')
            for kind,field in [('pending','open_error'),('earlier','correction')]:
                before=int(z['archive_wrong_'+kind])
                check(before==sum(getattr(lookup[i],field) for i in ids),'archived error count')
                check(0<=before-int(z['source_wrong_'+kind])<=int(z['multiple_credit']),'extra credit')
        for key in ('archive','source'):
            for model in MODELS:
                for arm in ARMS:
                    tag=(key,model,arm,str(b))
                    stage=sample(b,model+'_'+arm)
                    scores={}
                    for rule,ids in q.items():
                        t=tag+(rule,)
                        r=p[t]
                        check(r['sample']==stage,'incorrect study label')
                        v=integrity(r)
                        scores[rule]=v
                        check(v['earlier']==sum(lookup[i].early for i in ids) and v['n']==len(ids),
                            'queue composition')
                        check(v['n']+int(r['unfilled'])==b and
                            float(r['net_per_100_scheduled'])==round(100*v['net']/b,6),'capacity')
                        z=ex[str(b),rule]
                        check(v['n']-v['right_before']==sum(int(z[key+'_wrong_'+k])
                            for k in ('pending','earlier')),'exposure grades')
                        if b<=100:
                            groups=[integrity(tasks[t+(str(i),)]) for i in range(5)]
                            check(all(sum(g[k] for g in groups)==n for k,n in v.items()),'task totals')
                            check(all(g['n']==sum(lookup[i].task==j for i in ids)
                                      for j,g in enumerate(groups)),'task count')
                    for l,r in PAIRS:
                        pair=pairs[tag+(l,r)]
                        check(pair['sample']==stage and int(pair['shared'])==len(set(q[l])&set(q[r])),'overlap')
                        check(all(int(pair[k])==n for k,n in contrasts(scores[l],scores[r]).items()),'net contrast')
                    if b<=100:
                        for j in range(5):
                            om=omitted[tag+(str(j),)]
                            kept=[]
                            for rule in ('reserve_all','open'):
                                t=tasks[tag+(rule,str(j))]
                                check(int(om[rule+'_n'])==b-int(t['n']),'omitted denominator')
                                kept.append(scores[rule]['net']-int(t['net']))
                            check(kept[0]-kept[1]==int(om['delta_no_refill']),'omission')
                    if b in (100,922):
                        total=integrity(unions[tag+('all',)])
                        groups=[integrity(unions[tag+(str(j),)]) for j in range(5)]
                        check(all(sum(g[k] for g in groups)==n for k,n in total.items()),'union')
                        check(total['n']==len(union) and (b==100 or total==scores['reserve_all']),'union size')
            for l,r in [('sol_review','sol_replace'),('terra_review','terra_replace'),
                        ('sol_review','terra_review'),('sol_replace','terra_replace')]:
                for rule,ids in q.items():
                    m=match[key,l,r,str(b),rule]
                    a,c=(p[(key,*k.split('_'),str(b),rule)] for k in (l,r))
                    d=int(m['left_only_right'])-int(m['right_only_right'])
                    check(d==int(m['delta_net'])==int(a['net'])-int(c['net']),'paired final score')
                    check(m['sample']==sample(b,l,r) and int(m['n'])==len(ids) and
                          sum(int(m[k]) for k in ('same_answer','left_only_right','right_only_right'))
                          <=len(ids),'paired counts')
    for key,expected in [('archive',(-5,23,22)),('source',(-6,30,29))]:
        for j,m in enumerate(MODELS):
            a=(key,m,'review','100')
            check(int(p[a+('open',)]['net'])==expected[j+1] and
                  int(pairs[a+('reserve_all','open')]['net'])==expected[0],'headline')


def option_validation():
    base='Choose one.\nOptions:\n(A) first\n(B) second'
    # A reference to (C) in the stem or option text must never create a third choice.
    for prompt in ('The diagram marks a point (C). '+base,'(C) marks a point.\n'+base,
                   base+' refers to (C)'):
        key=dict(options=listed_options(prompt),proposal='A',truth='A')
        for arm in ARMS:
            prefix=code(1,arm)+' '
            for letter in 'AB?':
                check(parse(prefix+letter,[1],arm,{1:key})=={1:letter},'valid choice rejected')
            try:
                parse(prefix+'C',[1],arm,{1:key})
            except ValueError:
                continue
            raise ValueError('unlisted option accepted')
    check(listed_options(base+'\n(C) third')=='ABC','listed option missing')
    for bad in (base.replace('Options:\n',''),base+'\nOptions:',base+'\n(A) repeated',
                base+'\n(D) skipped',base+'\n(C) ',base+'\nextra text','Options:\n(A) first'):
        try:
            listed_options(bad)
        except ValueError:
            continue
        raise ValueError('malformed option list accepted')


def validation(rows):
    option_validation()
    manifest=read('packets')
    groups=packets(rows)
    check({r['batch']:int(r['n']) for r in manifest}=={arm+str(j):len(g) for arm in ARMS
        for j,g in enumerate(groups,1)},'manifest')
    v=index('validation','model batch',40)
    for (m,b),r in v.items():
        check(m in MODELS and b in {x['batch'] for x in manifest},'invalid packet')
        check(int(r['expected'])==int(next(x['n'] for x in manifest if x['batch']==b)),'packet size')
        bad=(m,b)==('terra','review9')
        check(int(r['valid_under_plan'])==(0 if bad else int(r['expected'])) and bool(r['issues'])==bad,
            'invalid response status')
    key=dict(options='AB',proposal='B',truth='A')
    check([grade(key,k)['net'] for k in 'AB?']==[1,0,0] and
          grade(dict(key,proposal='A'),'B')['net']==-1 and grade(key,'A',{'A','B'})['net']==0,
          'test grades')
    check(grade(key, 'A', set())['net'] == 0, 'empty accepted set')
    k=code(1,'review')
    for bad in ('','['+k+'] A',k+' A\n'+k+' A',k+' X',k+'  A',k+' (A)'):
        try:
            parse(bad,[1],'review',{1:key})
        except ValueError:
            continue
        raise ValueError('invalid format accepted')
    check(parse(k+' ?',[1],'review',{1:key})=={1:'?'},'abstention')


def human():
    c=read('results/human_consultant')
    for k in ('n','wrong_to_right','right_to_wrong','correct_positions','incorrect_positions','net'):
        check(int(c[0][k])==sum(int(x[k]) for x in c[1:]),'consultant subtotal')
    for x in c:
        check(int(x['net'])==int(x['wrong_to_right'])-int(x['right_to_wrong']) and
              float(x['net_per_100'])==round(100*int(x['net'])/int(x['n']),4),'consultant changes')
    check(tuple(int(c[0][k]) for k in ('judges','questions','n','net'))==(21,47,477,136),'consultant totals')
    for x in read('results/human_submission_gaps'):
        check(float(x['net_per_inter_submission_hour'])==round(
            3600*int(x['net'])/float(x['elapsed_gap_seconds']),4),'gap calculation')
    for x in read('results/human_replacement'):
        check(abs(float(x['net_per_100'])-float(x['fixes_per_100'])+float(x['introductions_per_100']))<0.00016,
              'replacement changes')
        check(abs(36*float(x['net_per_100'])/float(x['mean_seconds'])-float(x['net_per_replacement_hour']))<0.00016,
              'elapsed rate')
    r=read('results/human_checks')[0]
    check(sum(int(x['observations']) for x in read('results/human_durations'))==
          int(r['source'])-int(r['catch'])-int(r['no_choice'])==13126,'timed records')


if __name__=='__main__':
    rows=ballots()
    validation(rows)
    models(rows)
    human()
    print('Verified packet accounting, allocation, 608 policy rows, 912 policy contrasts and human summary arithmetic.')

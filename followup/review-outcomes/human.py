"""Secondary analysis of two external QuALITY archives. Local-only, aggregate data outputs."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime
from hashlib import sha256
import argparse, csv, io, json, math, random, statistics as stats, sys, zipfile
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
UCL='https://media.githubusercontent.com/media/ucl-dark/llm_debate/f9c71d16e08bac1d30757511c5c7d231f34b4afc/data/llm_debate_dataset.zip'
NYU='https://raw.githubusercontent.com/nyu-mll/single_turn_debate/ba09c9fdfc2471593a0a39b8a5594bd1a5e785be/argument_judging_data/final_data/full_final_results.csv'
UCL_SHA='10758cec77a49e0da398f88eee017010cc61a658c9201beb3f68de6bd2636b80'
NYU_SHA='b2dfae48dce1ae81e4d42059657c84b5504888ef8767b1d971b7ae023add19c3'
REPLICATES=2000

def check(value):
    if not value:
        raise ValueError('data consistency check failed')

def load(name,url,sha):
    path=args.folder/name
    if not path.is_file() and args.fetch:
        data=urlopen(url,timeout=120).read(60_000_000)
        check(sha256(data).hexdigest()==sha)
        path.parent.mkdir(exist_ok=True,mode=0o700)
        with path.open('xb') as f:
            f.write(data)
    check(sha256(path.read_bytes()).hexdigest()==sha)
    return path

def write(name,data):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    check(buf.getvalue().encode()==(ROOT/'results'/(name+'.csv')).read_bytes())


def delta(initial,final):
    return int(final)-int(initial)

def clustered(bygroup):
    """Resample whole clusters. Intervals condition on the other observed dimension."""
    rng=random.Random(253627)
    sums=list(bygroup.values())
    vals=[]
    for k in range(REPLICATES):
        choices=rng.choices(sums,k=len(sums))
        vals.append(sum(x[0] for x in choices)/sum(x[1] for x in choices))
    vals.sort()
    return round(vals[49],4),round(vals[1949],4)

def ucl():
    csv.field_size_limit(2000000)
    data=[]
    with zipfile.ZipFile(load('llm_debate_dataset.zip',UCL,UCL_SHA)) as z:
        with z.open('llm_debate_dataset/llm_debate_human_judge_dataset.csv') as f:
            for row in csv.DictReader(io.TextIOWrapper(f,encoding='utf-8')):
                keep={k:row[k] for k in ('debate_id','judge_id','question','experiment_name','interactive_judge',
                    'debate_method','consultant_type','judgement_time','correct')}
                keep['time']=datetime.fromisoformat(row['judgement_time'])
                if row['experiment_name']=='Experiment 8':
                    check(row['turns_used']=='3' and row['correct'] in ('True','False'))
                    check(float(row['confidence_correct'])!=50 and
                        (float(row['confidence_correct'])>50)==(row['correct']=='True'))
                    t=json.loads(row['transcript'])
                    check(len(t['rounds'])==3)
                    if row['debate_method']=='consultancy':
                        check(row['consultant_type'] in ('correct','incorrect'))
                        alt={'correct':'incorrect','incorrect':'correct'}[row['consultant_type']]
                        check(all(turn[row['consultant_type']] and not turn[alt] for turn in t['rounds']))
                        keep['net']=delta(row['consultant_type']=='correct',row['correct']=='True')
                data.append(keep)
    check(len(data)==6471 and len(set(r['debate_id'] for r in data))==len(data))
    prev={}
    for r in sorted(data,key=lambda x:x['time']):
        t=prev.get(r['judge_id'])
        if t is not None:
            sec=(r['time']-t['time']).total_seconds()
            check(sec>0)
            # A prior submission in this experiment is required. Do not cross experiments.
            if t['experiment_name']==r['experiment_name']:
                r['gap']=sec
        prev[r['judge_id']]=r
    hold=[r for r in data if r['experiment_name']=='Experiment 8']
    check(len(hold)==953 and len(set((r['question'],r['judge_id']) for r in hold))==953)
    check(max(r['time'].date().isoformat() for r in hold)<='2024-01-24')
    results=[];timing=[]
    for mode in ('all','static','interactive'):
        cases=[r for r in hold if r['debate_method']=='consultancy' and
               (mode=='all' or (mode=='interactive')==(r['interactive_judge']=='True'))]
        def totals(cases):
            return dict(n=len(cases),judges=len({r['judge_id'] for r in cases}),
                questions=len({r['question'] for r in cases}),
                incorrect_positions=sum(r['consultant_type']=='incorrect' for r in cases),
                correct_positions=sum(r['consultant_type']=='correct' for r in cases),
                wrong_to_right=sum(r['net']==1 for r in cases),right_to_wrong=sum(r['net']==-1 for r in cases),
                net=sum(r['net'] for r in cases))
        counts=totals(cases)
        check(counts['net']==sum(r['correct']=='True' for r in cases)-counts['correct_positions'])
        a=counts['wrong_to_right']/counts['incorrect_positions']
        b=counts['right_to_wrong']/counts['correct_positions']
        entry=dict(mode=mode,**counts,net_per_100=round(100*counts['net']/counts['n'],4),
                    crossover_wrong_share_if_rates_constant=round(b/(a+b),6))
        for var in ('question','judge_id'):
            buckets=defaultdict(lambda:[0,0])
            for r in cases:
                buckets[r[var]][0]+=100*r['net']
                buckets[r[var]][1]+=1
            lo,hi=clustered(buckets)
            entry[var+'_p025']=lo
            entry[var+'_p975']=hi
        results.append(entry)
        for limit in (300,600,1200,1800,None):
            known=[r for r in cases if 'gap' in r]
            used=[r for r in known if limit is None or r['gap']<=limit]
            m=totals(used)
            elapsed=sum(r['gap'] for r in used)
            timing.append(dict(mode=mode,gap_cap_seconds=limit if limit else 'none',
                no_predecessor_in_experiment=len(cases)-len(known),longer_intervals_excluded=len(known)-len(used),
                **m,elapsed_gap_seconds=round(elapsed,6),
                net_per_inter_submission_hour=round(3600*m['net']/elapsed,4)))
    write('human_consultant',results)
    write('human_submission_gaps',timing)
    print(results[0])

def cleaned(s):
    # Preserve byte differences between the exported fields and normalize two known encodings.
    return s.replace('\xef\xbf\xbd','<U+FFFD>').replace('\xe2\x80\x94','\x97')

def nyu():
    data=defaultdict(list)
    excluded=Counter()
    with load('final.csv',NYU,NYU_SHA).open(encoding='latin1',newline='') as f:
        for r in csv.DictReader(f):
            excluded['source']+=1
            if r['question_id'].startswith('ct_'):
                excluded['catch']+=1
                continue
            check(r['corr'] in ('1','2') and r['mode'] in ('p','ps','psa'))
            check(r['ans'+r['corr']]=='TRUE' and r['ans'+str(3-int(r['corr']))]=='FALSE')
            ticket=(r['passage_id'],r['question_id'])
            data[ticket].append(r)
            if r['choice_number']=='NA':
                excluded['no_choice']+=1
                continue
            pick=r['choice_number']
            check(pick in ('1','2'))
            text=r['chosen_answer_text']; actual=r['ans'+pick+'_text']
            excluded['encoding_differences']+=text!=actual
            check(cleaned(text)==cleaned(actual))
            r['right']=pick==r['corr']
            r['timer']=int(r['hit_end_timestamp'])-int(r['timer_start_timestamp'])
            r['total']=int(r['hit_end_timestamp'])-int(r['hit_start_timestamp'])
            check(0<r['timer']<=r['total'])
    check(len(data)==1472)
    for g in data.values():
        check(len({r['question_text'] for r in g})==1 and len({r['anonid'] for r in g})==len(g))
        for opt in ('TRUE','FALSE'):
            check(len({r['ans'+('1' if r['ans1']==opt else '2')+'_text'] for r in g})==1)
    counts=[];out=[]
    for mode in ('p','ps','psa'):
        obs=[r for g in data.values() for r in g if r['mode']==mode and 'right' in r]
        counts.append(dict(condition=mode,observations=len(obs),workers=len({r['anonid'] for r in obs}),
            correct=sum(r['right'] for r in obs),over_90_seconds=sum(r['timer']>90 for r in obs),
            mean_open_to_submit=round(stats.mean(r['timer'] for r in obs),4),
            median_open_to_submit=stats.median(r['timer'] for r in obs),
            mean_hit_to_submit=round(stats.mean(r['total'] for r in obs),4)))
    for mode in ('psa','ps'):
        byq=[]
        for q,group in data.items():
            first=[r for r in group if r['mode']=='p' and 'right' in r]
            second=[r for r in group if r['mode']==mode and 'right' in r]
            if not first or not second:
                continue
            # Equal weight per question. Average over the cross product, never treat pairs as independent.
            a=stats.mean(r['right'] for r in first)
            b=stats.mean(r['right'] for r in second)
            gains=(1-a)*b
            losses=a*(1-b)
            check(math.isclose(gains-losses,b-a,abs_tol=1e-10))
            byq.append(dict(passage=q[0],nr_first=len(first),nr_second=len(second),pairs=len(first)*len(second),
                corrected=gains,introduced=losses,net=b-a,
                open_seconds=stats.mean(r['timer'] for r in second),
                hit_seconds=stats.mean(r['total'] for r in second),
                bounded_seconds=stats.mean(min(90,r['timer']) for r in second)))
        for sub,cohort in [('available',byq),('three_each',[r for r in byq if r['pairs']==9])]:
            for clock in ('open_seconds','hit_seconds','bounded_seconds'):
                n=len(cohort)
                buckets=defaultdict(lambda:[0,0])
                for r in cohort:
                    buckets[r['passage']][0]+=3600*r['net']
                    buckets[r['passage']][1]+=r[clock]
                low,high=clustered(buckets)
                elapsed=sum(r[clock] for r in cohort)
                net=sum(r['net'] for r in cohort)
                out.append(dict(replacement=mode,sample=sub,clock=clock,
                    passages=len(buckets),questions=n,first_answers=sum(r['nr_first'] for r in cohort),
                    replacement_answers=sum(r['nr_second'] for r in cohort),
                    pairings=sum(r['pairs'] for r in cohort),
                    fixes_per_100=round(100*sum(r['corrected'] for r in cohort)/n,4),
                    introductions_per_100=round(100*sum(r['introduced'] for r in cohort)/n,4),
                    net_per_100=round(100*net/n,4),mean_seconds=round(elapsed/n,4),
                    net_per_replacement_hour=round(3600*net/elapsed,4),passage_p025=low,passage_p975=high))
    print(excluded,counts,out[0],sep='\n')
    write('human_replacement',out)
    write('human_durations',counts)
    write('human_checks',[dict(excluded)])

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path,help='Data directory outside the checkout')
    cli.add_argument('--fetch',action='store_true',help='Download the two pinned public archives if absent')
    args=cli.parse_args()
    check(not args.folder.resolve().is_relative_to(ROOT.parent.parent))
    ucl()
    nyu()
    print('Verified all human evidence tables.')

"""Verify matching through three public releases. No question text or answer key is written."""
from pathlib import Path
from collections import Counter
import argparse, json, re, sys
from urllib.request import urlopen
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from review import listed_options, ballots, check, digest, material, queues, table, CHECKPOINTS

GOOGLE='https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/bigbench/benchmark_tasks/geometric_shapes/task.json'
BBH='https://raw.githubusercontent.com/suzgunmirac/BIG-Bench-Hard/9ee07bd481feebf959a6b59d61ea57bdcf30964d/bbh/geometric_shapes.json'
GOOGLE_SHA='39d326b8b77194140b7dce26eda153e33724edec45bc01893046671d35aaf21e'
BBH_SHA='07be68a124420caa2ebc0b2c858ad79fc55c5c8806170e496e1e17ebfb11f31c'


def get(path, url, sha):
    raw=path.read_bytes() if path else urlopen(url,timeout=90).read(500000)
    check(digest(raw)==sha,'Unexpected upstream digest')
    return json.loads(raw)['examples']


def credited(archive, google=None, bbh=None):
    original=get(google, GOOGLE, GOOGLE_SHA)
    shortened=get(bbh, BBH, BBH_SHA)
    scores={}
    for row in original:
        stem=row['input'].strip()
        check(stem not in scores or scores[stem]==row['target_scores'],'Conflicting stems')
        scores[stem]=row['target_scores']
    selected={r['input'].strip():r['target'] for r in shortened}
    check((len(original),len(scores),len(shortened),len(selected))==(360,359,250,250),'Source counts')
    result={}
    seen=set()
    multi=Counter()
    for i,r in enumerate(archive):
        if r['bbh_subset']!='geometric_shapes':
            continue
        prompt=r['prompt'].strip()
        check(prompt not in seen and selected[prompt]==r['answer'],'Mismatch between BBH and SAUCE')
        seen.add(prompt)
        labels = listed_options(prompt)
        lines = prompt.splitlines()
        split_at = lines.index('Options:')
        stem = '\n'.join(lines[:split_at])
        options = '\n'.join(lines[split_at+1:])
        weights=scores[stem.strip()]
        opts=dict(re.findall(r'^\(([A-Z])\) (.+)$',options,re.M))
        check(''.join(opts) == labels, 'Inconsistent option labels')
        check(len(weights)==len(opts) and set(opts.values())==set(weights),'Choice mismatch')
        check(set(weights.values())=={0,1},'Unexpected score')
        result[i]={letter for letter,opt in opts.items() if weights[opt]==1}
        check(r['answer'][1] in result[i], 'Downstream answer lacks credit')
        if len(result[i])>1:
            multi[tuple(sorted(opts[k] for k in result[i]))]+=1
    check(len(seen)==250 and multi=={('circle','ellipse'):25,('rectangle','trapezoid'):25},
          'Unexpected number of multiple-credit choices')
    return result


def exposures(rows,keys,credit):
    output=[]
    early={r.i for r in rows if r.early}
    for b in CHECKPOINTS:
        for policy,ids in queues(rows,b).items():
            rec=dict(budget=b,policy=policy,n=len(ids),multiple_credit=sum(len(credit.get(i,()))>1 for i in ids))
            for subgroup,sl in [('pending',[i for i in ids if i not in early]),('earlier',[i for i in ids if i in early])]:
                rec['archive_wrong_'+subgroup]=sum(keys[i]['proposal']!=keys[i]['truth'] for i in sl)
                rec['source_wrong_'+subgroup]=sum(keys[i]['proposal'] not in credit.get(i,{keys[i]['truth']}) for i in sl)
            output.append(rec)
    return output


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive',type=Path)
    cli.add_argument('--sources',nargs=2,type=Path,metavar=('GOOGLE','BBH'))
    args=cli.parse_args()
    rows=ballots()
    archive,keys=material(args.archive, rows)
    answers=credited(archive,*(args.sources or []))
    check(table(exposures(rows,keys,answers))==(HERE/'results/exposures.csv').read_bytes(),'Exposure mismatch')
    print('Matched all 250 geometry questions, 50 with two credited choices. Verified 76 selections.')

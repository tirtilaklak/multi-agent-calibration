"""Compute net outcomes from local replies without disclosing the answer texts."""
from pathlib import Path
from fractions import Fraction as F
import csv, sys
if not __debug__ or len(sys.argv)!=5:
    raise ValueError("Use python3.11 -IB refill.py debates.gz shapes.json bbh.json answers_directory")
debates,shapes,bbh,answers=map(Path,sys.argv[1:])
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
import review as rv,geometry
rows=rv.ballots()
arc,keys=rv.material(debates,rows)
credits=geometry.credited(arc,shapes,bbh)

rounds={}
for n,g in enumerate(rv.packets(rows),1):
 text=(answers/f'review{n}.txt').read_text(encoding='utf-8')
 rounds.update(rv.parse(text,g,'review',keys))
assert len(rounds)==len(keys)==922
result=[];aggs=[]
for kind in ['archive','source']:
 vals={i:rv.grade(keys[i],rounds[i],credits.get(i) if kind=='source'else None)['net'] for i in rounds}
 for omit in [None,*range(5)]:
  left=[r for r in rows if r.task!=omit]
  queues=rv.queues(left,100)
  pending=sorted((r for r in left if r.flag and not r.early),key=lambda r:(-r.final_h,r.i))
  earlier=sorted((r for r in left if r.early),key=lambda r:(-r.changed,-r.release_h,r.i))
  assert queues['open']==[r.i for r in pending[:100]]
  assert queues['reserve_all']==[r.i for r in pending[:80]+earlier[:20]]
  def total(seq):return sum(vals[r.i] for r in seq)
  def count(seq,a):
   return sum(vals[r.i]==a for r in seq)
  groups={'first80':pending[:80],'next20':pending[80:100],'later':pending[100:],'early20':earlier[:20]}
  for label,seq in groups.items():aggs.append(dict(key=kind,omitted='none'if omit==None else rv.rebuild.TASKS[omit],group=label,n=len(seq),fixes=count(seq,1),harms=count(seq,-1)))
  ranked=total(pending[:100]);reserve=total(pending[:80]+earlier[:20]);u=100*F(total(pending),len(pending))
  assert ranked-reserve==total(pending[80:100])-total(earlier[:20])

  result.append(dict(key=kind,omitted='none'if omit==None else rv.rebuild.TASKS[omit],pending=len(pending),ranked_net=ranked,reserved_net=reserve,lead=ranked-reserve,uniform_mean=round(float(u),6)))

for records in (result,aggs):
    writer=csv.DictWriter(sys.stdout,fieldnames=records[0].keys(),lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)

"""Test allocation and independently reconstruct the scores using disjoint sets."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import replay
from rebuild import parse


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def separate(parser,gate):
    # Form the sets before scoring. Do not reuse the main code's release or queue logic.
    cuts=next(r for r in read('../history-check/results.csv')
              if r['sample']=='all' and r['cal_fold']=='0' and r['percent']=='5' and r['rule']==gate)
    data={int(r['index']):r for r in read('ballots.csv') if r['parser']==parser}
    unanimous=[{i for i,x in data.items() if x['votes'][t]!='-'}for t in range(3)]
    approved=[{i for i in votes if float(data[i]['h'+str(t)])<float(cuts['cut'+str(t)])}
              for t,votes in enumerate(unanimous)]
    old=approved[0]|approved[1]
    flags=unanimous[2]-approved[2]
    open_=flags-old
    first={i:0 if i in approved[0] else 1 for i in old}
    earlier_errors={i for i in old if data[i]['votes'][first[i]]=='W'}
    pending_errors={i for i in open_ if data[i]['votes'][2]=='W'}
    now=sorted(flags,key=lambda i:(float(data[i]['h2']),-i),reverse=True)
    prev=sorted(old,key=lambda i:(int(data[i]['d'+str(first[i])])>1,
                     float(data[i]['h'+str(first[i])]),-i),reverse=True)
    return data,now,prev,pending_errors,earlier_errors


class Tests(unittest.TestCase):
    def test_record(self):
        for line in (HERE/'record.txt').read_text().splitlines()[1::2]:
            digest,p=line.split()
            self.assertEqual(sha256((HERE/p).read_bytes()).hexdigest(),digest)

    def test_budget(self):
        for a in range(11):
            for b in range(11):
                for n in (5,10,15,20):
                    x,y=replay.allocate(a,b,n)
                    self.assertLessEqual(x,a)
                    self.assertLessEqual(y,b)
                    self.assertEqual(x+y,min(a+b,n))
                    if a>=n*4//5 and b>=n//5:
                        self.assertEqual(y,n//5)

    def test_parser(self):
        for s in ('','AA','(B)',None,'Z',r'\text{Alice}'):
            self.assertIsNone(parse(s,list('AB'),True))
        self.assertEqual(parse(r'\text{B}',list('AB'),True),'B')
        self.assertIsNone(parse(r'\text{B}',list('AB'),False))

    def test_no_gold_selection(self):
        for _,_,rows in replay.load():
            def ids(data):
                return [[r.i for pool,t in blocks for r in pool[:t]]
                        for _,blocks in replay.queues(data,100)]
            self.assertEqual(ids(rows),ids([r._replace(open_error=not r.open_error,
                            correction=not r.correction) for r in reversed(rows)]))

    def test_tie_and_dissent(self):
        cuts=(.5,.5,.5)
        h=(.5,.4,.8)
        self.assertEqual(replay.classify('CW-',h,(0,2),cuts),
                         (False,True,.8,.4,True,False,True))
        self.assertEqual(replay.classify('C-W',(.5,.5,.5),(0,-1),cuts),
                         (True,False,.5,0,False,True,False))

    def test_tables(self):
        result=replay.build()
        for name,table in result.items():
            self.assertEqual((HERE/name).read_bytes(),table)
        rows=read('results.csv')
        self.assertEqual(len(rows),128)
        for parser in ('strict','formatted'):
            for gate in ('round','path'):
                data,now,prev,pending,old=separate(parser,gate)
                early=set(prev)
                flags=set(now)
                for row in rows:
                    if (row['parser'],row['gate'])!=(parser,gate):
                        continue
                    policy=row['policy']
                    n=int(row['budget'])
                    allowed={i for i in data if data[i]['task']!=row['omitted']}
                    p=[i for i in now if i in allowed and (policy=='flags' or i not in early)]
                    q=[i for i in prev if i in allowed and (policy=='reserve_all'
                       or (policy=='reserve_flags' and i in flags))]
                    # Reserve exactly n/5 if possible. Otherwise spill back to the nonempty queue.
                    z=min(len(q),max(n//5,n-len(p))) if q else 0
                    t=min(len(p),n-z)
                    selected=set(p[:t]+q[:z])
                    for key,targets in [('wrong_open',pending),('wrong_early',old)]:
                        self.assertEqual(int(row[key]),len(selected&targets))
                        u=sum(m*len(set(s)&targets)/len(s)for s,m in [(p,t),(q,z)]if s)
                        self.assertAlmostEqual(float(row['uniform_'+key]),u,delta=.00000051)
                    self.assertEqual(len(selected),n)
                    self.assertEqual(int(row['earlier_checks']),len(early&selected))

    def test_anonymous_order(self):
        from assign import records,assign,HEADER
        from io import StringIO
        for parser,gate,rows in replay.load():
            fields=[','.join(HEADER)]
            for r in rows:
                fields.append(','.join(map(str,[r.i,int(r.flag),int(r.early),r.final_h,
                         r.release_h if r.early else '',2*int(r.changed) if r.early else ''])))
            data=records(StringIO('\n'.join(fields)))
            for policy,blocks in replay.queues(rows,100):
                self.assertEqual(assign(data,100,policy),[r.i for g,n in blocks for r in g[:n]])
        for body in ['3,1,0,nan,,','1,1,0,0,,\n1,1,1,1,1,2','1,0,0,0,0,0','1,0,1,0,0,-1']:
            with self.assertRaises(ValueError):
                records(StringIO(','.join(HEADER)+'\n'+body))

if __name__=='__main__':
    unittest.main()

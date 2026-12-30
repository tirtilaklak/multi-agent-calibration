import unittest
import csv
import tempfile
from pathlib import Path
from itertools import product
from src.queues import bounds, choices, count, compute, export, switch, witnesses, ROOT
from src.trace import audit

class Check(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(choices(2000,'0.1'),[1,2,3])
        self.assertEqual(count(566,'78.8'),446)
        for n,x in [(551,'5.5'),(409,'31.6'),(245,'97.5'),(2000,'0.1')]:
            with self.assertRaises(ValueError): count(n,x)

    def test_exhaustive(self):
        # Enumerate waiting counts in all four cells independently of formula.
        for w,c,a,b in product(range(8),repeat=4):
            n=w+c+a+b
            if n>7: continue
            for ne in (True,False):
                cells=list(product(range(w+1),range(c+1),range(a+1),range(1 if ne else b+1)))
                for u in range(n+1):
                    args=n,u,w,c,a,ne
                    available=[r for r in cells if sum(r)==u]
                    if not available:
                        with self.assertRaises(ValueError): bounds(*args)
                        continue
                    actual=bounds(*args)
                    for k,x in [('waiting',[r[0]+r[1] for r in available]),
                                ('closed',[w+c-r[0]-r[1] for r in available]),
                                ('wrong_waiting',[r[0] for r in available])]:
                        self.assertEqual((actual[k+'_min'],actual[k+'_max']),(min(x),max(x)))
                    rows=list(witnesses(*args))
                    for i in (0,2):
                        left=tuple(list(rows[i].values())[2:])
                        right=tuple(list(rows[i+1].values())[2:])
                        self.assertIn(left,available)
                        self.assertEqual(tuple(x+y for x,y in zip(left,right)),(w,c,a,b))
                        side='min' if i==0 else 'max'
                        self.assertEqual(left[0],actual['wrong_waiting_'+side])
                        self.assertEqual(sum(left[:2]),actual['waiting_'+side])

    def test_release(self):
        tables=compute()
        self.assertEqual([(r['flags'],r['pooled_min'],r['closed_min'],r['closed_max']) for r in tables['summary']],
                         [(1577,53,89,193),(987,80,88,164)])
        self.assertEqual(len([r for r in tables['rounds'] if r['status']!='ok']),5)
        p=tables['policies']
        self.assertEqual([sum(r[k] for r in p) for k in ['net','changed_min','added_min','removed_min']],[191,325,258,67])
        math=[r['new_errors'] for r in tables['rounds'] if r['domain']=='Math' and r['ensemble']=='primary']
        self.assertEqual(math,[18,14,4,0])
        with tempfile.TemporaryDirectory() as d:
            export(Path(d))
            for name in tables:
                self.assertEqual((Path(d)/(name+'.csv')).read_bytes(),(ROOT/'results'/(name+'.csv')).read_bytes())

    def test_lists(self):
        for n in range(7):
            sets=[set(i for i in range(n) if j>>i&1) for j in range(2**n)]
            for a,b in product(range(n+1),repeat=2):
                change=[len(s^t) for s in sets if len(s)==a for t in sets if len(t)==b]
                value=switch(n,a,b)
                self.assertEqual((min(change),max(change)),(value['changed_min'],value['changed_max']))

    def test_actions(self):
        def pair(s,t,un=True):
            return [dict(run='A',domain='d',case='x',round=i,set_size=v,unanimous=un)
                    for i,v in enumerate((s,t))]
        for s,t,un,expected in [(1,2,True,'already_closed'),(2,1,True,'resolve_now'),
                                (3,2,False,'review'),(0,0,True,'manual_anomaly')]:
            r=list(audit(pair(s,t,un)[::-1],1))[0]
            self.assertEqual(r['action'],expected)
            self.assertEqual(r['flag_after_close'],s==1)
        x=pair(1,2)
        for bad in [[],x+x,x[:1],[x[0],dict(x[1],set_size=-1)], [x[0],dict(x[1],unanimous='no')]]:
            with self.assertRaises(ValueError): list(audit(bad,1))

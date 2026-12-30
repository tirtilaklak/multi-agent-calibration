"""Independently convolve attainable pairs without using the allocation formula."""
from unittest import TestCase
from src.queues import compute

class Joint(TestCase):
    def test_reachable_counts(self):
        data=compute()
        for ens in ('primary','secondary'):
            # bit i records an attainable number i of wrong flagged agreements
            possible={0:1}
            for r in data['domains']:
                if r['ensemble']!=ens: continue
                w,c,u=(r[k] for k in ('wrong_flags','correct_flags','unresolved'))
                other=r['no_consensus'] if r['empty_ruled_out'] else r['n']-w-c
                new={}
                for i in range(w+1):
                    for j in range(c+1):
                        if not 0<=u-i-j<=other: continue
                        for h,mask in possible.items():
                            new[h+i+j]=new.get(h+i+j,0)|(mask<<i)
                possible=new
            expected={r['waiting_flags']: (1<<(r['wrong_max']+1))-(1<<r['wrong_min'])
                      for r in data['frontier'] if r['ensemble']==ens}
            self.assertEqual(possible,expected)

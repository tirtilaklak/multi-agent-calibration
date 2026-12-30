from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.queues import ROOT, switch
from src.thresholds import build, changes, export, inclusion


class ThresholdTest(unittest.TestCase):
    def test_budget(self):
        rows = build()
        self.assertEqual(len(rows), 16)
        for grade, totals in [('wrong', [465, 467, 39, 37]),
                              ('correct', [921, 1149, 326, 98])]:
            values = [sum(r[k] for r in rows if r['truth'] == grade)
                      for k in ('fixed', 'top1', 'top1_in', 'top1_out')]
            self.assertEqual(values, totals)
        self.assertEqual([sum(r[k] for r in rows) for k in
                          ('multi_min', 'multi_ceiling_counts', 'multi_ceiling_scores')],
                         [325, 1583, 1319])
        self.assertEqual([r['domain'] for r in rows if r['truth'] == 'wrong' and
                          r['inclusion'] != 'undetermined'], ['Engineering','Law','Math'])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'thresholds.csv'
            export(rows, path)
            self.assertEqual(path.read_bytes(), (ROOT/'results/thresholds.csv').read_bytes())

    def test_equalities(self):
        self.assertEqual(inclusion('.950', rounding=0), 'undetermined')
        self.assertEqual(inclusion('.9495'), 'undetermined')
        self.assertEqual(inclusion('.9494'), 'set_subset')
        self.assertEqual(inclusion('.995'), 'fixed_subset')
        self.assertEqual(inclusion('.9949'), 'undetermined')
        # Exactly .95 acts, even with two retained options at cutoff .05.
        self.assertEqual(inclusion(Q(179,180), rounding=0), 'fixed_subset')

    def test_small_vectors(self):
        for k in (2, 3, 4):
            for masses in combinations_with_replacement(range(13), k):
                if sum(masses) != 12:
                    continue
                for gate, cutoff in product(range(1,12), range(13)):
                    relation = inclusion(1-Q(cutoff,12), k, Q(gate,12), 0)
                    multi = masses[-2] >= cutoff
                    fixed = masses[-1] < gate
                    if relation == 'fixed_subset':
                        self.assertFalse(fixed and not multi)
                    if relation == 'set_subset':
                        self.assertFalse(multi and not fixed)

    def test_same_score_and_ties(self):
        for scores in product(range(4), repeat=4):
            for t in range(4):
                a = {i for i, m in enumerate(scores) if m < 2}
                b = {i for i, m in enumerate(scores) if m < t}
                self.assertEqual(len(a ^ b), abs(len(a)-len(b)))

    def test_inconsistent_input(self):
        rows = [dict(domain='A', truth=g, consensus=10, **switch(10,2,3))
                for g in ('wrong','correct')]
        with self.assertRaisesRegex(ValueError, 'opposite'):
            changes(rows, {'A':'.99'}, {'A':{'wrong_pct':'20','correct_pct':'40'}})
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            changes(rows, {'A':'.995'}, {'A':{'wrong_pct':'20','correct_pct':'20'}})
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            changes([rows[0], rows[0]], {'A':'.99'}, {'A':{}})

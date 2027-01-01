"""Compare interval membership against scores at every crossing and between crossings."""
import csv
import sys
import unittest
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy_ranges as pr


class Ranges(unittest.TestCase):
    def test_ties(self):
        # Middle option touches the upper envelope at a single point.
        scores = {'a': (6, 0), 'b': (3, 2), 'c': (0, 4), 'd': (2, 2)}
        self.assertEqual(pr.interval(scores, 'b'), (F(3, 2), F(3, 2)))
        self.assertIsNone(pr.interval(scores, 'd'))
        self.assertEqual(pr.interval({'a': (0, 0), 'b': (0, 1)}, 'a'), (0, 0))
        self.assertEqual(pr.interval({'a': (1, 0), 'b': (1, 0)}, 'b'), (0, None))

    def test_all_regions(self):
        self.assertEqual(pr.render(), (pr.HERE/'policy_ranges.csv').read_bytes())
        grouped = defaultdict(dict)
        with (pr.HERE/'results.csv').open(newline='') as f:
            for row in csv.DictReader(f):
                key = tuple(row[k] for k in pr.FIELDS)
                grouped[key][row['policy']] = int(row['wrong_open']), int(row['wrong_early'])
        for scores in grouped.values():
            crossings = {F(a - b, y - x) for (a, x), (b, y) in combinations(scores.values(), 2) if x != y}
            points = sorted({F(0)} | {w for w in crossings if w >= 0})
            probes = points + [(a + b)/2 for a, b in zip(points, points[1:])] + [points[-1] + 1]
            for w in probes:
                values = {name: p + w*e for name, (p, e) in scores.items()}
                for name, value in values.items():
                    r = pr.interval(scores, name)
                    inside = r is not None and r[0] <= w and (r[1] is None or w <= r[1])
                    self.assertEqual(inside, value == max(values.values()), (scores, name, w))


if __name__ == '__main__':
    unittest.main()

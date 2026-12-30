import json
import unittest
from contextlib import redirect_stdout
from io import StringIO

from followup.check import (HERE, additional, audit, check_rounds, cross_tab,
                            higher_alpha, nonempty, report)


class FollowupTests(unittest.TestCase):
    def test_two_histories(self):
        rows = [json.loads(x) for x in (HERE/'pair.jsonl').read_text().splitlines()]
        self.assertEqual([x['action'] for x in audit(rows, 1)], ['already_closed', 'review'])
        self.assertEqual(cross_tab(rows, 1), {('invented', 'practice'): [0, 1, 0, 1]})
        with self.assertRaises(ValueError):
            cross_tab(rows[:-1], 1)

    def test_rounding(self):
        log = list(additional('LogiQA'))
        self.assertEqual(len(log), 15)
        self.assertEqual({x['resolved'] for x in log}, set(range(1113, 1118)))
        self.assertEqual({x['flags'] for x in log}, {3274, 3275, 3276})
        self.assertEqual(min(x['closed_min'] for x in log), 48)
        self.assertEqual(max(x['closed_max'] for x in log), 212)
        gp, = additional('GPQA Extended')
        self.assertEqual((gp['flags'], gp['closed_min'], gp['closed_max']), (172, 0, 15))

    def test_joint_rounds(self):
        log = list(check_rounds('LogiQA', '.05'))
        self.assertEqual([r['reachable'] for r in log],
                         [[632, 633, 634, 635], [983, 984, 985], []])
        self.assertEqual(log[2]['cumulative'], list(range(1074, 1079)))
        self.assertEqual(log[2]['increments'], list(range(89, 96)))
        self.assertFalse(any(log[2]['correct'].values()))
        gp = list(check_rounds('GPQA Extended', '.05'))
        self.assertEqual([r['correct'] for r in gp],
                         [{48: [46]}, {32: [29]}, {7: [7]}, {9: [6]}])
        for domain, expected in [('LogiQA', list(range(2150, 2155))), ('GPQA Extended', [141])]:
            rounds = list(check_rounds(domain, '.10'))
            self.assertEqual(rounds[-1]['reachable'], expected)

    def test_thresholds(self):
        self.assertFalse(nonempty('.750', 4))
        self.assertTrue(nonempty('.751', 4))
        self.assertEqual(higher_alpha('Math', 676, 10, 8), (0, 0))
        self.assertEqual(higher_alpha('GPQA Extended', 273, 20, 172), (112, 60))
        output = StringIO()
        with redirect_stdout(output):
            report()
        self.assertIn('LogiQA .05 Table 1 conflict at round 2', output.getvalue())
        self.assertIn('flags 1577 pooled floor 53 by subject 89 to 193 relaxed ceiling 972',
                      output.getvalue())
        self.assertIn('MMLU-Pro .10, flags at least 716 closed at most 853', output.getvalue())


if __name__ == '__main__':
    unittest.main()

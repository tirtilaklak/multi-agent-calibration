"""Verify the tables offline with a second calculation using sets of row indices."""
from hashlib import sha256
from itertools import product
from math import inf
import unittest

from extract import outcome
from replay import ROOT, Case, as_csv, calibrate, load, replay, results, review, traces


class HistoryCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load()
        cls.tables = list(results(cls.rows))

    def test_files(self):
        self.assertEqual(sha256((ROOT / "plan.md").read_bytes()).hexdigest(),
                         "26082d2e961550eef6f4929bd6f9f44253c11cdc3167999ca6aff13b0e50ba59")
        self.assertEqual((ROOT / "results.csv").read_bytes(), as_csv(self.tables).encode())
        self.assertEqual(len(self.tables), 15)
        self.assertEqual([c.index for c in self.rows], list(range(12032)))
        self.assertEqual(len({c.stem for c in self.rows}), 11641)
        self.assertTrue(all(self.rows[c.stem].fold == c.fold for c in self.rows))
        self.assertEqual((sum(c.missing for c in self.rows), sum(c.invalid for c in self.rows),
                          sum(c.invalid + c.missing > 0 for c in self.rows)), (468, 6, 304))

    def test_ballots(self):
        self.assertEqual(outcome(["B"]*3, "ABCD", "B"), ("C", 0, 0))
        self.assertEqual(outcome(["B"]*3, "ABCD", "A"), ("W", 0, 0))
        self.assertEqual(outcome(["A", "A", None], "ABCD", "A"), ("-", 1, 0))
        self.assertEqual(outcome(["F"]*3, "ABCD", "A"), ("-", 0, 3))
        with self.assertRaises(ValueError):
            outcome(["A", "A"], "ABCD", "A")

    def test_ties_and_missing(self):
        case = Case(0, 0, 0, 4, "W-C", 0, 0, (0.2, 0.1, 0.1))
        self.assertEqual(calibrate([case], 5, "round"), (-inf,)*3)
        cuts = calibrate([case]*19, 5, "path")
        self.assertEqual(cuts, (0.2,)*3)
        self.assertEqual(replay(case, cuts), (2, False, (False, False, True)))
        self.assertEqual(calibrate([case]*19, 5, "round"), (0.2, inf, inf))
        pool = [(1, True, True), (1, False, True), (0, True, False)]
        self.assertEqual(review(pool, False, True, 1), 0.5)
        self.assertEqual(review(pool, True, True, 1), 1)
        self.assertEqual(review(pool, True, False, 4), 1)
        self.assertEqual(review([], False, False), 0)

    def test_grades_do_not_drive_release(self):
        for votes in map("".join, product("CW-", repeat=3)):
            c = Case(0, 0, 1, 4, votes, 0, 0, (0.1, 0.4, 0.3))
            flipped = c._replace(votes=votes.translate(str.maketrans("CW", "WC")))
            for cuts in product((0.2, 0.5), repeat=3):
                self.assertEqual(replay(c, cuts), replay(flipped, cuts))

    def test_set_reconstruction(self):
        for r in self.tables:
            rows = self.rows
            if r["sample"] == "valid":
                rows = [c for c in rows if c.missing + c.invalid == 0]
            if r["sample"] == "one_per_stem":
                rows = [c for c in rows if c.index == c.stem]
            cal = {c.index for c in rows if c.fold == r["cal_fold"]}
            test = {c.index for c in rows} - cal
            wrong = [{c.index for c in rows if c.votes[t] == "W"} for t in range(3)]
            agree = [{c.index for c in rows if c.votes[t] != "-"} for t in range(3)]
            accepted = []
            for t in range(3):
                errors = {}
                for j in (range(3) if r["rule"] == "path" else [t]):
                    for i in wrong[j] & cal:
                        errors[i] = min(errors.get(i, inf), self.rows[i].entropy[j])
                k = (len(cal)+1)*r["percent"] // (300 if r["rule"] == "split" else 100)
                cutoff = sorted(errors.values())[k-1]
                self.assertEqual(cutoff, r[f"cut{t}"])
                accepted.append({i for i in test & agree[t] if self.rows[i].entropy[t] < cutoff})
                self.assertEqual(len(accepted[t] & wrong[t]), r[f"wrong{t}"])
            released = set().union(*accepted)
            first = [a - set().union(*accepted[:j]) for j, a in enumerate(accepted)]
            bad = set().union(*(a & w for a, w in zip(first, wrong)))
            flags = (test & agree[2]) - accepted[2]
            closed, waiting = flags & released, flags - released
            useful = waiting & wrong[2]
            for key, items in (("released", released), ("first_wrong", bad), ("flags", flags),
                               ("closed", closed), ("open_flags", waiting),
                               ("closed_first_wrong", closed & bad),
                               ("closed_final_wrong", closed & wrong[2]),
                               ("closed_wrong_to_right", (closed & bad)-wrong[2]),
                               ("open_final_wrong", useful)):
                self.assertEqual(len(items), r[key])
            for prefix, candidates in (("", flags), ("open_", waiting)):
                ranked = sorted(candidates, key=lambda i: -self.rows[i].entropy[2])
                self.assertNotEqual(self.rows[ranked[99]].entropy[2], self.rows[ranked[100]].entropy[2])
                self.assertEqual(float(r[prefix+"entropy"]), len(set(ranked[:100]) & useful))
                self.assertAlmostEqual(float(r[prefix+"random"]), 100*len(useful)/len(candidates),
                                       delta=0.00000051)

    def test_trace_export(self):
        records = list(traces(self.rows))
        self.assertEqual(len(records), 8942*3)
        self.assertEqual(sum(r["round"] == 2 and r["unanimous"] and r["set_size"] > 1
                             for r in records), 5597)


if __name__ == "__main__":
    unittest.main(verbosity=2)

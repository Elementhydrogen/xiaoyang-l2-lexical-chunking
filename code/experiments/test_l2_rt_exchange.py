"""Factor order, paired contrasts and independent archive checks."""
from copy import copy
import json
import unittest

import numpy as np

import l2_rt_exchange as study


class TransferTest(unittest.TestCase):
    def test_donor_and_receiver_indices(self):
        choices = {m: np.zeros(20) for m in "BN"}
        choices["B"][0], choices["N"][1] = .5, -.5
        gains = {}
        for j, key in enumerate(("BB", "BN", "NB", "NN"), start=1):
            x = np.zeros((40, 2, 3))
            x[0] = j
            x[21, 1, 1] = 10*j
            gains[key] = x
        scores = study.cross(choices, gains)
        for j, key in enumerate(("BB", "BN", "NB", "NN"), start=1):
            np.testing.assert_allclose(scores["B"+key], j/40.)
            np.testing.assert_allclose(scores["N"+key], [0., 0., 0., 0., j/4., 0.])

    def test_paired_count_and_column(self):
        rows = []
        for i in range(3):
            arms = {}
            for arm in study.ARMS:
                x = [0.]*6
                x[4] = i-2.+(2. if arm[1] == "N" else 0.)
                arms[arm] = x
            rows.append(dict(arms=arms, counts=[0]*4))
        result = study.summarize(rows)["contrasts"]
        self.assertEqual(len(result), 12)
        self.assertEqual(result["BNB-BBB"]["negative_to_positive"], 1)
        np.testing.assert_allclose(result["BNB-BBB"]["ci95"], [2., 2.])
        np.testing.assert_allclose(result["BBN-BBB"]["ci95"], [0., 0.])

    def test_switch_final_only(self):
        seed = study.NEW.start
        ids = study.slot.words(seed)
        for h in "BN":
            w, *_ = study.rt.history(seed, h, ids, 7)
            a, b = copy(w), copy(w)
            a.params = study.slot.timing.WORLD["base_1"][0]
            b.params = study.slot.timing.WORLD["none_1"][0]
            for side in (None, 0, 1):
                x, p, cost = study.deadline.branch(a, ids, side, True)
                y, q, bill = study.deadline.branch(b, ids, side, True)
                self.assertEqual(cost, bill)
                np.testing.assert_array_equal(p, q)
                self.assertTrue((x >= y-1e-10).all())
                idle = slice(None) if side is None else slice(20*(1-side), 20*(2-side))
                np.testing.assert_array_equal(x[idle], y[idle])

    def test_archived_lists(self):
        archive = json.loads(study.OUTPUT.read_text())
        for name, seeds in (("original", study.deadline.SEEDS), ("repeat", study.NEW)):
            rows = archive[name]["rows"]
            self.assertEqual([r["seed"] for r in rows], list(seeds))
            self.assertEqual(study.summarize(rows), archive[name]["summary"])
            self.assertEqual(study.trial(seeds.start), rows[0])
            for row in rows:
                b, n, both, opposite = row["counts"]
                self.assertTrue(0 <= opposite <= both <= min(b, n))
                self.assertLessEqual(b+n-both, 80)


if __name__ == "__main__":
    unittest.main()

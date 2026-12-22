"""Check stable batch scoring and the independent post-hoc ceiling calculation."""
from itertools import combinations
import json
from statistics import fmean
import unittest

import numpy as np

import l2_adaptive_order as study
from benchmark_l2_order import reference
from l2_order_ceiling import bounds


class OrderTest(unittest.TestCase):
    def test_ties_and_extreme_quotas(self):
        obs = [(True, 100), (True, 100), (False, 200), (False, 200), (False, 100)]
        a, b = [2., 4., 8., 16., 32.], [1.]*5
        rules = [(rank, n) for rank in study.RANKINGS for n in range(len(obs)+1)]
        np.testing.assert_array_equal(study.prefix_scores(obs, a, b).ravel(),
                                      reference(obs, a, b, rules))

    def test_small_ceiling_against_exhaustive_search(self):
        a, b = [7., 4., 1., 8.], [5., 9., 0., 7.]
        groups = [[fmean(b[i] if i in chosen else a[i] for i in range(4))
                   for chosen in combinations(range(4), n)] for n in range(5)]
        for quota, scores in enumerate(groups):
            self.assertEqual(bounds(a, b, quota),
                             (fmean(scores), max(scores), max(map(max, groups))))

    def test_replay_and_locked_policy(self):
        saved = json.loads((study.ROOT/"data/l2_adaptive_order.json").read_text())
        rows = saved["development"]
        for row in (rows[0], rows[-1]):
            for setting in ("base_1", "fail_2"):
                values = study.trial((row["seed"], setting, None))
                np.testing.assert_allclose(values, row["settings"][setting], rtol=0, atol=1e-10)
                row["settings"][setting] = values
        selected = study.select(rows)
        self.assertEqual(list(selected["rule"]), saved["selected"]["rule"])
        self.assertEqual(selected["mix_count"], saved["selected"]["mix_count"])
        row = saved["validation"][0]
        self.assertEqual(study.trial((row["seed"], "base_1", selected["rule"])),
                         row["settings"]["base_1"])


if __name__ == "__main__":
    unittest.main()

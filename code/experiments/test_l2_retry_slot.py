"""Budget, cross-world stitching and independent enumeration checks."""
from copy import deepcopy
import json
import unittest

import numpy as np

import l2_retry_slot as study
import l2_retry_summary as summary


class SlotTests(unittest.TestCase):
    def test_paths_and_arms(self):
        self.assertEqual(len(set(study.PATHS)), 32)
        self.assertEqual(np.bincount([study.run_length(p) for p in study.PATHS]).tolist(),
                         [16, 8, 4, 2, 1, 1])
        ids = study.words(9501)
        self.assertEqual(len(set(ids)), 40)
        for g in study.GAPS:
            self.assertTrue(study.DAYS[-1] < 29-g < 29)

    def test_independent_enumeration(self):
        # Independent per-word simulation, including the original clock offset for word 221.
        ids = study.words(9501)
        self.assertEqual((ids[0], ids[20]), (237, 221))
        for m, expected in [
                ("B", [.148259471867, .938740002017, 4.844368439, 7.568029980, .393879906,
                       .940347223, 6.396260769, .371797505]),
                ("F", [.452688233114, .907881864583, 8.028158161, 7.495184210, .427966471,
                       2.354568834, 9.004094569, .576892114])]:
            mass, values, _ = study.integrate(9501, ids, m, 7)
            other = study.integrate(9501, ids, m, 3)[2][20]
            actual = [mass[1, 0], values[1, 0, 5], *values[1, 0, :3], *other[:3]]
            np.testing.assert_allclose(actual, expected, atol=1e-8, rtol=0)

    def test_mixed_calendars_directly(self):
        ids = study.words(9501)
        left = study.history(9501, ids, "F", 7, (True, False, False, False, True))[0]
        right = study.history(9501, ids, "F", 3, (False, True, True, True, False))[0]
        w = deepcopy(left)
        for i in ids[20:]:
            w.items[i] = right.items[i]
        expected = study.returns(left, ids, "F")[:20, :5]-study.returns(right, ids, "F")[20:, :5]
        # Directly score both words of each pair together. No skipped baseline is needed.
        arms = []
        for side in (0, 1):
            good, p = study.branch(w, ids, side, True)
            bad, q = study.branch(w, ids, side, False)
            np.testing.assert_array_equal(p, q)
            self.assertTrue((p[:, 1] <= 18).all())
            arms.append((good[:20]+good[20:])*p[:, :1]+(bad[:20]+bad[20:])*(1-p[:, :1]))
        np.testing.assert_allclose(arms[0]-arms[1], expected, rtol=0, atol=1e-10)

    def test_outcome_independent_controls(self):
        ids = study.words(9501)
        for m in ("B", "N"):
            a, p = study.history(9501, ids, m, 1, study.PATHS[0])
            b, q = study.history(9501, ids, m, 1, study.PATHS[-1])
            self.assertEqual(a.items, b.items)
            np.testing.assert_array_equal(p, q)
            for side in (0, 1):
                np.testing.assert_array_equal(study.branch(a, ids, side, False)[0],
                                              study.branch(b, ids, side, True)[0])

    def test_same_target_weights_for_both_choices(self):
        x = np.zeros((2, 7))
        x[:, 6] = 15.3
        y = x.copy()
        x[:, 0] = [6, 2]
        y[:, 0] = [3, 9]
        row = study.comparison(x, y, np.array([.75, .25]))
        self.assertEqual(row["net"][0], .5)

    def test_archive(self):
        data = json.loads(study.OUTPUT.read_text())
        self.assertEqual(summary.summarize(data), json.loads(summary.OUTPUT.read_text()))
        self.assertEqual(study.run_seed(study.SEEDS.start), data["rows"][0])
        data["rows"].pop()
        with self.assertRaises(ValueError):
            summary.summarize(data)


if __name__ == "__main__":
    unittest.main()

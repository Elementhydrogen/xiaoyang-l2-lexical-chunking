"""Independent scalar and analytic optima for the opportunity-cost bounds."""
import json
import unittest

import numpy as np

import l2_choice_limit as study


class BoundsTests(unittest.TestCase):
    def test_fractional_optimum_and_negative_cost_sign(self):
        # Preserve error: -x+2y <= 0. Baseline x=.5, y=0 leaves .5 room for x.
        raw = np.zeros((3, 7, 2))
        raw[:, 1] = [0., 1.]
        raw[:, 4] = [-1., 2.]
        base = np.array([.5, 0.])
        for worst in (False, True):
            delta, result = study.optimize(raw, base, 7, worst)
            np.testing.assert_allclose(delta, [.5, .25], atol=1e-10)
            self.assertAlmostEqual(result["upper"], .25)
            raw[:, 6] = [-1., 4.]
            self.assertAlmostEqual(study.optimize(raw, base, 7, worst)[1]["upper"], .125)
            raw[:, 6] = 0.

    def test_aggregation_can_hide_damage(self):
        raw = np.zeros((2, 3, 7, 1))
        raw[:, :, 1] = 1.
        raw[0, :, 0] = 2.
        raw[1, :, 0] = -1.
        args = (raw.mean(0), np.array([0.]), 7, True)
        self.assertAlmostEqual(study.optimize(*args)[1]["gain"], 1.)
        self.assertAlmostEqual(study.optimize(*args, by_list=raw)[1]["upper"], 0.)

    def test_shared_policy_not_world_specific(self):
        raw = np.zeros((3, 7, 2))
        raw[:, 1] = [[1., 0.], [0., 1.], [1., 1.]]
        raw[:, 0] = [-1., -1.]
        # Free one unit of budget by adding a third variable with no direct gain.
        raw = np.pad(raw, [(0, 0), (0, 0), (0, 1)])
        raw[:, 0, 2] = 1.
        self.assertAlmostEqual(study.optimize(raw, np.zeros(3), 7, False)[1]["gain"], 1.)
        self.assertAlmostEqual(study.optimize(raw, np.zeros(3), 7, True)[1]["gain"], .5)

    def test_pair_orientation(self):
        rng = np.random.default_rng(9690)
        grid = {g: (rng.dirichlet(np.ones(6), 40).T, rng.normal(size=(6, 40, 7)))
                for g in study.slot.GAPS}
        coef = study.coefficients(grid)
        p, a = grid[1]
        q, b = grid[3]
        value = sum(p[0, i]*q[0, i+20]*(a[0, i]-b[0, i+20])
                    +q[0, i]*p[0, i+20]*(a[0, i+20]-b[0, i]) for i in range(20))/320
        np.testing.assert_allclose(coef[:, 5], value, atol=1e-12)

    def test_archive_bounds(self):
        report = json.loads(study.OUTPUT.read_text())
        self.assertEqual(report["pairs"], 276)
        groups = report["results"]
        for target in ("B", "worst"):
            previous = np.inf
            for group in ("production", "quality", "all", "per_list"):
                row = groups[group][target]
                self.assertGreaterEqual(row["min_slack"], -study.TOL)
                self.assertLessEqual(row["upper"], previous+study.TOL)
                self.assertLessEqual(abs(row["upper"]-row["gain"]), study.TOL)
                previous = row["upper"]
            self.assertEqual(len(groups["per_list"][target]["dual"]), 504+(1 if target == "B" else 3))


if __name__ == "__main__":
    unittest.main()

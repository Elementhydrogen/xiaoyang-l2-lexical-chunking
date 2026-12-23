"""Tie-breaking checks with public reaction times and independent replay."""
import json
import unittest

import numpy as np

import l2_retry_rt as rt


class TimingChoiceTest(unittest.TestCase):
    def test_eligibility_and_threshold(self):
        ok = np.ones((5, 10), bool)
        ok[3, [0, 5, 1, 6, 2, 8]] = False
        ok[2, 7] = False
        times = np.full((5, 10), 2000.)
        times[4, :5] = [1900., 1900.1, 1800., 1800., 1700.]
        k, rules = rt.decisions(ok, times)
        np.testing.assert_array_equal(k, [1, 1, 0, 0, 0])
        np.testing.assert_array_equal(rules["threshold"], [.5, 0, 0, 0, 0])
        np.testing.assert_array_equal(rules["fifth"], [.5, .5, 0, 0, 0])
        with self.assertRaises(ValueError):
            rt.decisions(ok[:4], times[:4])
        np.testing.assert_array_equal(rules["average"], rules["fifth"])

    def test_rounded_normal_integration(self):
        m = np.array([1900.05, 1900.05, 1660.05, 4000., 1900.05, 1900.05])
        np.testing.assert_allclose(rt.diagnostic(m, np.array([True, True, False])),
                                   [.25, 0., 0.], atol=1e-12)

    def test_unmodified_world_and_inverse_policy(self):
        ids = rt.slot.words(9701)
        for model in rt.slot.timing.MODELS:
            logged, ok, times, mu = rt.history(9701, model, ids, 7)
            original, _ = rt.slot.history(9701, ids, model, 7, [None]*5)
            self.assertEqual(original.items, logged.items)
            self.assertEqual(original.rng.getstate(), logged.rng.getstate())
            k, r = rt.decisions(ok, times)
            _, rev = rt.decisions(np.roll(ok, 20, axis=1), np.roll(times, 20, axis=1))
            for name in r:
                np.testing.assert_array_equal(r[name], -rev[name])
            self.assertTrue(np.all(mu >= 650))
            np.testing.assert_array_equal(k, rt.decisions(ok, times+100.)[0])

    def test_archive(self):
        d = json.loads(rt.OUTPUT.read_text())
        self.assertEqual(rt.summarize(d["rows"]), d["summary"])
        self.assertEqual(rt.run_seed(rt.SEEDS.start), d["rows"][0])
        with self.assertRaises(ValueError):
            rt.summarize(d["rows"][1:])


if __name__ == "__main__":
    unittest.main()

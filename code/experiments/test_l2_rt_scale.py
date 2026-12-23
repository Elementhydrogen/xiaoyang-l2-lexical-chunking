"""Check inverse scoring, paired identities and reproduction of reference lists."""
import json
import unittest

import numpy as np

import l2_rt_scale as scale


class ScaleTests(unittest.TestCase):
    def test_inverse_and_invalid_limits(self):
        self.assertAlmostEqual(scale.strength(75.3280187796, .52), .9334014536044704, places=11)
        for x in [0., 100., np.inf, np.nan]:
            with self.assertRaises(ValueError):
                scale.strength(x, .52)
        with self.assertRaises(ValueError):
            scale.decompose(np.array([50., 50.]), np.array([50., 60.]), .52)

    def test_opposing_gains(self):
        def score(x):
            return 100/(1+np.exp(-2.7*(np.array(x)-.52)))

        a, b = score([.52, 1.22]), score([.67, 1.40])
        values = scale.decompose(a, b, .52)
        g, p, gain_term, slope_term = values[0]
        self.assertAlmostEqual(g, -.03)
        self.assertGreater(p, 5.)
        self.assertLess(gain_term, 0.)
        self.assertAlmostEqual(gain_term+slope_term, p)
        np.testing.assert_allclose(scale.decompose(a[::-1], b[::-1], .52), -values)

    def test_reference_lists(self):
        d = json.loads(scale.OUTPUT.read_text())
        for group in ("original", "repeat"):
            rows = d[group]["rows"]
            self.assertEqual(len(rows), 24)
            self.assertEqual(scale.trial(rows[0]["seed"]), rows[0])
            self.assertEqual(scale.summarize(rows), d[group]["summary"])
            for row in rows:
                for data in row["scores"].values():
                    _, p, a, b = np.asarray(data)
                    np.testing.assert_allclose(a+b, p, atol=1e-10)


if __name__ == "__main__":
    unittest.main()

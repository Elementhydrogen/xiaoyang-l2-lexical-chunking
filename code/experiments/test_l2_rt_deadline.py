"""Checks for paired scoring of one simulated trajectory."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import numpy as np

import l2_rt_deadline as study


class DeadlineTest(unittest.TestCase):
    def test_paired_gate_and_restoration(self):
        ids = study.slot.words(9801)
        w, *_ = study.rt.history(9801, "F", ids, 3)
        before = deepcopy(w)
        timed, open_score = study.read_scores(w, ids, 30).T
        mu = np.array([w._recall_probs(w.items[i], 30)[4] for i in ids])
        gate = 1 / (1 + np.exp((mu-before.rt_deadline_ms)/360))
        np.testing.assert_allclose(open_score*(.25+.75*gate), timed, atol=1e-12)
        self.assertEqual(w.rt_deadline_ms, before.rt_deadline_ms)
        self.assertEqual(w.items, before.items)
        self.assertEqual(w.rng.getstate(), before.rng.getstate())
        with patch.object(w, "_recall_probs", side_effect=[(0, .5), ValueError()]):
            with self.assertRaises(ValueError):
                study.read_scores(w, ids[:1], 30)
        self.assertEqual(w.rt_deadline_ms, before.rt_deadline_ms)

    def test_shuffle_strata(self):
        ok = np.ones((5, 40), bool)
        ok[3, [0, 20, 2]] = False
        ok[2, [1, 21, 22]] = False
        ok[-1, [3, 23]] = False
        times = np.full((5, 40), 1700.)
        times[4, [1, 21, 22]] = 1900.

        def shuffle():
            return study.shuffled_choices(ok, times, np.random.default_rng(2), 999)

        # Constant within each run, different across runs. Mismatched pair 2 is excluded.
        np.testing.assert_array_equal(shuffle(), 0.)
        times[4, [0, 1]] += 100.
        x = shuffle()
        np.testing.assert_array_equal(x, shuffle())
        np.testing.assert_array_equal(x[:, 2:], 0.)
        for col in x[:, :2].T:
            self.assertEqual(set(col), {-.5, 0., .5})
            self.assertLess(abs(col.mean()), .05)

    def test_baseline_and_archive(self):
        d = json.loads(study.OUTPUT.read_text())
        self.assertEqual(d["seeds"], list(study.SEEDS))
        self.assertEqual(d["permutations"], study.PERMUTATIONS)
        for model in study.slot.timing.MODELS:
            saved = d["results"][model]
            observed, null, counts = study.trial(study.SEEDS.start, model)
            self.assertEqual(counts, saved["eligible"][0])
            self.assertEqual(null.shape, (999, 6))
            np.testing.assert_allclose(observed, saved["scores"][0], atol=1e-11)
            x = np.array(saved["scores"])
            self.assertEqual(x.shape, (24, 6))
            for name, y in (("timed", x[:, :3]), ("untimed", x[:, 3:]),
                            ("untimed_minus_timed", x[:, 3:]-x[:, :3])):
                result = saved["summary"][name]
                np.testing.assert_allclose(result["mean"], y.mean(0))
                self.assertEqual(result["minus_plus"], study.inverted(y))


if __name__ == "__main__":
    unittest.main()

"""Exact path weights, matched negative controls, and archive checks."""
import itertools
import json
import unittest

import numpy as np
import l2_error_timing as study
import l2_error_timing_summary as summary


class TimingTest(unittest.TestCase):
    def test_calendar(self):
        schedules = list(study.schedules())
        self.assertEqual(len(schedules), 11)
        for name, days, error in schedules:
            self.assertEqual(len(set(days)), 5)
            self.assertEqual(tuple(sorted(days)), days)
            self.assertEqual(days[-1], 27)
            self.assertEqual(sum(t > error for t in days), int(name[-1]))
            if name.startswith("e"):
                self.assertEqual(error-days[days.index(error)-1], 4)

    def test_path_mass(self):
        # Force only the production draw itself, independently of PathWorld.credit.
        days = (3, 9, 15, 21, 27)
        seed, i = 9301, 222
        for model in study.MODELS:
            total = 0.
            for sequence in itertools.product((False, True), repeat=5):
                w = study.GridWorld(seed=seed, separate_spacing_clock=True,
                                    params=study.WORLD[study.MODELS[model]][0])
                w.items = {i: w.items[i]}
                w.interact(i, .75, study.MODES["I"])
                mass = 1.
                for day in range(29):
                    if day in days:
                        k = days.index(day)
                        t = day+.75
                        item = study.deepcopy(w.items[i])
                        w._decay_item(item, t)
                        p = w._recall_probs(item, item.last_t_days)[1]
                        mass *= p if sequence[k] else 1-p
                        # Uniform, uniform, uniform, gaussian. Keep the gaussian untouched.
                        draws = iter((.5, 0. if sequence[k] else 1., .5))
                        w.rng.random = lambda: next(draws, .5)
                        obs = w.interact(i, t, study.MODES["P"], slot_variant_id=k+1)
                        self.assertEqual(obs.recalled_prod, sequence[k])
                    w.step_sleep(day+.92)
                total += mass
                if sequence.count(False) <= 1:
                    miss = days[sequence.index(False)] if False in sequence else None
                    ref, prob, _ = study.history(seed, model, [i], days, miss)
                    self.assertAlmostEqual(mass, prob[0], places=13)
                    self.assertEqual(w.items[i], ref.items[i])
            self.assertAlmostEqual(total, 1., places=13)

    def test_rebuild_and_controls(self):
        data = json.loads(study.OUTPUT.read_text())
        self.assertEqual(summary.summarize(data), json.loads(summary.OUTPUT.read_text()))
        self.assertEqual(data["rows"][0], study.run_seed(study.SEEDS.start))
        for row in data["rows"]:
            for model in ("B", "N"):
                for cell in row["models"][model].values():
                    self.assertEqual(cell["identical"], 40)
                    np.testing.assert_array_equal(cell["delta"], np.zeros(5))
        data["rows"].pop()
        with self.assertRaises(ValueError):
            summary.summarize(data)


if __name__ == "__main__":
    unittest.main()

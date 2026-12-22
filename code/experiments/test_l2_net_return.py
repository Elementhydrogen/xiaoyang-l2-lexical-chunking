"""Regression tests for the final-day allocation and follow-up."""
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock

import numpy as np

import l2_net_return as study
import l2_net_crossover as follow
import l2_net_summary as report


def read(stem):
    return json.loads((study.ROOT/f"data/l2_net_{stem}.json").read_text())


class NetTest(unittest.TestCase):
    def test_fixed_horizon_cache_against_standard_scheduler(self):
        seed = study.TEST.start
        for model in ("base_1", "none_0.5", "fail_2"):
            a, p, ids, paid = study.prefix(seed, model)
            b, q, other, ref = study.prefix(seed, model, study.DelayedPolicy)
            self.assertEqual((ids, paid, a.items, p.states), (other, ref, b.items, q.states))
            self.assertEqual(study.train_day(a, p, 29), study.train_day(b, q, 29))
            self.assertEqual((a.items, a.rng.getstate()), (b.items, b.rng.getstate()))

    def test_break_ties_and_fallback(self):
        keys = [("idiom", 3, 4)]*240
        masks = study.policies((keys, np.zeros(240), np.zeros(240)), {("idiom",): (18, [1., 1.])})
        for mask in masks.values():
            np.testing.assert_array_equal(np.flatnonzero(mask), np.arange(0, 240, 6))

    def test_direct_terminal_replay(self):
        main = read("return")
        table = {tuple(k): (n, pred) for k, n, pred in main["table"]}
        seed = study.TEST.start
        row = study.trial((seed, "base_1", table))
        saved = next(r for r in main["rows"] if r["seed"] == seed and r["model"] == "base_1")
        for name in row["arms"]:
            np.testing.assert_allclose(row["arms"][name], saved["arms"][name], rtol=0, atol=1e-9)
        direct = follow.experiment((seed, "base_1", table))[0]
        for control in follow.CONTROLS:
            d = np.subtract(row["arms"]["long"], row["arms"][control])
            np.testing.assert_allclose(d[:3], direct[control], rtol=0, atol=1e-9)

    def test_paired_archive(self):
        main, cross = read("return"), read("crossover")
        self.assertEqual(report.summarize(main), read("summary"))
        self.assertEqual(follow.summarize(cross["rows"]), cross["summary"])
        self.assertTrue(set(main["test"]+main["development"]).isdisjoint(cross["seeds"]))
        main["rows"].pop()
        with self.assertRaises(ValueError):
            report.summarize(main)

    def test_corrupt_checkpoint_is_not_used(self):
        tasks = [(9, "base_1", {})]
        pool = Mock()
        pool.map.return_value = [dict(seed=9, model="base_1")]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            study.batch(folder, tasks, pool)
            study.batch(folder, tasks, pool)
            self.assertEqual(pool.map.call_count, 1)
            (folder/"net-9.json").write_text('{"rows": []}')
            study.batch(folder, tasks, pool)
            self.assertEqual(pool.map.call_count, 2)


if __name__ == "__main__":
    unittest.main()

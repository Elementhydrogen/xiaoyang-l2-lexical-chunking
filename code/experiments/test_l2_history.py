"""History attribution and held-out allocation checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

import numpy as np

import l2_history_exchange as study
import l2_history_signal as signal
from l2_history_summary import report, split


class HistoryTests(unittest.TestCase):
    def test_nonadditivity(self):
        # A pure interaction must be divided once, not counted three times.
        effects = split(0., 0., 0., 6.)
        self.assertEqual(effects, dict(history=3., lists=3., interaction=6., total=6.))

    def test_archive_pairs_and_clocks(self):
        data = json.loads(study.OUTPUT.read_text())
        archived = json.loads(study.OUTPUT.with_name("l2_history_summary.json").read_text())
        self.assertEqual(report(data), archived)
        for row in data["rows"]:
            for h in study.MODES:
                for name, selected in row["choices"][h].items():
                    self.assertEqual(len(set(selected)), 40)
                for k in study.MODES:
                    for a in study.ARMS:
                        t = row["states"][h+h][k][a][-1]
                        self.assertTrue(0 < t <= 720)
                        self.assertLessEqual(t+row["prior_seconds"][h], 21600)
                        for state in row["states"]:
                            if state.startswith(h):
                                self.assertEqual(row["states"][state][k][a][-1], t)
        data["metrics"].reverse()
        with self.assertRaises(ValueError):
            report(data)
        data["metrics"].reverse()
        data["rows"].reverse()
        with self.assertRaises(ValueError):
            report(data)

    def test_cache_corruption(self):
        with TemporaryDirectory() as folder, patch.object(study, "trial", return_value={"seed": 7}) as run:
            path = Path(folder)/"7.json"
            for _ in range(2):
                study.saved_trial(path, 7, {})
            self.assertEqual(run.call_count, 1)
            path.write_text('{"row":{"seed":7},"digest":"incorrect"}')
            study.saved_trial(path, 7, {})
            self.assertEqual(run.call_count, 2)


    def test_response_history(self):
        key = ("word", 3, 6)
        self.assertEqual(signal.extend(key, []), (*key, "0:missing"))
        self.assertEqual(signal.extend(key, [False]), (*key, "1:miss"))
        self.assertEqual(signal.extend(key, [True, False]), (*key, "2:miss", "clean"))
        self.assertEqual(signal.extend(key, [False, True]), (*key, "2:ok", "prior_error"))
        # No evidence in a finer cell must leave the prior decision intact.
        keys = [signal.extend(key, [True, False])]*240
        scores, count = signal.allocate(keys, {key: (20, .1)}, 5)
        self.assertEqual(count, 0)
        np.testing.assert_array_equal(np.flatnonzero(study.net.choose(scores)), np.arange(0, 240, 6))

    def test_replay_without_refit(self):
        data = json.loads(signal.OUTPUT.read_text())
        self.assertTrue(set(data["development"]).isdisjoint(data["test"]))
        self.assertEqual(signal.summarize(data["rows"]), data["summary"])
        tables = {h: {tuple(k): (n, v) for k, n, v in group} for h, group in data["tables"].items()}
        for r in data["rows"]:
            if r["history"] == "B":
                self.assertEqual(r["values"]["base_basic"], r["values"]["matched_basic"])
            if r["seed"] == signal.TEST.start:
                self.assertEqual(signal.trial(r["seed"], r["history"], tables), r)
        with self.assertRaises(ValueError):
            signal.summarize(data["rows"][1:])


if __name__ == "__main__":
    unittest.main()

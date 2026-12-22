"""Check observed streaks, sparse matched support and frozen validation choices."""
import json
import unittest

import numpy as np

import l2_streak_policy as study


class StreakTest(unittest.TestCase):
    def test_streak_and_calendar_boundary(self):
        key = ("type", 3, 6)
        for seq in ([], [True, True]):
            _, flags = study.describe(key, seq, list(range(len(seq))))
            self.assertEqual(flags, {"age": None, "streak": None})
        _, flags = study.describe(key, [True, False], [10, 22])
        self.assertEqual(flags, {"age": 0, "streak": None})
        first, flags = study.describe(key, [False, True, True], [21, 22, 25])
        self.assertEqual(flags, {"age": 1, "streak": 1})
        second, flags = study.describe(key, [True, False, True], [21, 22, 25])
        self.assertEqual(first, second)
        self.assertEqual(flags, {"age": 0, "streak": 0})
        with self.assertRaises(ValueError):
            study.describe(key, [True, False], [21, 29])

    def test_overlap_and_centering(self):
        def pair(label):
            key = (label, 3, 6)
            return [study.describe(key, seq, [10, 15, 20])
                    for seq in ([True, False, True], [False, True, True])]
        a, b = pair("one")
        c, d = pair("two")
        observations = [(a, 1.)]*8+[(b, 3.)]*8+[(c, 4.)]*16+[(d, 9.)]*16
        model = study.fit(observations)
        self.assertAlmostEqual(model["streak"]["effect"], 4.)
        scores, support = study.predict([a, b, c, d], model)
        self.assertEqual(support["streak"], dict(eligible=4, both=4, both16=2))
        np.testing.assert_array_equal(scores["streak_strict"], [2., 2., 4., 9.])
        np.testing.assert_array_equal(scores["streak_pooled"], [0., 4., 4.5, 8.5])
        np.testing.assert_array_equal(scores["age_pooled"], scores["base"])
        self.assertIsNone(study.fit(observations[:16])["streak"]["effect"])

    def test_replay(self):
        data = json.loads(study.OUTPUT.read_text())
        self.assertEqual(data["digest"], study.net.digest(data["models"]))
        self.assertFalse(set(data["development"]) & set(data["test"]))
        self.assertEqual(study.summarize(data["rows"]), data["summary"])
        for r in data["rows"]:
            if r["seed"] == study.TEST.start:
                self.assertEqual(study.trial(r["seed"], r["history"], data["models"][r["history"]]), r)
            for name, slots in r["slots"].items():
                self.assertEqual([i//6 for i in slots], list(range(40)))
                self.assertLessEqual(r["values"][name][-1], 720)
                if slots == r["slots"]["base"]:
                    self.assertEqual(r["values"][name], r["values"]["base"])
        with self.assertRaises(ValueError):
            study.summarize(data["rows"][1:])


if __name__ == "__main__":
    unittest.main()

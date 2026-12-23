"""Scalar decision checks independent of the vectorized choice comparison."""
from itertools import product
import json
import unittest

import numpy as np

import l2_retry_choice as choice
from l2_retry_choice import slot


class ChoiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(slot.OUTPUT.read_text())
        cls.tables = choice.freeze(cls.data)

    def test_freeze_and_status(self):
        invalid = dict(self.data, seeds=list(choice.inputs.SEEDS))
        with self.assertRaises(ValueError):
            choice.freeze(invalid)
        for g in slot.GAPS:
            t = self.tables[g]
            self.assertEqual(len(set(t["gap"])), 1)
            self.assertEqual(len(set(t["status"][1:5])), 1)
            gap = 0.
            for row in self.data["rows"]:
                cells = row["models"]["B"][f"fixed_{g}"]
                gap += sum(c["probability"]*c["target"][1] for c in cells.values())
            self.assertAlmostEqual(t["gap"][0], gap/len(self.data["rows"]))

    def test_reversing_words_and_consensus(self):
        for g, h in product(slot.GAPS, repeat=2):
            a, b = self.tables[g], self.tables[h]
            left, _ = choice.choose(a, b)
            right, _ = choice.choose(b, a)
            for name in left:
                np.testing.assert_array_equal(left[name], 1-right[name].T)
            if g == h:
                np.testing.assert_array_equal(left["gap"], .5)
        self.assertEqual(choice.inspect(self.tables), dict(pairs=276, unanimous=20, overrides=0))

    def test_scalar_replay_and_swaps(self):
        rng = np.random.default_rng(9625)
        p, q = [rng.dirichlet(np.ones(6), size=40).T for _ in range(2)]
        a, b = rng.normal(size=(2, 6, 40, 7))
        rules, _ = choice.choose(self.tables[3], self.tables[3])
        result = choice.score((p, a), (q, b), rules)
        target = np.zeros(8)
        for i, j, k in product(range(6), range(6), range(20)):
            d = rules["long"][i, j]-rules["status"][i, j]
            w = p[i, k]*q[j, k+20]/20
            target[:7] += w*d*(a[i, k]-b[j, k+20])
            target[-1] += w*abs(d)
        np.testing.assert_allclose(result[0], target, atol=1e-12, rtol=0)
        np.testing.assert_allclose(result[-1], 0., atol=1e-12)
        neutral = choice.score((p, a), (p, b), rules)
        np.testing.assert_allclose(neutral[-2, :-1], 0., atol=1e-12)

        self.assertGreater(neutral[-2, -1], 0.)
        freq = p.mean(1)
        expected = sum(freq[i]*freq[j]*abs(rules["long"][i, j]-.5)
                       for i, j in product(range(6), repeat=2))
        self.assertAlmostEqual(neutral[-2, -1], expected)

    def test_archive_and_equal_gap_control(self):
        data = json.loads(choice.OUTPUT.read_text())
        self.assertEqual(data["source"], slot.timing.digest(self.data))
        self.assertEqual(data["estimates"], choice.summarize(data["rows"]))
        for row in data["rows"]:
            for model in choice.inputs.MODELS:
                x = row[model]
                np.testing.assert_allclose(np.array(x["equal"])[-2:, :-1], 0., atol=slot.EPS)
                np.testing.assert_allclose(x["all"], .25*np.array(x["equal"])+.75*np.array(x["different"]))
        with self.assertRaises(ValueError):
            choice.summarize(data["rows"][:-1])


if __name__ == "__main__":
    unittest.main()

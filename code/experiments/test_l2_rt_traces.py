"""Checks for paired counterfactual recognition and production states."""
from copy import deepcopy
import json
import unittest

import numpy as np

import l2_rt_traces as traces


class TracesTest(unittest.TestCase):
    def setUp(self):
        self.ids = traces.slot.words(9801)
        self.worlds = {m: traces.rt.history(9801, m, self.ids, 7)[0] for m in "BN"}

    def test_independent_copies_and_sources(self):
        item = self.ids[0]
        a, b = self.worlds["B"].items[item], self.worlds["N"].items[item]
        saved = deepcopy((a, b))
        for r, p in traces.PAIRS:
            w = traces.hybrid(self.worlds, r+p)
            x = w.items[item]
            self.assertEqual(x.c_rec, self.worlds[r].items[item].c_rec)
            self.assertEqual(x.c_prod, self.worlds[p].items[item].c_prod)
            x.c_prod = 0.
            x.seen_slot_ids.clear()
            self.assertEqual((a, b), saved)
        b.calque_trace += .01
        with self.assertRaises(ValueError):
            traces.hybrid(self.worlds, "BN")

    def test_expected_charge_matches_interaction(self):
        for k in traces.PAIRS:
            w = traces.hybrid(self.worlds, k)
            fees = traces.seconds(w, self.ids)
            for side in (0, 1):
                start = side*20
                arm = deepcopy(w)
                for j, word in enumerate(self.ids[start:start+20]):
                    arm.interact(word, 29.75+18*j/86400, traces.slot.timing.MODES["P"],
                                 slot_variant_id=6)
                    self.assertAlmostEqual(fees[start+j], 15.3+2*(1-arm.recognition))

    def test_factor_order_and_strict_flips(self):
        rows = []
        for offset in (0., 1.):
            scores = {}
            for f in traces.PAIRS:
                for t, v in zip(traces.PAIRS, [-1., 2., -3., 4.]):
                    scores[f+t] = [0., 0., 0., 0., v+offset, 0., 0.]
            rows.append(dict(scores=scores))
        x = traces.summarize(rows)["BB"]
        self.assertEqual(x["contrasts"]["BN-BB"]["flips"], 1)
        self.assertEqual(x["contrasts"]["NB-BB"]["delta"], -2.)
        np.testing.assert_allclose(x["interaction"]["ci95"], [4., 4.])

    def test_archive(self):
        d = json.loads(traces.OUTPUT.read_text())
        for name, seeds in (("original", traces.deadline.SEEDS), ("repeat", traces.exchange.NEW)):
            rows = d[name]["rows"]
            self.assertEqual([r["seed"] for r in rows], list(seeds))
            self.assertEqual(d[name]["summary"], traces.summarize(rows))
            self.assertEqual(rows[0], traces.trial(seeds.start))


if __name__ == "__main__":
    unittest.main()

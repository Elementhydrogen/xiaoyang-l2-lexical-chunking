"""Verify the isolated P and sleep interventions and the stored factorial contrasts."""
import json
import unittest

import numpy as np

import l2_streak_cap as study


class CapTests(unittest.TestCase):
    def test_p_and_night_truncation(self):
        for caps in study.CAPS.values():
            w = study.CapWorld(9401, caps)
            i = w.item_ids[0]
            it = w.items[i]
            w.interact(i, .75, study.ref.MODES["I"], slot_variant_id=0)
            it.c_rec = it.c_prod = 1.39
            w.interact(i, .75, study.ref.MODES["P"], slot_variant_id=1)
            self.assertAlmostEqual(it.c_rec, min(caps[0], 1.55))
            self.assertAlmostEqual(it.c_prod, min(caps[1], 1.65))
            it.c_rec = it.c_prod = 1.399
            it.h_rec = 1.
            inc = .085*(1.-.35*it.intrinsic_diff)
            w.step_sleep(.75)
            self.assertAlmostEqual(it.c_rec, min(caps[0], 1.399+inc))
            self.assertAlmostEqual(it.c_prod, min(caps[1], 1.399+.25*inc))

    def test_paired_results(self):
        data = json.loads(study.OUTPUT.read_text())
        self.assertEqual(study.run_seed(study.SEEDS.start), data["rows"][0])
        self.assertEqual(study.summarize(data["rows"]), data["summary"])
        for name in study.CAPS:
            contrasts = []
            for row in data["rows"]:
                cells = row["results"][name]
                contrasts.extend(cells[f"e{e}_k3"]["delta"][1]-cells[f"e{e}_k1"]["delta"][1]
                                 for e in (12, 18))
            self.assertAlmostEqual(np.mean(contrasts), data["summary"][name]["three_minus_one"]["mean"][1])
        with self.assertRaises(ValueError):
            study.summarize(data["rows"][:-1])


if __name__ == "__main__":
    unittest.main()

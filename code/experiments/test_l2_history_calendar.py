"""Checks independent of the paired summary calculation."""
import json
import unittest
import numpy as np

import l2_history_calendar as study


class CalendarTest(unittest.TestCase):
    def test_moved_day_only(self):
        seed = study.SEEDS.start
        early, late = [study.calendar(seed, "base_1", v) for v in study.STARTS.values()]
        self.assertEqual(early[2], late[2])
        self.assertEqual(early[4], late[4])
        for run, third in ((early, 12), (late, 17)):
            self.assertEqual(list(np.flatnonzero(run[3])),
                             [*range(12), *range(third, third+6), *range(23, 29)])
        for i in early[2]:
            a, b = (x[0].items[i] for x in (early, late))
            self.assertEqual(a.last_practice_days, b.last_practice_days)
            self.assertEqual(a.seen_slot_ids, b.seen_slot_ids)
            self.assertEqual(a.chunk_type, b.chunk_type)

    def test_saved_pairs(self):
        data = json.loads(study.OUTPUT.read_text())
        self.assertEqual(study.summarize(data["rows"]), data["summary"])
        table = study.source_table()
        for row in data["rows"]:
            if row["seed"] == study.SEEDS.start:
                self.assertEqual(row, study.paired(row["seed"], row["history"], table))
            for name in study.STARTS:
                arm = row[name]
                for rule in study.RULES:
                    delta = np.subtract(arm[rule], arm["skip"])
                    np.testing.assert_allclose(6*delta[:-1], arm[rule+"_gain"], atol=1e-9, rtol=0)
                    self.assertTrue(0 < delta[-1] <= 720)


if __name__ == "__main__":
    unittest.main()

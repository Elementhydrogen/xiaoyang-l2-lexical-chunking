"""Local replay, exposure and resume checks for repair studies."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

import l2_idiom_repair as idiom
import l2_repair as study


def read(file):
    return json.loads((study.ROOT/"data"/file).read_text())


class RepairTest(unittest.TestCase):
    def test_incomplete_checkpoint_rebuilds_only_affected_batch(self):
        tasks = [("main", 8102, "base_1")]
        with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(1) as pool, redirect_stdout(io.StringIO()):
            folder = Path(folder)
            first = study.save_batch(folder, "test", tasks, pool)
            path, = folder.iterdir()
            stamp = path.stat().st_mtime_ns
            self.assertEqual(study.save_batch(folder, "test", tasks, pool), first)
            self.assertEqual(path.stat().st_mtime_ns, stamp)
            path.write_text('{"rows":')
            self.assertEqual(study.save_batch(folder, "test", tasks, pool), first)
            data = json.loads(path.read_text())
            data["rows"][0]["overlap"] = 1000
            path.write_text(json.dumps(data))
            self.assertEqual(study.save_batch(folder, "test", tasks, pool), first)

    def test_replay_and_random_allocation(self):
        data = read("l2_repair.json")
        self.assertEqual(study.version(), data["tag"])
        self.assertEqual(len(data["rows"]), 576)
        for r in data["rows"]:
            if r["seed"] in (8117, 8221) and r["setting"] in ("base_1", "fail_2", "none_1"):
                self.assertEqual(study.trial((r["group"], r["seed"], r["setting"])), r)
            for k in study.ACTIONS:
                for ref, intervention, expected in zip(r["values"]["baseline"], r["values"][k+"_all"],
                                                       r["values"][k+"_random"], strict=True):
                    self.assertAlmostEqual(expected, .8*ref+.2*intervention)

    def test_idiom_results(self):
        data = read("l2_idiom_repair.json")
        self.assertEqual(len(data["rows"]), 288)
        for r in data["rows"]:
            self.assertIn(r["overlap"], range(49))
            if r["seed"] == 8317 and r["model"] in ("base_1", "fail_2", "none_1"):
                self.assertEqual(idiom.simulate((r["seed"], r["model"])), r)
        for name, expected in (("original", 9), ("half_error", 9), ("reduced", 6)):
            passing = 0
            for setting in study.WORLD:
                group = [r["values"] for r in data["rows"] if r["model"] == setting]
                def difference(k):
                    j = data["metrics"].index(k)
                    return sum(r[name+"_idiom"][j]-r["baseline"][j] for r in group)/len(group)
                passing += (difference("D60") > 0 and difference("flag60") > 0
                            and difference("transfer60") >= 0 and difference("error60") <= 0)
            self.assertEqual(passing, expected)


if __name__ == "__main__":
    unittest.main()

"""Remove the model's extra suppression of literal errors during contrast drills."""
from concurrent.futures import ProcessPoolExecutor
from copy import copy
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import l2_idiom_repair as study
from l2_repair import ROOT, Mode, atomic_save, version


class MatchedSuppression(study.TestWorld):
    def interact(self, item_id, t_days, mode, **kwargs):
        if mode != Mode.L2_P4_NMPH_MINIMAL_PAIR or self.variant != "matched":
            return super().interact(item_id, t_days, mode, **kwargs)
        # Force the same change in calque_trace as a slot exercise.
        before = copy(self.items[item_id])
        self._decay_item(before, t_days)
        self.variant = "original"
        try:
            obs = super().interact(item_id, t_days, mode, **kwargs)
        finally:
            self.variant = "matched"
        self.items[item_id].calque_trace = max(.02, before.calque_trace-.05)
        return obs


def pair(task):
    with patch.object(study, "TestWorld", MatchedSuppression), patch.object(study, "VARIANTS", ("matched",)):
        return study.simulate(task)


if __name__ == "__main__":
    source = json.loads((ROOT/"data/l2_idiom_repair.json").read_text())
    code = Path(study.__file__).read_bytes()
    if source["tag"] != hashlib.sha256(version().encode()+code).hexdigest():
        raise ValueError("Regenerate the reference data first")
    tag = hashlib.sha256(source["tag"].encode()+Path(__file__).read_bytes()).hexdigest()
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for start in study.SEEDS[::4]:
            path = ROOT/".repair-progress"/tag/f"matched-{start}.json"
            tasks = [(s, m) for s in range(start, start+4) for m in study.WORLD]
            try:
                obj = json.loads(path.read_text())
                block = obj["rows"]
                if ([(r["seed"], r["model"]) for r in block] != tasks or
                    hashlib.sha256(json.dumps(block, sort_keys=True).encode()).hexdigest() != obj["digest"]):
                    raise ValueError("Bad batch")
                print("Resume", start, flush=True)
            except (OSError, ValueError, KeyError, TypeError):
                block = list(pool.map(pair, tasks))
                digest = hashlib.sha256(json.dumps(block, sort_keys=True).encode()).hexdigest()
                atomic_save(path, dict(rows=block, digest=digest))
                print("Saved", start, flush=True)
            rows.extend(block)
    for new, old in zip(rows, source["rows"], strict=True):
        if (any(new[k] != old[k] for k in ("seed", "model", "overlap"))
                or new["values"]["baseline"] != old["values"]["baseline"]):
            raise ValueError("Mismatched original trajectory")
    with patch.object(study, "VARIANTS", ("matched",)):
        summary = study.summarize(rows)
    atomic_save(ROOT/"data/l2_repair_mechanism.json", dict(tag=tag, metrics=study.METRICS,
        summary=summary, rows=rows, bootstrap_seed=8333, bootstrap=5000))

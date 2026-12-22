"""Post-hoc four-way allocation contrast on disjoint seeds."""
from concurrent.futures import ProcessPoolExecutor
from copy import copy
import hashlib
import json
from pathlib import Path
import random

import numpy as np

from l2_repair import (GridWorld, Mode, ROOT, WORLD, METRICS, atomic_save, day_step,
                       finish, metrics, version)

VARIANTS = ("original", "reduced", "half_error")
POLICIES = ("risk", "idiom", "uniform", "uniform_idiom")
SEEDS = range(8301, 8333)


class TestWorld(GridWorld):
    def interact(self, item_id, t_days, mode, **kwargs):
        if mode != Mode.L2_P4_NMPH_MINIMAL_PAIR or self.variant == "original":
            return super().interact(item_id, t_days, mode, **kwargs)
        before = copy(self.items[item_id])
        self._decay_item(before, t_days)
        obs = super().interact(item_id, t_days, mode, **kwargs)
        after = self.items[item_id]
        for field in ("h_rec", "c_rec", "c_prod", "slot_flex", "rigidity", "calque_trace"):
            if self.variant == "half_error" and field != "calque_trace":
                continue
            scale = .75 if self.variant == "reduced" else .5
            start = getattr(before, field)
            setattr(after, field, start + scale*(getattr(after, field)-start))
        return obs


def simulate(task):
    seed, model = task
    params, scale = WORLD[model]
    w = TestWorld(seed=seed, separate_spacing_clock=True, params=params)
    w.production_tau_scale = scale
    items = list(w.item_ids)
    random.Random(31*seed).shuffle(items)
    cost = np.zeros((5, 240), dtype=int)
    signals = {}
    for day in range(18):
        day_step(w, items, day, signals, cost, None, None)
    public = w.get_public_metadata()
    idioms = np.array([public[i]["chunk_type"] == "opaque_idiom" for i in items])
    if idioms.sum() != 60:
        raise ValueError("Expected 60 idioms")
    order = sorted(signals, key=lambda k: (signals[k][0], -signals[k][2], k))
    risk = np.zeros(240, dtype=bool)
    risk[order[:48]] = True
    selected = np.zeros(240, dtype=bool)
    selected[[i for i in order if idioms[i]][:48]] = True
    base, bill, state = finish(w, items, cost, "S", np.zeros(240, bool))
    out = {"baseline": metrics(base, bill, risk)}
    for variant in VARIANTS:
        w.variant = variant
        x, paid, rng = finish(w, items, cost, "C45", np.ones(240, bool))
        if rng != state:
            raise RuntimeError("Random streams diverged")
        allocations = (risk, selected, np.full(240, .2), idioms*.8)
        for name, a in zip(POLICIES, allocations):
            if not np.isclose(a.sum(), 48):
                raise ValueError("Different allocation count")
            if a.dtype == bool:
                y = np.where(a[:, None], x, base)
                b = np.where(a[None, :], paid, bill)
                if seed == SEEDS.start:
                    actual, ac, st = finish(w, items, cost, "C45", a)
                    if not (np.array_equal(actual, y) and np.array_equal(b, ac) and st == rng):
                        raise ValueError("Direct simulation mismatch")
            else:
                y = base + a[:, None]*(x-base)
                b = bill + a[None, :]*(paid-bill)
            out[variant+"_"+name] = metrics(y, b, risk)
    return dict(seed=seed, model=model, overlap=int((selected & risk).sum()), values=out)


def summarize(rows):
    j = np.random.default_rng(8333).integers(32, size=(5000, 32))
    weights = np.stack([np.bincount(r, minlength=32)/32 for r in j])
    out = {}
    for model in WORLD:
        group = [r for r in rows if r["model"] == model]
        if [r["seed"] for r in group] != list(SEEDS):
            raise ValueError("Seed mismatch")
        values = {k: np.array([r["values"][k] for r in group]) for k in group[0]["values"]}
        summary = {"mean_overlap": float(np.mean([r["overlap"] for r in group]))}
        for variant in VARIANTS:
            for comp in ("baseline", "risk", "uniform", "uniform_idiom"):
                delta = values[variant+"_idiom"]-values[comp if comp=="baseline" else variant+"_"+comp]
                intervals = np.quantile(weights@delta, [.025, .975], axis=0).T
                summary[variant+"-"+comp] = {k: dict(delta=d, ci95=ci.tolist()) for k,d,ci in
                                               zip(METRICS, delta.mean(0), intervals)}
        out[model] = summary
    return out


if __name__ == "__main__":
    tag = hashlib.sha256(version().encode()+Path(__file__).read_bytes()).hexdigest()
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for lo in SEEDS[::4]:
            path = ROOT/".repair-progress"/tag/f"idiom-{lo}.json"
            tasks = [(s, m) for s in range(lo, lo+4) for m in WORLD]
            try:
                obj = json.loads(path.read_text())
                block = obj["rows"]
                if ([(r["seed"], r["model"]) for r in block] != tasks or
                    obj["digest"] != hashlib.sha256(json.dumps(block, sort_keys=True).encode()).hexdigest()):
                    raise ValueError("Invalid cache")
                print("Resume", lo, flush=True)
            except (OSError, ValueError, KeyError, TypeError):
                block = list(pool.map(simulate, tasks))
                digest = hashlib.sha256(json.dumps(block, sort_keys=True).encode()).hexdigest()
                atomic_save(path, dict(digest=digest, rows=block))
                print("Saved", lo, flush=True)
            rows.extend(block)
    atomic_save(ROOT/"data/l2_idiom_repair.json", dict(metrics=METRICS, rows=rows, tag=tag,
                summary=summarize(rows), bootstrap_seed=8333, bootstrap=5000))

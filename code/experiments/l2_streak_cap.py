"""Raise cortical trace caps only during production and overnight updates."""
import random

import numpy as np

import l2_error_timing as ref

SEEDS = range(9401, 9417)
CAPS = {"original": (1.4, 1.4), "prod": (1.4, 1.65),
        "rec": (1.65, 1.4), "both": (1.65, 1.65)}
CELLS = {k: (days, error) for k, days, error in ref.schedules() if k.startswith("e")}
OUTPUT = ref.ROOT/"data/l2_streak_cap.json"


class CapWorld(ref.PathWorld):
    """Use the simulator's update, then restore only its verified clipped excess."""
    def __init__(self, seed, caps):
        super().__init__(seed=seed, separate_spacing_clock=True, params=ref.WORLD["fail_1"][0])
        self.caps = caps
        self.before = {}

    def _decay_item(self, it, t_days):
        super()._decay_item(it, t_days)
        self.before[it.item_id] = it.c_rec, it.c_prod

    def _spacing_multiplier(self, dt_prev, recalled_prod):
        self.mult = super()._spacing_multiplier(dt_prev, recalled_prod)
        return self.mult

    def restore(self, it, rec, prod):
        for field, old, inc, limit in zip(("c_rec", "c_prod"), self.before[it.item_id],
                                          (rec, prod), self.caps, strict=True):
            raw = old+inc
            if getattr(it, field) != min(1.4, raw):
                raise ValueError("Original trace formula changed")
            if raw > 1.4 and limit > 1.4:
                setattr(it, field, min(limit, raw))

    def interact(self, item_id, t_days, mode, *, slot_variant_id):
        obs = super().interact(item_id, t_days, mode, slot_variant_id=slot_variant_id)
        if mode == ref.MODES["P"]:
            # The specified P actions have no waking rest and use canonical tokens.
            wm = self.wm_overload_factor(self._item_meta_public[item_id]["canonical_tokens"])
            self.restore(self.items[item_id], .16*self.mult*wm, .26*self.mult*wm)
        return obs

    def step_sleep(self, t_night, sleep_hours=7.5):
        super().step_sleep(t_night, sleep_hours)
        scale = .085*min(1., sleep_hours/7.5)
        for it in self.items.values():
            if it.exposures and it.h_rec > .05:
                inc = scale*it.h_rec*(1.-.35*it.intrinsic_diff)
                self.restore(it, inc, .25*inc)


def history(seed, ids, days, error, caps):
    w = CapWorld(seed, caps)
    w.items = {i: w.items[i] for i in ids}
    prob = np.ones(len(ids))
    fees = []
    for day in range(29):
        if day == 0:
            fees.append(ref.practice(w, ids, 0, 0, None)[1])
        elif day in days:
            ok = day != error
            p, fee = ref.practice(w, ids, day, days.index(day)+1, ok)
            prob *= p if ok else 1-p
            fees.append(fee)
        w.step_sleep(day+.92)
    if len(fees) != 6 or not np.all((prob > 0) & (prob <= 1)):
        raise ValueError("Invalid exposure or path probability")
    return w, prob, sum(fees)


def verify(path, reference, ids):
    w, p, fee = path
    other, q, cost = reference
    if (w.items != other.items or fee != cost or not np.array_equal(p, q)
            or w.rng.getstate() != other.rng.getstate()):
        raise ValueError("Mismatch before the last practice")
    for a, b in zip(ref.terminal(w, ids), ref.terminal(other, ids), strict=True):
        np.testing.assert_array_equal(a, b)


def run_seed(seed):
    ids = random.Random(71*seed+5).sample(range(240), 40)
    row = {name: {} for name in CAPS}
    for key, (days, error) in CELLS.items():
        for name, caps in CAPS.items():
            arms = [history(seed, ids, days, e, caps) for e in (error, None)]
            if name == "original":
                for path, e in zip(arms, (error, None)):
                    verify(path, ref.history(seed, "F", ids, days, e), ids)
            result = ref.compare(*arms, ids, "F")
            row[name][key] = {k: result[k] for k in ("delta", "identical", "seconds")}
    return dict(seed=seed, results=row)


def summarize(rows):
    if [r["seed"] for r in rows] != list(SEEDS):
        raise ValueError("Expected complete paired seeds")
    draws = np.random.default_rng(9417).integers(len(SEEDS), size=(5000, len(SEEDS)))
    weights = np.stack([np.bincount(v, minlength=len(SEEDS)) for v in draws])/len(SEEDS)

    def estimate(x):
        return dict(mean=x.mean(0).tolist(), ci95=np.quantile(weights@x, [.025, .975], axis=0).T.tolist())

    out, contrast = {}, {}
    for name in CAPS:
        cells = [r["results"][name] for r in rows]
        if any(set(row) != set(CELLS) for row in cells):
            raise ValueError("Incomplete calendar")
        values = {k: np.array([r[k]["delta"] for r in cells]) for k in CELLS}
        means = {j: (values[f"e12_k{j}"]+values[f"e18_k{j}"])/2 for j in (1, 2, 3)}
        contrast[name] = means[3]-means[1]
        out[name] = dict(cells={k: dict(**estimate(x), identical=sum(r[k]["identical"] for r in cells))
                                for k, x in values.items()},
                         streak={str(j): estimate(x) for j, x in means.items()},
                         three_minus_one=estimate(contrast[name]))
    for name in CAPS:
        out[name]["change_vs_original"] = estimate(contrast[name]-contrast["original"])
    return out


if __name__ == "__main__":
    rows = [run_seed(s) for s in SEEDS]
    ref.atomic_save(OUTPUT, dict(metrics=ref.METRICS[:-1], seeds=list(SEEDS), caps=CAPS,
                    schedules=CELLS, bootstrap=5000, bootstrap_seed=9417,
                    rows=rows, summary=summarize(rows)))

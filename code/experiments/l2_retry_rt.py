"""Break ties with observed response times, separately from simulated outcomes."""
import json

import numpy as np
from scipy.special import ndtr

import l2_retry_slot as slot

SEEDS = range(9701, 9725)
OUTPUT = slot.timing.ROOT/"data/l2_retry_rt.json"
COLUMNS = slot.METRICS+["success", "seconds"]
ARMS = ("fifth", "average", "threshold", "integrated")


class Logged(slot.SlotWorld):
    """Record pre-update noise centers for the diagnostic integration only."""
    def _recall_probs(self, it, t_days):
        result = super()._recall_probs(it, t_days)
        self.center = result[4]
        return result

    def interact(self, *args, **kwargs):
        obs = super().interact(*args, **kwargs)
        if 1 <= obs.slot_variant_id <= 5:
            self.log.append((obs.item_id, obs.recalled_prod, obs.rt_ms, self.center))
        return obs


def history(seed, model, ids, gap):
    w = Logged(seed=seed, separate_spacing_clock=True,
               params=slot.timing.WORLD[slot.timing.MODELS[model]][0])
    w.items = {i: w.items[i] for i in ids}
    w.log = []
    days = slot.DAYS+(29-gap,)
    for day in range(29):
        if day == 0 or day in days:
            trial = 0 if not day else days.index(day)+1
            slot.timing.practice(w, ids, day, trial, None)
        w.step_sleep(day+.92)
    item, ok, rt, mu = (np.asarray(x).reshape(5, len(ids)) for x in zip(*w.log))
    np.testing.assert_array_equal(item, np.tile(ids, (5, 1)))
    return w, ok, rt, mu[-1]


def decisions(ok, rt):
    """Use behavior through trial five only. Return deviations from half allocation."""
    if ok.shape != rt.shape or ok.shape[0] != 5 or not np.isfinite(rt).all():
        raise ValueError("Expected five public responses per item")
    run = np.array([slot.run_length(path) for path in ok.T])
    left, right = np.split(run, 2)
    eligible = (left == right) & (left > 0) & (left < 5)

    def favor_fast(t):
        a, b = np.split(t, 2)
        return .5*eligible*np.sign(b-a)

    rules = dict(fifth=favor_fast(rt[-1]), average=favor_fast(rt.mean(0)),
                 threshold=favor_fast((rt[-1] > 1900.).astype(int)))
    return np.where(eligible, left, 0), rules


def diagnostic(mu, eligible):
    # The public value is rounded to .1 ms, after clipping below 450 ms.
    a, b = np.split(ndtr((1900.05-mu)/240.), 2)
    return .5*eligible*(a-b)


def trial(seed, model, gap):
    ids = slot.words(seed)
    w, ok, rt, mu = history(seed, model, ids, gap)
    run, rules = decisions(ok, rt)
    _, flipped = decisions(ok, np.roll(rt, 20, axis=1))
    for name, d in rules.items():
        np.testing.assert_array_equal(d+flipped[name], 0.)
    rules["integrated"] = diagnostic(mu, run > 0)
    left, right = np.split(slot.returns(w, ids, model), 2)
    diff = left-right
    result = dict(counts=np.bincount(run, minlength=5)[1:].tolist(),
                  threshold_pairs=int(np.count_nonzero(rules["threshold"])))
    for name, d in rules.items():
        result[name] = (d @ diff / len(d)).tolist()
    return result


def run_seed(seed):
    return dict(seed=seed, models={m: [trial(seed, m, g) for g in slot.GAPS]
                                   for m in slot.timing.MODELS})


def summarize(rows):
    if [row["seed"] for row in rows] != list(SEEDS):
        raise ValueError("Incomplete simulation")
    n = len(rows)
    draws = np.random.default_rng(9700).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(x, minlength=n)/n for x in draws])

    def estimate(x):
        return dict(mean=x.mean(0).tolist(),
                    ci95=np.quantile(weights @ x, [.025, .975], axis=0).T.tolist(),
                    plus_minus=int(((x[:, 0] > slot.EPS) & (x[:, 1] < -slot.EPS)).sum()),
                    minus_plus=int(((x[:, 0] < -slot.EPS) & (x[:, 1] > slot.EPS)).sum()))

    summary = {}
    for m in slot.timing.MODELS:
        def field(k):
            return np.array([[v[k] for v in row["models"][m]] for row in rows])
        counts = field("counts")
        x = {k: field(k) for k in ARMS}
        x["average_minus_fifth"] = x["average"]-x["fifth"]
        x["threshold_minus_integrated"] = x["threshold"]-x["integrated"]
        summary[m] = dict(counts=counts.sum((0, 1)).tolist(),
                          threshold_pairs=int(field("threshold_pairs").sum()),
                          all={k: estimate(v.mean(1)) for k, v in x.items()},
                          gaps={str(g): dict(counts=counts[:, j].sum(0).tolist(),
                                             fifth=estimate(x["fifth"][:, j]))
                                for j, g in enumerate(slot.GAPS)})
    return summary


if __name__ == "__main__":
    rows = [run_seed(seed) for seed in SEEDS]
    slot.timing.atomic_save(OUTPUT, dict(columns=COLUMNS, gaps=slot.GAPS, draws=5000,
                                        seed=9700, rows=rows, summary=summarize(rows)))

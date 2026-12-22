"""Paired sensitivity grid for spacing and failed production, P/P clock."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product
import json
import math

from l2_delayed_retrieval import BilingualChunkWorld, DelayedPolicy, ROOT, compare, simulate

ARMS = ("v3", "combined")

SEEDS = tuple(range(5101, 5117))
GRID = list(product((0., .25, .55, 1.), (3, 7, 14), (1., .3)))
DEFAULT = (.55, 14, 1.)


def key(params):
    c, cap, failure = params
    return f"c{c:g}_cap{cap}_f{failure:g}" if c else "no_bonus"


class GridWorld(BilingualChunkWorld):
    def __init__(self, *, params, **kwargs):
        super().__init__(**kwargs)
        if self.legacy_double_decay or not self.separate_spacing_clock:
            raise ValueError("Expected single decay and actual practice interval")
        self.params = params

    def _spacing_multiplier(self, dt_prev, recalled_prod):
        c, cap, failure = self.params
        return 1. + c * math.log1p(min(cap, dt_prev)) * (1. if recalled_prod else failure)


class LogPolicy(DelayedPolicy):
    def __init__(self, *, log):
        super().__init__()
        self.log = log

    def observe(self, t_days, action, obs):
        day = int(t_days)
        cost = round(10 * obs.time_cost_sec)
        self.log["mode_counts"][action.mode.name] += 1
        self.log["daily_ds"][day] += cost
        # train_day passes the end of the action and includes all surcharges.
        self.log["intro_ds"].setdefault(action.item_id, round(t_days * 864000) - cost)
        return super().observe(t_days, action, obs)


def episode(task):
    seed, params, arm = task
    log = dict(mode_counts=Counter(), daily_ds=[0] * 30, intro_ds={})
    result = simulate((seed, "PP", arm, partial(GridWorld, params=params),
                       partial(LogPolicy, log=log)))
    daily = [v / 10 for v in log["daily_ds"]]
    if not (len(log["intro_ds"]) == result["coverage"] == 240 and
            max(daily) == result["max_day"] <= 720 and
            sum(daily) == result["seconds"] and
            sum(log["mode_counts"].values()) == result["trials"]):
        raise ValueError("Exposure or billing mismatch")
    if params == DEFAULT and result != simulate((seed, "PP", arm)):
        raise ValueError("Default must match uninstrumented simulation")
    return dict({k: result[k] for k in ("seed", "seconds", "max_day", "coverage", "trials",
                                        "30", "60", "90")},
                daily_seconds=daily, mode_counts=log["mode_counts"], intro_ds=log["intro_ds"])


if __name__ == "__main__":
    cells = [dict(coefficient=c, cap_days=cap, failure_fraction=f, key=key((c, cap, f)))
             for c, cap, f in GRID]
    data = {}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for params in GRID:
            name = key(params)
            if name in data:
                continue  # At zero coefficient all six settings coincide exactly.
            tasks = [(s, params, arm) for arm in ARMS for s in SEEDS]
            rows = list(pool.map(episode, tasks))
            data[name] = {arm: rows[i:i + len(SEEDS)] for i, arm in
                          zip(range(0, len(rows), len(SEEDS)), ARMS)}
            for arm in ARMS:
                if [r["seed"] for r in data[name][arm]] != list(SEEDS):
                    raise ValueError("Mismatched seeds")
            print(name, flush=True)
    out = dict(seeds=SEEDS, bootstrap=5000, bootstrap_seed=31001, grid=cells,
               summary=compare(data), episodes=data)
    (ROOT / "data/l2_gain_grid.json").write_text(json.dumps(out, allow_nan=False) + "\n",
                                                 encoding="utf-8")

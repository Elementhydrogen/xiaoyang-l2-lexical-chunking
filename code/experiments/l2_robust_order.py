"""Order selection and locked validation with matched items, times and RNG."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
import random

import numpy as np

from l2_gain_grid import GridWorld
from l2_order_control import MODES, ORDERS, ROOT, play

WORLD = {f"{name}_{scale:g}": (params, scale)
         for name, params in [("base", (.55, 14, 1.)), ("none", (0., 14, 1.)),
                              ("fail", (.55, 14, .30))]
         for scale in (.5, 1., 2.)}
REFERENCE = "SPSP"
CELLS = [(name, d, metric) for name in WORLD for d in ("30", "60")
         for metric in ("R_prod", "Xfer", "Calque_Err")]
DEV = range(6101, 6113)
TEST = range(6201, 6233)
FOLLOWUP = range(6301, 6333)
CROSS = ("base_1", "base_2", "fail_1", "fail_2")


def train(seed, setting, orders, items):
    params, scale = WORLD[setting]
    w = GridWorld(seed=seed, separate_spacing_clock=True, params=params)
    w.production_tau_scale = scale
    daily, modes = [], Counter()
    for day in range(30):
        cycle, batch = divmod(day, 6)
        cost_ds = 0
        for j in range(40):
            item = items[40 * batch + j]
            code = ("I" + orders[j])[cycle]
            modes[code] += 1
            if w.items[item].exposures != cycle:
                raise ValueError("Unexpected practice count")
            res = w.interact(item, day + .75 + 18 * j / 86400, MODES[code],
                             slot_variant_id=cycle)
            ds = round(10 * res.time_cost_sec) + (8 if code == "P" else 0)
            if not 0 < ds <= 180:
                raise ValueError("Slot overrun")
            cost_ds += ds
        daily.append(cost_ds / 10)
        w.step_sleep(day + .92)
    if modes != {"I": 240, "S": 480, "P": 480}:
        raise ValueError("Unexpected dose")
    row = dict(seconds=sum(daily), max_day=max(daily), daily_seconds=daily, mode_counts=modes)
    for day in range(30, 91):
        if day in (30, 60, 90):
            row[str(day)] = w.evaluate_all(day)
        if day < 90:
            w.step_sleep(day + .92)
    return row, w.rng.getstate()


def trial(task):
    seed, setting, mix = task
    items = list(GridWorld(seed=seed, separate_spacing_clock=True, params=WORLD[setting][0]).item_ids)
    random.Random(31 * seed).shuffle(items)
    plans = {k: [k] * 40 for k in ORDERS}
    if seed in FOLLOWUP:
        plans = {k: plans[k] for k in ("SSPP", "SPSP")}
    if mix is not None:
        # Each batch has 40 positions; shuffled lexicon binds items to positions.
        plans["mix"] = [k for k, units in zip(ORDERS, mix) for _ in range(4 * units)]
    arms = {}
    anchor = None
    for k, plan in plans.items():
        arms[k], state = train(seed, setting, plan, items)
        if anchor is not None and state != anchor:
            raise RuntimeError("Random streams diverged")
        anchor = state
    return arms


def paths(pool, seeds, mix=None, models=WORLD):
    out = []
    for seed in seeds:
        runs = pool.map(trial, [(seed, name, mix) for name in models])
        out.append(dict(seed=seed, settings=dict(zip(models, runs))))
    return out


def matrix(rows, names):
    # Uniform units (percentage points). Higher is always better in this matrix.
    return np.array([[[(-100 if m == "Calque_Err" else 100) * row["settings"][s][a][d][m]
                       for s, d, m in CELLS] for a in names] for row in rows])


def partitions(n, k):
    if k == 1:
        yield [n]
    else:
        for i in range(n + 1):
            for rest in partitions(n - i, k - 1):
                yield [i] + rest


def choose(dev):
    x = matrix(dev, ORDERS).mean(0)
    target = x.max(0)
    gaps = (target - x).max(1)
    candidates = np.array(list(partitions(10, len(ORDERS))))
    worst = (target - (candidates / 10) @ x).max(1)
    idx = worst.argmin()
    return dict(single=ORDERS[gaps.argmin()], mix_tenths=candidates[idx].tolist(),
                grid_size=len(candidates), dev_gap_pp=dict(zip(ORDERS, gaps.tolist()), mix=worst[idx]))


def analyze(test, single):
    names = [*ORDERS, "mix"]
    x = matrix(test, names)
    mean = x.mean(0)
    ref = names.index(REFERENCE)
    # Compare against best *pure* arm per cell in this validation sample.
    gaps = mean[:-1].max(0) - mean
    idx = np.random.default_rng(6521).integers(len(test), size=(5000, len(test)))
    weights = np.array([np.bincount(i, minlength=len(test)) for i in idx]) / len(test)
    draws = (weights @ x.reshape(len(test), -1)).reshape(len(idx), len(names), -1)
    boot = (draws[:, :-1, :].max(1, keepdims=True) - draws).max(2)
    out = {}
    for j, name in enumerate(names):
        effect = mean[j] - mean[ref]
        limits = np.quantile(draws[:, j] - draws[:, ref], [.025, .975], axis=0).T
        out[name] = dict(max_gap_pp=float(gaps[j].max()), worst_cell=CELLS[gaps[j].argmax()],
                         max_gap_vs_ref_pp=float(gaps[j].max() - gaps[ref].max()),
                         ci95_vs_ref=np.quantile(boot[:, j] - boot[:, ref], [.025, .975]).tolist(),
                         cells_ahead=int((effect > 0).sum()), cells_behind=int((effect < 0).sum()),
                         favorable_vs_ref_pp=effect.tolist(), ci95_cells=limits.tolist())
    out["mix"]["vs_locked_single"] = dict(
        pp=float(gaps[-1].max() - gaps[names.index(single)].max()),
        ci95=np.quantile(boot[:, -1] - boot[:, names.index(single)], [.025, .975]).tolist())
    return out


def followup(rows):
    # Exploratory 2x2 replication planned only after viewing the first validation set.
    results = {}
    draws = np.random.default_rng(6521).integers(len(rows), size=(5000, len(rows)))

    def summary(x):
        return dict(pp=float(x.mean()), ci95=np.quantile(x[draws].mean(1), [.025, .975]).tolist())

    effects = {}
    for setting in CROSS:
        x = np.array([[100 * (g["SSPP"][d]["R_prod"] - g["SPSP"][d]["R_prod"])
                       for d in ("30", "60")] for row in rows for g in [row["settings"][setting]]])
        effects[setting] = x
        results[setting] = dict(D30=summary(x[:, 0]), D60=summary(x[:, 1]),
                                reversals=int(((x[:, 0] > 0) & (x[:, 1] < 0)).sum()))
    interaction = (effects["fail_2"] - effects["fail_1"]) - (effects["base_2"] - effects["base_1"])
    results["interaction"] = dict(D30=summary(interaction[:, 0]), D60=summary(interaction[:, 1]))
    return results


def check_original():
    recorded = json.loads((ROOT / "data/l2_order_control.json").read_text())[0]
    seed = recorded["seed"]
    actual = trial((seed, "base_1", None))
    stripped = {k: {m: v for m, v in row.items() if m not in ("daily_seconds", "mode_counts")}
                for k, row in actual.items()}
    if play(seed) != recorded or stripped != recorded["outcomes"]:
        raise ValueError("Cannot reproduce original trajectories")
    return seed


if __name__ == "__main__":
    anchor = check_original()
    with ProcessPoolExecutor(max_workers=4) as pool:
        dev = paths(pool, DEV)
        locked = choose(dev)
        print("Selection locked", locked, flush=True)
        test = paths(pool, TEST, locked["mix_tenths"])
        follow = paths(pool, FOLLOWUP, models=CROSS)
    out = dict(followup=followup(follow), followup_rows=follow, settings=WORLD, orders=ORDERS, cells=CELLS, reference=REFERENCE, anchor_seed=anchor,
               bootstrap_seed=6521, draws=5000, selection=locked,
               validation=analyze(test, locked["single"]), development=dev, test=test)
    (ROOT / "data/l2_robust_order.json").write_text(json.dumps(out, allow_nan=False) + "\n")

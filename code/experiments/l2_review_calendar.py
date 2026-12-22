"""Five fixed waves. Compare calendar times AND time since stopping."""
import json
import random
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from statistics import fmean

import numpy as np
from l2_order_control import BilingualChunkWorld, MODES, ROOT

PRESET = {
    "early": (0, 6, 12, 18, 24),
    "last_only": (0, 6, 12, 18, 54),
    "uniform": (0, 13, 27, 40, 54),
    "expanding": (0, 6, 16, 32, 54),
    "contracting": (0, 22, 38, 48, 54),
    "shift": (30, 36, 42, 48, 54),
}
GRID = [(0, *middle, 54) for middle in combinations(range(6, 54, 6), 3)]
WORLDS = ("practice", "no_bonus", "success")
ENDPOINTS = (30, 45, 60, 75, 90, 120)


class CalendarWorld(BilingualChunkWorld):
    def _spacing_multiplier(self, dt_prev, recalled_prod):
        if self.condition == "no_bonus" or (self.condition == "success" and not recalled_prod):
            return 1.0
        return super()._spacing_multiplier(dt_prev, recalled_prod)


def run(task):
    seed, condition, starts = task
    w = CalendarWorld(seed=seed, separate_spacing_clock=True)
    w.condition = condition
    items = list(w.item_ids)
    random.Random(31 * seed).shuffle(items)
    calendar = {start + batch: (cycle, batch) for cycle, start in enumerate(starts)
                for batch in range(6)}
    assert len(calendar) == 30 and max(calendar) < 60
    daily = []
    scores = {}
    for day in range(120):
        if day in calendar:
            cycle, batch = calendar[day]
            code = "ISPSP"[cycle]
            billed = 0
            for j in range(40):
                item = items[batch * 40 + j]
                res = w.interact(item, day + .75 + j * 18 / 86400, MODES[code],
                                 slot_variant_id=cycle)
                cost = round(10 * res.time_cost_sec) + (8 if code == "P" else 0)
                if cost > 180:
                    raise RuntimeError("18s slot exceeded")
                billed += cost
            daily.append(billed / 10)
        w.step_sleep(day + .92)
        if day + 1 in ENDPOINTS:
            vals = w.evaluate_all(day + 1)
            scores[str(day + 1)] = {k: vals[k] for k in ("R_prod", "Xfer", "Calque_Err", "R_rec")}
    assert all(it.exposures == 5 for it in w.items.values())
    return dict(seed=seed, seconds=sum(daily), max_day=max(daily), scores=scores)


def select(pool):
    seeds = range(3101, 3107)
    matrix = []
    for slots in GRID:
        record = {}
        for world in WORLDS:
            rows = list(pool.map(run, [(s, world, slots) for s in seeds]))
            for day in ("30", "45", "90"):
                record[world + "_" + day] = fmean(r["scores"][day]["R_prod"] for r in rows)
        matrix.append(record)
    best = {k: max(r[k] for r in matrix) for k in matrix[0]}
    winners = {}
    for label in ("delayed", "balanced"):
        for row in matrix:
            row[label] = 100 * max(best[k] - row[k] for k in best
                                   if label == "balanced" or k.endswith("_90"))
        winners[label] = GRID[min(range(len(GRID)), key=lambda j: matrix[j][label])]
    return winners, [dict(starts=slots, **row) for slots, row in zip(GRID, matrix)]


def contrast(rows, ref, day, refday, key="R_prod"):
    assert [r["seed"] for r in rows] == [r["seed"] for r in ref]
    delta = np.array([100 * (a["scores"][str(day)][key] - b["scores"][str(refday)][key])
                      for a, b in zip(rows, ref)])
    draws = np.random.default_rng(7123).integers(len(rows), size=(5000, len(rows)))
    return dict(pp=float(delta.mean()), ci95=np.quantile(delta[draws].mean(1), [.025, .975]).tolist())


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        winners, grid = select(pool)
        plans = {**PRESET, **winners}
        print(plans, flush=True)
        data = {}
        for model in WORLDS:
            runs = {name: list(pool.map(run, [(s, model, plan) for s in range(3201, 3233)]))
                    for name, plan in plans.items()}
            estimates = {}
            for name, rows in runs.items():
                estimates[name] = {
                    "mean_percent": {d: {k: 100*fmean(r["scores"][d][k] for r in rows)
                                         for k in rows[0]["scores"][d]} for d in rows[0]["scores"]},
                    "D90_vs_early": contrast(rows, runs["early"], 90, 90),
                    "D90_vs_uniform": contrast(rows, runs["uniform"], 90, 90),
                    "rest30_vs_early": contrast(rows, runs["early"], 60 if name == "early" else 90, 60),
                    "rest60_vs_early": contrast(rows, runs["early"], 90 if name == "early" else 120, 90)}
            data[model] = dict(estimates=estimates, episodes=runs)
    path = ROOT / "data/l2_review_calendar.json"
    path.write_text(json.dumps(dict(plans=plans, development=grid, validation=data),
                               allow_nan=False) + "\n", encoding="utf-8")

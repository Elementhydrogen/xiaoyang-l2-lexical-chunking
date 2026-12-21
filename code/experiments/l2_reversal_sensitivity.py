"""Red-team paired production readout and retention sensitivity, LexiChunk L2.

Run from repo root: python3 -B code/experiments/l2_reversal_sensitivity.py
"""
import copy
import json
import random
from concurrent.futures import ProcessPoolExecutor
from statistics import fmean

from run_l2_innovation_stress import ROOT, init, train_day

SEEDS = list(range(1301, 1333))
BOOT = 3000
ARMS = ("v3", "fewest_reviews")
# 100,000 ms forces the built-in sigmoid onto its upper plateau.
DEADLINES = (1600, 2800, 4000, 100000)
DEFAULT = 2800
DAYS = (30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 45, 50, 60, 75, 90)
TERMINAL = (30, 60)


def score(world, day, deadline):
    original = world.rt_deadline_ms
    world.rt_deadline_ms = deadline
    try:
        return world.evaluate_all(day)
    finally:
        world.rt_deadline_ms = original


def readouts(world, day):
    """For the same latent state, vary the production deadline only."""
    default = score(world, day, DEFAULT)
    record = {"P": default["R_prod"], "X": default["Xfer"]}
    if day in TERMINAL:
        for ms in DEADLINES:
            if ms != DEFAULT:
                s = score(world, day, ms)
                record[f"P_{ms}"] = s["R_prod"]
                record[f"X_{ms}"] = s["Xfer"]
        # A signed decomposition. The gate subtracts from ungated production;
        # the penalty is evaluated itemwise inside the simulator.
        record["gate_penalty"] = record["P_100000"] - record["P"]
        record["receptive"] = default["R_rec"]
        record["idiom_production"] = default["Idiom_R_prod"]
        record["collocation_transfer"] = default["Colloc_Xfer"]
        record["calque"] = default["Calque_Err"]
    return record


def retention(world, gain_hours):
    """Keep one decay step per day even when the consolidation gain is zero."""
    states = {30: readouts(world, 30)}
    for day in range(30, 90):
        world.step_sleep(day + 0.92, sleep_hours=gain_hours)
        if day + 1 in DAYS:
            states[day + 1] = readouts(world, day + 1)
    return states


def paired(seed):
    base, pol = init(seed, legacy=False)
    if getattr(base, "separate_spacing_clock", False):
        raise RuntimeError("This study requires the historical shared clock")
    prefix = [train_day(base, pol, day) for day in range(26)]
    arms, grids = {}, {}
    for arm in ARMS:
        world, policy = copy.deepcopy((base, pol))
        policy.arm = arm
        spent = prefix[:]
        for day in range(26, 30):
            world.rng.seed(100 * seed + day)
            spent.append(train_day(world, policy, day))
        if max(spent) > 720 or len(world.items) != 240:
            raise ValueError("Unexpected budget or curriculum")
        # Exploratory D30 grid motivated by the change at 1600 ms.
        grids[arm] = {ms: score(world, 30, ms)["R_prod"] for ms in range(1600, 2801, 50)}
        arms[arm] = {
            "seconds": sum(spent), "max_daily_seconds": max(spent),
            "coverage": sum(it.exposures > 0 for it in world.items.values()),
            "normal": retention(copy.deepcopy(world), 7.5),
            "zero_gain": retention(world, 0.0),
        }
    return {"seed": seed, "arms": arms, "D30_grid_delta_pp": {
        ms: 100 * (grids[ARMS[1]][ms] - grids[ARMS[0]][ms]) for ms in grids[ARMS[0]]}}


def summarize(rows):
    rng = random.Random(2612)
    n = len(rows)
    draws = [rng.choices(range(n), k=n) for _ in range(BOOT)]

    def stats(values):
        boot = sorted(fmean(values[j] for j in sample) for sample in draws)
        return {"delta_pp": fmean(values), "positive": sum(x > 0 for x in values),
                "negative": sum(x < 0 for x in values),
                "ci95_pp": [boot[BOOT // 40], boot[-1 - BOOT // 40]]}

    def differences(gain, day, metric):
        return [100 * (row["arms"][ARMS[1]][gain][day][metric] -
                       row["arms"][ARMS[0]][gain][day][metric]) for row in rows]

    out = {}
    for gain in ("normal", "zero_gain"):
        by_day = {}
        for day in DAYS:
            by_day[day] = {}
            for metric in rows[0]["arms"]["v3"][gain][day]:
                result = stats(differences(gain, day, metric))
                for arm in ARMS:
                    result[arm + "_pct"] = 100 * fmean(row["arms"][arm][gain][day][metric] for row in rows)
                by_day[day][metric] = result
        reversals = {}
        for ms in DEADLINES:
            metric = "P" if ms == DEFAULT else f"P_{ms}"
            pairs = list(zip(differences(gain, 30, metric), differences(gain, 60, metric)))
            reversals[ms] = sum(x > 0 and y < 0 for x, y in pairs)
        out[gain] = {"days": by_day, "positive30_negative60": reversals}
    out["D60_normal_minus_zero_gain"] = {
        metric: stats([a - b for a, b in zip(differences("normal", 60, metric),
                                             differences("zero_gain", 60, metric))])
        for metric in ("P", "X", "P_100000")}
    out["D30_grid_delta_pp"] = {
        ms: stats([r["D30_grid_delta_pp"][ms] for r in rows])
        for ms in rows[0]["D30_grid_delta_pp"]}
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(paired, SEEDS))
    result = {"seeds": SEEDS, "learner_model": "single decay, shared spacing clock",
              "delta": "fewest_reviews minus v3", "bootstrap": BOOT, "bootstrap_seed": 2612,
              "deadlines_ms": DEADLINES, "summary": summarize(rows), "episodes": rows}
    dest = ROOT / "data" / "l2_reversal_sensitivity.json"
    dest.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(dest)

"""Move the final or penultimate practice within adjacent pairs of days."""
import copy
import json
import random
from concurrent.futures import ProcessPoolExecutor
from statistics import fmean

import numpy as np

from l2_robust_order import GridWorld, MODES, ROOT, WORLD, train

WAVES = {4: range(7501, 7533), 3: range(7601, 7633)}
ARMS = ("even", "swap", "late", "early")
OUTCOMES = ("D30", "D60", "flag30", "flag60", "other60", "matched", "flag_matched",
            "transfer60", "seconds", "flag_day")


def practice(w, i, day, j, cycle):
    if w.items[i].exposures != cycle:
        raise ValueError("Unexpected practice number")
    code = "ISPSP"[cycle]
    obs = w.interact(i, day + .75 + j*18/86400, MODES[code], slot_variant_id=cycle)
    cost = round(obs.time_cost_sec * 10) + (8 if code == "P" else 0)
    if not 0 < cost <= 180:
        raise ValueError("Time overrun")
    return obs, cost


def trial(task):
    seed, setting, wave = task
    start = 6*wave
    params, scale = WORLD[setting]
    w = GridWorld(seed=seed, separate_spacing_clock=True, params=params)
    w.production_tau_scale = scale
    items = list(w.item_ids)
    random.Random(31*seed).shuffle(items)
    signals, spent = {}, []
    for day in range(start):
        cycle, batch = divmod(day, 6)
        bill = 0
        for j in range(40):
            index = batch*40 + j
            obs, cost = practice(w, items[index], day, j, cycle)
            bill += cost
            if cycle == 2:  # observed first timed production, before any reassignment
                signals[index] = (int(obs.recalled_prod), -obs.rt_ms, index)
        spent.append(bill/10)
        w.step_sleep(day + .92)
    risk = sorted(signals, key=signals.get)
    flagged, other = risk[:48], risk[48:]
    # Pair each slot with the same slot on the adjacent day of the selected cycle.
    slots = {arm: list(range(240)) for arm in ARMS}
    for k in range(240):
        if k//40 % 2:
            continue
        high, low = sorted([k, k+40], key=signals.get)
        for arm, pair in [("swap", (k+40, k)), ("late", (low, high)), ("early", (high, low))]:
            slots[arm][k], slots[arm][k+40] = pair
    states = {}
    rng = copy.deepcopy(w.rng)
    for k in range((5-wave)*240):
        states[k] = rng.getstate()
        for _ in range(3):
            rng.random()
        rng.gauss(0, 240)
    out, vectors = {}, {}
    for arm, seq in slots.items():
        if sorted(seq) != list(range(240)):
            raise ValueError("Invalid permutation")
        model = copy.deepcopy(w)
        daily = spent.copy()
        final = [None]*240
        aligned = [None]*240
        for day in range(start, 60):
            if day < 30:
                bill = 0
                for j in range(40):
                    cycle, batch = divmod(day, 6)
                    pos = batch*40+j
                    k = seq[pos] if cycle == wave else pos
                    if k % 40 != j or abs(batch-k//40) > 1:
                        raise ValueError("Invalid shift")
                    model.rng.setstate(states[240*(cycle-wave)+k])
                    _, cost = practice(model, items[k], day, j, cycle)
                    bill += cost
                    if cycle == 4:
                        final[k] = day+1
                daily.append(bill/10)
            model.step_sleep(day+.92)
            if day == 29:
                p30 = [100*model._recall_probs(model.items[i], 30)[1] for i in items]
            if day >= 54:
                for k in range(240):
                    if day+1 == final[k]+30:
                        aligned[k] = 100*model._recall_probs(model.items[items[k]], day+1)[1]
        p60 = [100*model._recall_probs(model.items[i], 60)[1] for i in items]
        score = model.evaluate_all(60)
        if not all(it.exposures == 5 for it in model.items.values()) or max(daily) > 720:
            raise ValueError("Dose mismatch")
        vectors[arm] = np.array([p30, p60, aligned])
        out[arm] = dict(D30=fmean(p30), D60=fmean(p60),
                        flag30=fmean(p30[k] for k in flagged), flag60=fmean(p60[k] for k in flagged),
                        other60=fmean(p60[k] for k in other), matched=fmean(aligned),
                        flag_matched=fmean(aligned[k] for k in flagged),
                        transfer60=100*score["Xfer"], seconds=sum(daily), daily=daily,
                        flag_day=fmean(final[k] for k in flagged))
        if seed == WAVES[wave].start and arm == "even":
            ref, _ = train(seed, setting, ["SPSP"]*40, items)
            if score != ref["60"] or daily != ref["daily_seconds"]:
                raise ValueError("Original trajectory mismatch")
    if not np.array_equal(vectors["even"]+vectors["swap"], vectors["late"]+vectors["early"]):
        raise ValueError("Item-wise random expectation failed")
    out["random"] = {k: (out["even"][k]+out["swap"][k])/2 for k in OUTCOMES}
    return out


def summarize(rows):
    draws = np.random.default_rng(7566).integers(0, len(rows), (5000, len(rows)))
    result = {}
    for setting in WORLD:
        group = [r["models"][setting] for r in rows]
        values = {arm: np.array([[r[arm][k] for k in OUTCOMES] for r in group])
                  for arm in (*ARMS, "random")}
        contrasts = {}
        for name in ("late", "early"):
            for ref in ("even", "random"):
                d = values[name] - values[ref]
                limits = np.quantile(d[draws].mean(1), [.025, .975], axis=0).T
                contrasts[name+"-"+ref] = {k: dict(mean=float(d[:, j].mean()),
                        ci95=limits[j].tolist(), positive=int((d[:, j] > 0).sum()))
                        for j, k in enumerate(OUTCOMES)}
        result[setting] = contrasts
    return result


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        for wave, seeds in WAVES.items():
            tasks = [(seed, setting, wave) for seed in seeds for setting in WORLD]
            runs = pool.map(trial, tasks)
            rows = [dict(seed=seed, models={key: next(runs) for key in WORLD}) for seed in seeds]
            result = dict(wave=wave+1, episodes=rows, summary=summarize(rows), draws=5000, bootstrap_seed=7566)
            name = "l2_last_pair" if wave == 4 else "l2_penultimate_pair"
            (ROOT/"data"/(name+".json")).write_text(json.dumps(result, allow_nan=False)+"\n")

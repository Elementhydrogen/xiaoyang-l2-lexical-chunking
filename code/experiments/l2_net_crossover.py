"""Follow-up: hold each prefix and all choices fixed while switching last-day gains."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import json

import numpy as np

from l2_net_return import (M, ROOT, WORLD, EPS, atomic_save, features, policies, prefix,
                           tag)

SEEDS = range(8601, 8617)
WORLDS = ("base_1", "none_1", "fail_1")
CONTROLS = ("priority", "short")


def direct(w, p, ids, mask, rule, daily):
    """Replay just the 40 chosen actions. Readouts never update training state."""
    w = deepcopy(w)
    w.params, scale = WORLD[rule]
    if scale != w.production_tau_scale:
        raise ValueError("Decay must stay fixed")
    bill = []
    for k in np.flatnonzero(mask):
        i = ids[k]
        obs = w.interact(i, 29.75+18*len(bill)/86400, M.L2_P5_PROD_RT_LADDER,
                         slot_variant_id=p.states_v2[i].slot_counter+1)
        bill.append(round(obs.time_cost_sec*10)+8)
    if len(bill) != 40 or max(bill) > 180:
        raise ValueError("Slot violation")
    trajectory = []
    for day in range(30, 91):
        w.step_sleep(day-1+.92)
        if daily or day in (30, 60, 90):
            trajectory.append(100*w.evaluate_all(day)["R_prod"])
    return np.array(trajectory), bill, w.rng.getstate()


def experiment(task):
    seed, history, table = task
    w, p, ids, _ = prefix(seed, history)
    masks = policies(features(p, ids), table)
    rows, checks = [], {}
    for rule in WORLDS:
        scores = {}
        for name in (*CONTROLS, "long"):
            path, bill, state = direct(w, p, ids, masks[name], rule, history == rule == "base_1")
            if checks.setdefault(name, (bill, state)) != (bill, state):
                raise ValueError("Clock or stream mismatch")
            scores[name] = path
        row = dict(seed=seed, history=history, rule=rule)
        for name in CONTROLS:
            delta = scores["long"]-scores[name]
            row[name] = delta[[0, len(delta)//2, -1]].tolist()
            if history == rule == "base_1":
                row[name+"_daily"] = delta.tolist()
        rows.append(row)
    return rows


def summarize(rows):
    results = {}
    for h in WORLDS:
        for rule in WORLDS:
            sub = [r for r in rows if (r["history"], r["rule"]) == (h, rule)]
            if [r["seed"] for r in sub] != list(SEEDS):
                raise ValueError("Missing or mismatched seeds")
            out = {}
            for name in CONTROLS:
                d = np.array([r[name] for r in sub])
                entry = dict(mean=d.mean(0).tolist(),
                             plus_minus=int(((d[:, 0] > EPS) & (d[:, 1] < -EPS)).sum()),
                             minus_plus=int(((d[:, 0] < -EPS) & (d[:, 1] > EPS)).sum()))
                if rule == h == "base_1":
                    avg = np.array([r[name+"_daily"] for r in sub]).mean(0)
                    entry["daily"] = avg.tolist()
                    entry["first_switch"] = next((30+i for i, x in enumerate(avg)
                                                  if np.sign(avg[0])*x < -EPS), None)
                out[name] = entry
            results[h+"/"+rule] = out
    return results


if __name__ == "__main__":
    source = json.loads((ROOT/"data/l2_net_return.json").read_text())
    if source["tag"] != tag() or set(SEEDS).intersection(source["development"]+source["test"]):
        raise ValueError("Regenerate main results or check seeds")
    table = {tuple(k): (n, pred) for k, n, pred in source["table"]}
    rows = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for start in SEEDS[::4]:
            tasks = [(s, h, table) for s in range(start, start+4) for h in WORLDS]
            for group in pool.map(experiment, tasks):
                rows.extend(group)
            atomic_save(ROOT/".repair-progress"/source["tag"]/"crossover.json", rows)
    atomic_save(ROOT/"data/l2_net_crossover.json", dict(source=source["tag"], days=[30, 60, 90],
                seeds=list(SEEDS), rows=rows, summary=summarize(rows)))

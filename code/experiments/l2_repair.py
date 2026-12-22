"""Paired fourth-wave substitutions with resumable, content-keyed batches."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import copy
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import tempfile

import numpy as np
from l2_order_control import Mode
from l2_robust_order import GridWorld, MODES, ROOT, WORLD, train

ACTIONS = ("C45", "P", "C25", "C60")
GROUPS = {"main": 8101, "strict": 8201}
METRICS = ["D30", "D60", "D90", "transfer60", "error60",
           "flag30", "flag60", "flag90", "flag_transfer60", "flag_error60", "seconds"]


def day_step(w, items, day, signals, cost, chosen, action):
    cycle, batch = divmod(day, 6)
    for j in range(40):
        k = batch*40+j
        iid = items[k]
        if w.items[iid].exposures != cycle:
            raise ValueError("Misaligned dose")
        code = action if cycle == 3 and chosen[k] else "ISPSP"[cycle]
        correction = code.startswith("C")
        mode = Mode.L2_P4_NMPH_MINIMAL_PAIR if correction else MODES[code]
        obs = w.interact(iid, day+.75+18*j/86400, mode, slot_variant_id=cycle,
                         coactivation_a=int(code[1:])/100 if correction else 0.)
        if cycle == 2:
            signals[k] = (obs.recalled_prod, obs.calque_error, obs.rt_ms)
        ds = round(10*obs.time_cost_sec)+(8 if code == "P" else 0)
        if not 0 < ds <= 180:
            raise ValueError("Slot time exceeded")
        cost[cycle, k] = ds
    w.step_sleep(day+.92)


def finish(w, items, costs, action, chosen):
    w = copy.deepcopy(w)
    costs = costs.copy()
    for day in range(18, 30):
        day_step(w, items, day, None, costs, chosen, action)
    if not costs.all() or not all(i.exposures == 5 for i in w.items.values()):
        raise ValueError("Incomplete practice")
    scores = []
    for day in range(30, 91):
        if day in (30, 60, 90):
            values = [w._recall_probs(w.items[i], day)[1:4] for i in items]
            scores.append(np.array(values)*100)
        if day != 90:
            w.step_sleep(day+.92)
    return np.column_stack((scores[0][:, 0], scores[1][:, 0], scores[2][:, 0],
                            scores[1][:, 1:])), costs, w.rng.getstate()


def metrics(x, costs, flag):
    daily = costs.reshape(30, 40).sum(axis=1)/10
    if daily.max() > 720:
        raise RuntimeError("Daily budget violation")
    return [*x.mean(axis=0), *x[flag].mean(axis=0), float(daily.sum())]


def trial(task):
    group, seed, setting = task
    params, scale = WORLD[setting]
    world = GridWorld(seed=seed, params=params, separate_spacing_clock=True)
    world.production_tau_scale = scale
    items = list(world.item_ids)
    random.Random(31*seed).shuffle(items)
    cost = np.zeros((5, 240), dtype=int)
    signals = {}
    for day in range(18):
        day_step(world, items, day, signals, cost, None, None)

    def priority(i):
        ok, literal, ms = signals[i]
        return (ok and not (group == "strict" and literal), -ms, i)

    def mask(key):
        use = np.zeros(240, dtype=bool)
        use[sorted(signals, key=key)[:48]] = True
        return use

    flag = mask(priority)
    literal = mask(lambda i: (not signals[i][1], *priority(i)))
    base, base_cost, stream = finish(world, items, cost, "S", np.zeros(240, bool))
    rows = {"baseline": metrics(base, base_cost, flag)}
    if seed == GROUPS[group]:
        ref, _ = train(seed, setting, ["SPSP"]*40, items)
        for j, d in enumerate(("30", "60", "90")):
            if abs(rows["baseline"][j] - 100*ref[d]["R_prod"]) > 1e-10:
                raise RuntimeError("Baseline mismatch")
        if rows["baseline"][-1] != ref["seconds"]:
            raise RuntimeError("Cost mismatch")
    for action in ACTIONS:
        x, c, state = finish(world, items, cost, action, np.ones(240, bool))
        if stream != state:
            raise RuntimeError("Random streams diverged")
        rows[action+"_all"] = metrics(x, c, flag)
        # These actions have no cross-item effects. Check that fact with a
        # direct replay of each targeted policy on the first seed of every cell.
        for label, chosen in (("flag", flag), ("literal", literal)):
            blend = np.where(chosen[:, None], x, base)
            bill = np.where(chosen[None, :], c, base_cost)
            if seed == GROUPS[group]:
                direct, paid, state = finish(world, items, cost, action, chosen)
                if stream != state or not np.array_equal(blend, direct) or not np.array_equal(bill, paid):
                    raise RuntimeError("Cannot combine item trajectories")
            rows[action+"_"+label] = metrics(blend, bill, flag)
        rows[action+"_random"] = (.8*np.array(rows["baseline"])+.2*np.array(rows[action+"_all"])).tolist()
    return dict(group=group, seed=seed, setting=setting, values=rows,
                overlap=int((flag & literal).sum()), literal_count=sum(v[1] for v in signals.values()),
                failed=sum(not v[0] for v in signals.values()))


def atomic_save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        json.dump(data, f, allow_nan=False, sort_keys=True, separators=(",", ":"))
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def version():
    h = hashlib.sha256()
    for folder in ("experiments", "l2_sim"):
        files = sorted((ROOT/"code"/folder).glob("*.py"))
        for path in files:
            if folder == "experiments" and path.stem not in {
                "l2_repair", "l2_order_control", "l2_robust_order", "l2_gain_grid",
                "l2_delayed_retrieval", "run_l2_innovation_stress",
                "run_l2_benchmark_s1", "run_l2_benchmark_s2", "run_l2_benchmark_s3"
            }:
                continue
            h.update(path.name.encode()+b"\0"+path.read_bytes())
    h.update(repr((sys.version_info[:3], np.__version__, WORLD, GROUPS)).encode())
    return h.hexdigest()


def save_batch(folder, tag, tasks, pool):
    path = folder/f"{tasks[0][0]}-{tasks[0][1]}.json"
    if path.exists():
        try:
            obj = json.loads(path.read_text())
            payload = json.dumps(obj["rows"], sort_keys=True, allow_nan=False).encode()
            keys = [(r["group"], r["seed"], r["setting"]) for r in obj["rows"]]
            if (obj["tag"] == tag and keys == tasks and
                    hashlib.sha256(payload).hexdigest() == obj["digest"]):
                print("Resume", path.name, flush=True)
                return obj["rows"]
        except (ValueError, KeyError, TypeError):
            pass
    rows = list(pool.map(trial, tasks))
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True, allow_nan=False).encode()).hexdigest()
    atomic_save(path, dict(tag=tag, digest=digest, rows=rows))
    print("Saved", path.name, flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint-dir", type=Path, default=ROOT/".repair-progress")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    tag = version()
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for group, first in GROUPS.items():
            for lower in range(first, first+32, 4):
                tasks = [(group, s, m) for s in range(lower, lower+4) for m in WORLD]
                rows.extend(save_batch(args.checkpoint_dir/tag, tag, tasks, pool))
    if tag != version():
        raise RuntimeError("Source changed during simulation. Run again.")
    atomic_save(ROOT/"data/l2_repair.json", dict(tag=tag, rows=rows, metrics=METRICS,
                worlds=WORLD, groups=GROUPS, actions=ACTIONS))


if __name__ == "__main__":
    main()

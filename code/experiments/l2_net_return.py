"""Marginal return of one production slot after 29 days of v3."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import random

import numpy as np

from l2_delayed_retrieval import DelayedPolicy, M, train_day
from l2_repair import ROOT, WORLD, GridWorld, atomic_save, version

DEV, TEST = range(8401, 8417), range(8501, 8525)
METRICS = ["D30", "D60", "D90", "transfer60", "error60", "seconds"]
EPS = 1e-9


class CachedV3(DelayedPolicy):
    """Fixed D90 risk depends only on the observed history of this item."""
    def reset(self, *args, **kwargs):
        self.risks = {}
        super().reset(*args, **kwargs)

    def _coupled_d90_risk(self, iid):
        if iid not in self.risks:
            self.risks[iid] = super()._coupled_d90_risk(iid)
        return self.risks[iid]

    def observe(self, t_days, action, obs):
        super().observe(t_days, action, obs)
        self.risks.pop(obs.item_id, None)


def prefix(seed, model, scheduler=CachedV3):
    params, scale = WORLD[model]
    w = GridWorld(seed=seed, separate_spacing_clock=True, params=params)
    w.production_tau_scale = scale
    p = scheduler()
    p.reset(w.item_ids, w.get_public_metadata(), w.get_frame_graph(noisy=True), seed*37+11)
    p.arm = "v3"
    spent = []
    for day in range(29):
        w.rng.seed(seed*100+day)
        spent.append(train_day(w, p, day))
    if max(spent) > 720 or sum(s.introduced for s in p.states.values()) != 240:
        raise ValueError("Budget or coverage")
    w.rng.seed(seed*100+29)
    ids = list(w.item_ids)
    random.Random(seed*73+19).shuffle(ids)
    return w, p, ids, sum(spent)


def features(p, ids):
    keys, gap, risk = [], [], []
    for k, i in enumerate(ids):
        st = p.states_v2[i]
        gap.append(29.75+18*(k//6)/86400-st.last_review)
        risk.append(p._coupled_d90_risk(i))
        keys.append((p.meta[i]["chunk_type"], min(5, 29-int(st.last_review)),
                     max(4, min(7, st.reps))))
    return keys, np.array(gap), np.array(risk)


def measure(w, ids):
    scores = []
    for day in range(30, 91):
        if day in (30, 60, 90):
            scores.append(np.array([w._recall_probs(w.items[i], day)[1:4] for i in ids])*100)
        if day < 90:
            w.step_sleep(day+.92)
    return np.column_stack((scores[0][:, 0], scores[1][:, 0], scores[2][:, 0], scores[1][:, 1:]))


def replay(w, p, ids, mask):
    """All alternatives in one slot share a draw. Only for independent P actions."""
    w = deepcopy(w)
    bill = np.zeros(240)
    for slot in range(40):
        state = w.rng.getstate()
        for k in range(6*slot, 6*slot+6):
            if mask[k]:
                w.rng.setstate(state)
                i = ids[k]
                obs = w.interact(i, 29.75+18*slot/86400, M.L2_P5_PROD_RT_LADDER,
                                 slot_variant_id=p.states_v2[i].slot_counter+1)
                bill[k] = (round(10*obs.time_cost_sec)+8)/10
                if not 0 < bill[k] <= 18:
                    raise ValueError("Overran slot")
    w.step_sleep(29.92)
    return measure(w, ids), bill, w.rng.getstate()


def paths(w, p, ids):
    base = replay(w, p, ids, np.zeros(240, bool))[0]
    active, bill, stream = replay(w, p, ids, np.ones(240, bool))
    return base, active, bill, stream


def learn(seed):
    w, p, ids, _ = prefix(seed, "base_1")
    keys, _, _ = features(p, ids)
    base, active, _, _ = paths(w, p, ids)
    return keys, (active-base)[:, :2]


def fit(samples):
    bins = defaultdict(list)
    for keys, gains in samples:
        for key, d in zip(keys, gains, strict=True):
            for n in (1, 2, 3):
                bins[key[:n]].append(d)
    return {k: (len(v), np.mean(v, axis=0).tolist()) for k, v in bins.items()
            if len(v) >= 16 or len(k) == 1}


def choose(scores):
    best = np.argmax(scores.reshape(40, 6), axis=1)
    return (best[:, None] == np.arange(6)).ravel()


def policies(public, table):
    keys, gap, risk = public
    pred = np.array([next(table[k[:n]][1] for n in (3, 2, 1) if k[:n] in table) for k in keys])
    return {name: choose(score) for name, score in
            dict(priority=gap+3*risk, risk=risk, oldest=gap,
                 short=pred[:, 0], long=pred[:, 1]).items()}


def decompose(a, b, gain):
    added = gain[a & ~b].sum(0)/240
    lost = gain[b & ~a].sum(0)/240
    slots = (gain[a]-gain[b])/240
    forward = (slots[:, 0] > EPS/240) & (slots[:, 1] < -EPS/240)
    back = (slots[:, 0] < -EPS/240) & (slots[:, 1] > EPS/240)
    np.testing.assert_allclose(added-lost, slots.sum(0), atol=1e-10, rtol=0)
    return dict(swaps=int(sum(a & ~b)), added=added.tolist(), displaced=lost.tolist(),
                plus_minus=int(forward.sum()), minus_plus=int(back.sum()),
                without_switches=slots[~(forward | back)].sum(0).tolist())


def trial(task):
    seed, model, table = task
    w, p, ids, spent = prefix(seed, model)
    masks = policies(features(p, ids), table)
    base, active, bill, stream = paths(w, p, ids)
    gain = active-base
    masks["ceiling"] = choose(gain[:, 1])
    out = {}
    for name, mask in masks.items():
        if not (mask.reshape(40, 6).sum(1) == 1).all():
            raise ValueError("Invalid allocation")
        scores = np.where(mask[:, None], active, base)
        if seed == TEST.start:
            direct, paid, end = replay(w, p, ids, mask)
            if end != stream or not np.array_equal(paid, bill*mask) or not np.array_equal(scores, direct):
                raise ValueError("Non-independent trajectories")
        out[name] = [*scores.mean(0), spent+bill[mask].sum()]
    out["random"] = [*(base+gain/6).mean(0), spent+bill.sum()/6]
    if max(v[1] for v in out.values()) > out["ceiling"][1]+EPS:
        raise ValueError("Exceeded bound")
    cost = train_day(w, p, 29)
    out["full_v3"] = [*measure(w, ids).mean(0), spent+cost]
    if any(v[-1]-spent > 720+EPS for v in out.values()):
        raise ValueError("Budget exceeded")
    parts = {}
    for key in ("priority", "short", "risk", "oldest", "ceiling"):
        part = decompose(masks["long"], masks[key], gain)
        np.testing.assert_allclose(np.subtract(part["added"], part["displaced"]),
                                   np.subtract(out["long"][:5], out[key][:5]), atol=EPS, rtol=0)
        parts[key] = part
    return dict(seed=seed, model=model, prefix_seconds=spent, arms=out, parts=parts)


def tag():
    return hashlib.sha256(version().encode()+Path(__file__).read_bytes()).hexdigest()


def batch(folder, tasks, pool):
    path = folder/f"net-{tasks[0][0]}.json"
    try:
        saved = json.loads(path.read_text())
        rows = saved["rows"]
        if ([(r["seed"], r["model"]) for r in rows] == [(s, m) for s, m, _ in tasks]
                and saved["digest"] == digest(rows)):
            return rows
    except (OSError, KeyError, ValueError, TypeError):
        pass
    rows = list(pool.map(trial, tasks))
    atomic_save(path, dict(rows=rows, digest=digest(rows)))
    return rows


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, allow_nan=False).encode()).hexdigest()


def main():
    stamp = tag()
    rows = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        table = fit(pool.map(learn, DEV))
        locked = [[list(k), n, value] for k, (n, value) in sorted(table.items())]
        folder = ROOT/".repair-progress"/stamp/digest(locked)
        atomic_save(folder/"frozen.json", locked)
        for start in TEST[::2]:
            tasks = [(s, m, table) for s in (start, start+1) for m in WORLD]
            rows.extend(batch(folder, tasks, pool))
            print("Checked through", start+1, flush=True)
    if stamp != tag():
        raise ValueError("Source changed")
    atomic_save(ROOT/"data/l2_net_return.json", dict(tag=stamp, metrics=METRICS, rows=rows,
                development=list(DEV), test=list(TEST), table=locked, worlds=WORLD))


if __name__ == "__main__":
    main()

"""Compare one specified production miss with a clean path on identical items."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import random

import numpy as np

from l2_net_return import ROOT, WORLD, EPS, METRICS, GridWorld, atomic_save, digest, measure, tag
from l2_order_control import MODES

SEEDS = range(9301, 9325)
MODELS = {"B": "base_1", "N": "none_1", "F": "fail_1"}
OUTPUT = ROOT/"data/l2_error_timing.json"


def schedules():
    for e in (12, 18):
        for k, days in enumerate(((3, 6, e-4, e, 27), (3, e-4, e, 22, 27),
                                  (e-4, e, 20, 22, 27)), 1):
            yield f"e{e}_k{k}", days, e
    fixed = (3, 9, 15, 21, 27)
    for k, e in enumerate(reversed(fixed)):
        yield f"fixed_k{k}", fixed, e


class PathWorld(GridWorld):
    """Read the exact pre-update probability used by interact, change only its gain gate."""
    credit = None

    def _recall_probs(self, it, t_days):
        values = super()._recall_probs(it, t_days)
        self.p = values[1]
        return values

    def _spacing_multiplier(self, dt_prev, recalled_prod):
        outcome = recalled_prod if self.credit is None else self.credit
        return super()._spacing_multiplier(dt_prev, outcome)


def practice(w, ids, day, trial, credit):
    w.credit = credit
    mode = MODES["P" if trial else "I"]
    probs, cost = [], 0
    for j, iid in enumerate(ids):
        obs = w.interact(iid, day+.75+18*j/86400, mode, slot_variant_id=trial)
        probs.append(w.p)
        ds = round(obs.time_cost_sec*10)+(8 if trial else 0)
        if not 0 < ds <= 180:
            raise ValueError("Overran reserved slot")
        cost += ds
    w.credit = None
    if cost > 7200:
        raise ValueError("Daily budget exceeded")
    return np.array(probs), cost/10


def history(seed, model, ids, days, error):
    w = PathWorld(seed=seed, separate_spacing_clock=True, params=WORLD[MODELS[model]][0])
    # Only these items are ever exercised. No partner actions are used.
    w.items = {i: w.items[i] for i in ids}
    probability = np.ones(len(ids))
    bill = []
    for day in range(29):
        if day == 0:
            bill.append(practice(w, ids, 0, 0, None)[1])
        elif day in days:
            ok = day != error
            p, cost = practice(w, ids, day, days.index(day)+1, ok)
            probability *= p if ok else 1-p
            bill.append(cost)
        w.step_sleep(day+.92)
    if (len(bill) != 6 or any(it.exposures != 6 for it in w.items.values())
            or not np.all((0 < probability) & (probability <= 1))):
        raise ValueError("Unexpected exposures or path probability")
    return w, probability, sum(bill)


def terminal(w, ids):
    idle = deepcopy(w)
    idle.step_sleep(29.92)
    baseline = measure(idle, ids)
    branches = []
    for ok in (True, False):
        active = deepcopy(w)
        p, cost = practice(active, ids, 29, 6, ok)
        active.step_sleep(29.92)
        if branches and (not np.array_equal(p, chance) or cost != fee):
            raise ValueError("The final gain gate changed pre-answer observations")
        chance, fee = p, cost
        branches.append(measure(active, ids)-baseline)
    good, bad = branches
    expected = bad+chance[:, None]*(good-bad)
    return baseline, expected, good, fee


def weighted_mean(x, weights):
    return np.average(x, axis=0, weights=weights)


def compare(miss, clean, ids, model):
    w1, a, t1 = miss
    w0, b, t0 = clean
    if w1.rng.getstate() != w0.rng.getstate():
        raise ValueError("History draws do not match")
    if model != "F" and (w1.items != w0.items or t1 != t0):
        raise ValueError("Outcome-independent control changed")
    same = sum(w1.items[i] == w0.items[i] for i in ids)
    skip0, g0, s0, fee0 = terminal(w0, ids)
    skip1, g1, s1, fee1 = terminal(w1, ids)
    delta = g1-g0
    if model != "F" and np.any(delta):
        raise ValueError("Negative control is not zero")
    # Exact decomposition within each simulated list. Both terms use the same
    # denominator on their paired arms; only the second changes the item mix.
    within = weighted_mean(delta, a)
    composition = weighted_mean(g0, a)-weighted_mean(g0, b)
    natural = weighted_mean(g1, a)-weighted_mean(g0, b)
    np.testing.assert_allclose(within+composition, natural, rtol=0, atol=EPS)
    return dict(miss_gain=g1.mean(0).tolist(), clean_gain=g0.mean(0).tolist(),
                skip_delta=(skip1-skip0).mean(0).tolist(), delta=delta.mean(0).tolist(),
                success_only=(s1-s0).mean(0).tolist(), within=within.tolist(),
                composition=composition.tolist(), natural=natural.tolist(), identical=same,
                plus_minus=int(((delta[:, 0] > EPS) & (delta[:, 1] < -EPS)).sum()),
                minus_plus=int(((delta[:, 0] < -EPS) & (delta[:, 1] > EPS)).sum()),
                probability=[float(x.mean()) for x in (a, b)],
                effective=[float(x.sum()**2/(x@x)) for x in (a, b)],
                max_share=[float(x.max()/x.sum()) for x in (a, b)],
                seconds=[t1, t0, fee1, fee0])


def run_seed(seed):
    ids = random.Random(71*seed+5).sample(range(240), 40)
    rows = {}
    for m in MODELS:
        rows[m] = {}
        previous = None
        for name, days, e in schedules():
            if days != previous:
                ref = history(seed, m, ids, days, None)
                previous = days
            rows[m][name] = compare(history(seed, m, ids, days, e), ref, ids, m)
    return dict(seed=seed, models=rows)


def checkpoint(path, seed):
    try:
        record = json.loads(path.read_text())
        row = record["row"]
        if row["seed"] == seed and digest(row) == record["digest"]:
            return row
    except (ValueError, OSError, TypeError, KeyError):
        pass
    row = run_seed(seed)
    atomic_save(path, dict(row=row, digest=digest(row)))
    return row


def version():
    return hashlib.sha256(tag().encode()+Path(__file__).read_bytes()).hexdigest()


if __name__ == "__main__":
    stamp = version()
    folder = ROOT/".repair-progress"/stamp
    rows = []
    for seed in SEEDS:
        rows.append(checkpoint(folder/f"{seed}.json", seed))
        if seed % 4 == 0:
            print("Checked through", seed, flush=True)
    if version() != stamp:
        raise ValueError("Source changed")
    atomic_save(OUTPUT, dict(tag=stamp, metrics=METRICS[:-1], seeds=list(SEEDS),
                schedule={key: [list(days), e] for key, days, e in schedules()}, rows=rows))

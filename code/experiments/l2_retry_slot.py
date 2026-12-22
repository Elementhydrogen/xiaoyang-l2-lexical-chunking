"""A last slot shared by two different words, integrating over past and future answers."""
from copy import deepcopy
import hashlib
from itertools import product
import json
from pathlib import Path
import random

import numpy as np

import l2_error_timing as timing

SEEDS = range(9501, 9525)
GAPS = (1, 3, 7, 10)
RUNS = ("k0", "k1", "k2", "k3", "k4", "clean")
DAYS = (3, 7, 12, 18)
OUTPUT = timing.ROOT / "data/l2_retry_slot.json"
METRICS = timing.METRICS[:-1]
EPS = timing.EPS
PATHS = tuple(product((False, True), repeat=5))


class SlotWorld(timing.PathWorld):
    def _recall_probs(self, it, t_days):
        values = super()._recall_probs(it, t_days)
        self.recognition = values[0]
        return values


def words(seed):
    return random.Random(71*seed+5).sample(range(240), 40)


def run_length(path):
    return next((k for k, ok in enumerate(reversed(path)) if not ok), len(path))


def history(seed, ids, model, gap, path):
    w = SlotWorld(seed=seed, params=timing.WORLD[timing.MODELS[model]][0],
                  separate_spacing_clock=True)
    w.items = {i: w.items[i] for i in ids}
    dates = DAYS + (29-gap,)
    probs = []
    for day in range(29):
        if day == 0:
            timing.practice(w, ids, day, 0, None)
        if day in dates:
            j = dates.index(day)
            probs.append(timing.practice(w, ids, day, j+1, path[j])[0])
        w.step_sleep(day+.92)
    if len(probs) != 5 or any(it.exposures != 6 for it in w.items.values()):
        raise ValueError("Unexpected history")
    return w, np.array(probs)


def branch(w, ids, side, success):
    """One action per pair, or neither. Both alternatives use the same clock."""
    active = deepcopy(w)
    probabilities = []
    if side is not None:
        active.credit = success
        for j, i in enumerate(ids[side*20:side*20+20]):
            obs = active.interact(i, 29.75+18*j/86400, timing.MODES["P"], slot_variant_id=6)
            billed = round(obs.time_cost_sec*10)+8
            if billed != (153 if obs.recalled_rec else 173):
                raise ValueError("Unexpected native charge")
            probabilities.append([active.p, 15.3+2*(1-active.recognition)])
        if len(probabilities) != 20:
            raise ValueError("Expected twenty slots")
    active.step_sleep(29.92)
    return timing.measure(active, ids), np.array(probabilities)


def returns(w, ids, model):
    idle, _ = branch(w, ids, None, None)
    gains = []
    for side in (0, 1):
        chosen = slice(20*side, 20*side+20)
        other = slice(20*(1-side), 20*(1-side)+20)
        good, p = branch(w, ids, side, True)
        if not np.array_equal(good[other], idle[other]):
            raise ValueError("Partner changed")
        gain = good[chosen]-idle[chosen]
        if model == "F":
            bad, q = branch(w, ids, side, False)
            if not np.array_equal(p, q) or not np.array_equal(bad[other], idle[other]):
                raise ValueError("Branch affected its input or partner")
            gain -= (1-p[:, :1])*(good[chosen]-bad[chosen])
        gains.append(np.column_stack((gain, p)))
    return np.vstack(gains)


def integrate(seed, ids, model, gap):
    mass = np.zeros((6, 40))
    totals = np.zeros((6, 40, 7))
    for j, path in enumerate(PATHS):
        # B and N do not feed production outcomes back into P updates.
        if not j or model == "F":
            w, probs = history(seed, ids, model, gap, path)
            scores = returns(w, ids, model)
        weight = np.where(np.array(path)[:, None], probs, 1-probs).prod(axis=0)
        k = run_length(path)
        mass[k] += weight
        totals[k] += weight[:, None]*scores
    np.testing.assert_allclose(mass.sum(0), 1., atol=1e-12, rtol=0)
    if np.any(mass <= 0):
        raise ValueError("Unrepresented history")
    values = totals/mass[:, :, None]
    return mass, values, totals.sum(axis=0)


def comparison(a, b, mass):
    """Weight BOTH arms by the probability that the target meets the condition."""
    weights = mass / mass.sum()
    chosen, other = weights @ a, weights @ b
    delta = a[:, :5]-b[:, :5]
    net = chosen[:5]-other[:5]
    np.testing.assert_allclose(weights @ delta, net, rtol=0, atol=EPS)
    forward = (delta[:, 0] > EPS) & (delta[:, 1] < -EPS)
    reverse = (delta[:, 0] < -EPS) & (delta[:, 1] > EPS)
    return dict(probability=float(mass.mean()), effective=float(1/(weights @ weights)),
                target=chosen[:5].tolist(), forgone=other[:5].tolist(), net=net.tolist(),
                seconds=[float(chosen[6]), float(other[6])], success=float(chosen[5]),
                per_second=(chosen[:5]/chosen[6]-other[:5]/other[6]).tolist(),
                pair_flips=[float(weights @ forward), float(weights @ reverse)])


def run_seed(seed):
    ids = words(seed)
    models = {}
    for model in timing.MODELS:
        grid = {g: integrate(seed, ids, model, g) for g in GAPS}
        cells = {}
        for gap, (mass, values, marginal) in grid.items():
            for label, competitor in (("fixed", 3), ("same", gap)):
                # Target j faces j+20 modulo 40. Reversing roles is a separate schedule.
                b = np.roll(grid[competitor][2], 20, axis=0)
                if competitor == gap:
                    np.testing.assert_allclose((marginal-b).mean(0), 0., atol=EPS, rtol=0)
                cells[f"{label}_{gap}"] = {
                    key: comparison(values[k], b, mass[k]) for k, key in enumerate(RUNS)}
        models[model] = cells
    return dict(seed=seed, models=models)


def version():
    return hashlib.sha256(timing.version().encode()+Path(__file__).read_bytes()).hexdigest()


def checkpoint(folder, seed):
    path = folder / f"{seed}.json"
    try:
        rec = json.loads(path.read_text())
        if rec["row"]["seed"] == seed and timing.digest(rec["row"]) == rec["digest"]:
            return rec["row"]
    except (ValueError, OSError, TypeError, KeyError):
        pass
    row = run_seed(seed)
    timing.atomic_save(path, dict(row=row, digest=timing.digest(row)))
    return row


if __name__ == "__main__":
    stamp = version()
    rows = []
    for seed in SEEDS:
        rows.append(checkpoint(timing.ROOT/".repair-progress"/stamp, seed))
        print("Saved", seed, flush=True)
    if stamp != version():
        raise ValueError("Source changed")
    timing.atomic_save(OUTPUT, dict(tag=stamp, metrics=METRICS, seeds=list(SEEDS), rows=rows))

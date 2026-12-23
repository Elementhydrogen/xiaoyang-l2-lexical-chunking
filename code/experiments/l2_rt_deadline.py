"""Read two testing deadlines from the very same post-practice states."""
from copy import deepcopy
import json

import numpy as np

import l2_retry_rt as rt
from l2_retry_rt import slot

SEEDS = range(9801, 9825)
PERMUTATIONS = 999
OUTPUT = slot.timing.ROOT/"data/l2_rt_deadline.json"


def read_scores(w, ids, day):
    def production():
        return np.array([w._recall_probs(w.items[i], day)[1] for i in ids])
    original = w.rt_deadline_ms
    timed = production()
    try:
        w.rt_deadline_ms = float("inf")
        untimed = production()
    finally:
        w.rt_deadline_ms = original
    if np.any(untimed < timed) or not np.isfinite(untimed).all():
        raise ValueError("Invalid production comparison")
    return np.column_stack((timed, untimed))*100


def branch(w, ids, side=None, credit=None):
    w = deepcopy(w)
    probs, bill = [], []
    if side is not None:
        w.credit = credit
        for j, i in enumerate(ids[side*20:side*20+20]):
            obs = w.interact(i, 29.75+18*j/86400, slot.timing.MODES["P"], slot_variant_id=6)
            probs.append(w.p)
            ds = round(10*obs.time_cost_sec)+8
            if ds not in (153, 173):
                raise ValueError("Unexpected cost")
            bill.append(ds)
    w.step_sleep(29.92)
    scores = []
    for day in range(30, 91):
        if day in (30, 60, 90):
            scores.append(read_scores(w, ids, day))
        if day < 90:
            w.step_sleep(day+.92)
    return np.stack(scores, axis=2), np.array(probs), bill


def gains(w, ids, model):
    idle = branch(w, ids)[0]
    changes = []
    for side in (0, 1):
        rows = slice(20*side, 20*side+20)
        other = slice(20*(1-side), 20*(1-side)+20)
        good, p, bill = branch(w, ids, side, True)
        np.testing.assert_array_equal(good[other], idle[other])
        change = good[rows]-idle[rows]
        if model == "F":
            bad, q, fee = branch(w, ids, side, False)
            np.testing.assert_array_equal(bad[other], idle[other])
            if bill != fee or not np.array_equal(p, q):
                raise ValueError("Branch changed pre-answer probabilities or billing")
            change -= (1-p[:, None, None])*(good[rows]-bad[rows])
        changes.append(change)
    return np.vstack(changes)


def shuffled_choices(ok, times, rng, n):
    """Shuffle over all words in a run stratum, not just over a given pair."""
    run = np.array([slot.run_length(x) for x in ok.T])
    labels = np.tile(times[-1], (n, 1))
    for k in range(1, 5):
        cols = np.flatnonzero(run == k)
        if len(cols) >= 2:
            perm = rng.random((n, len(cols))).argsort(axis=1)
            labels[:, cols] = times[-1, cols][perm]
    a, b = np.split(run, 2)
    mask = (a == b) & (a > 0) & (a < 5)
    return .5*mask*np.sign(labels[:, 20:]-labels[:, :20])


def trial(seed, model):
    ids = slot.words(seed)
    observed, controls, counts = [], [], []
    for gap in slot.GAPS:
        w, ok, times, _ = rt.history(seed, model, ids, gap)
        runs, policy = rt.decisions(ok, times)
        rng = np.random.default_rng([seed, gap, list(slot.timing.MODELS).index(model), 9800])
        control = shuffled_choices(ok, times, rng, PERMUTATIONS)
        delta = gains(w, ids, model)
        if seed == SEEDS.start:
            np.testing.assert_allclose(delta[:, 0], slot.returns(w, ids, model)[:, :3],
                                       atol=1e-10, rtol=0)
        diff = (delta[:20]-delta[20:]).reshape(20, 6)
        observed.append(policy["fifth"] @ diff / 20)
        controls.append(control @ diff / 20)
        counts.append(int((runs > 0).sum()))
    return np.mean(observed, axis=0), np.mean(controls, axis=0), counts


def inverted(x):
    return int(((x[:, 0] < -slot.EPS) & (x[:, 1] > slot.EPS)).sum())


def summarize(x, control):
    n = len(x)
    draws = np.random.default_rng(9800).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(r, minlength=n)/n for r in draws])
    result = {}
    for k, sample in (("timed", x[:, :3]), ("untimed", x[:, 3:]),
                      ("untimed_minus_timed", x[:, 3:]-x[:, :3])):
        result[k] = dict(mean=sample.mean(0).tolist(),
                         ci95=np.quantile(weights @ sample, [.025, .975], axis=0).T.tolist(),
                         minus_plus=inverted(sample))
    result["permutation"] = dict(mean=control.mean(0).tolist(),
                                 q95=np.quantile(control, .95, axis=0).tolist())
    return result


def run():
    results = {}
    for model in slot.timing.MODELS:
        values, controls, counts = zip(*(trial(s, model) for s in SEEDS))
        x = np.array(values)
        result = summarize(x, np.mean(controls, axis=0))
        results[model] = dict(scores=x.tolist(), eligible=counts, summary=result)
    return dict(seeds=list(SEEDS), columns=["D30", "D60", "D90", "open30", "open60", "open90"],
                gaps=slot.GAPS, draws=5000, permutations=PERMUTATIONS, results=results)


if __name__ == "__main__":
    slot.timing.atomic_save(OUTPUT, run())

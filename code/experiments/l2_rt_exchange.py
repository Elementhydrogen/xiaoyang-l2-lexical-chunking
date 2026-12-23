"""Exchange the decision, incoming state and final spacing reward independently."""
from copy import copy
from itertools import product
import json

import numpy as np

import l2_rt_deadline as deadline
from l2_rt_deadline import rt, slot

MODELS = "BN"
ARMS = ["".join(a) for a in product(MODELS, repeat=3)]
NEW = range(9901, 9925)
OUTPUT = slot.timing.ROOT / "data/l2_rt_exchange.json"


def cross(choices, gains):
    """One set of allocations per donor. Never filter again in the receiving world."""
    result = {}
    for arm in ARMS:
        diff = gains[arm[1:]][:20]-gains[arm[1:]][20:]
        result[arm] = choices[arm[0]] @ diff.reshape(20, 6) / 20
    return result


def replay(seed, gap):
    ids = slot.words(seed)
    worlds, choices, runs, gains = {}, {}, {}, {}
    for model in MODELS:
        w, ok, times, _ = rt.history(seed, model, ids, gap)
        runs[model], policy = rt.decisions(ok, times)
        choices[model] = policy["fifth"]
        worlds[model] = w
    if worlds["B"].rng.getstate() != worlds["N"].rng.getstate():
        raise ValueError("Unpaired random streams")
    for i in ids:
        a, b = worlds["B"].items[i], worlds["N"].items[i]
        if (a.intrinsic_diff, a.l1_propensity, a.last_practice_days, a.exposures) != (
                b.intrinsic_diff, b.l1_propensity, b.last_practice_days, b.exposures):
            raise ValueError("Unpaired item histories")
    for history, final in product(MODELS, repeat=2):
        # gains() deep-copies its input before each branch. Only rebind params here.
        w = copy(worlds[history])
        w.params = worlds[final].params
        if w.params[2] != 1.:
            raise ValueError("This replay assumes identical credit on success or failure")
        gains[history+final] = deadline.gains(w, ids, final)
    b, n = runs["B"], runs["N"]
    counts = [sum(b > 0), sum(n > 0), sum((b > 0) & (n > 0)),
              sum(choices["B"]*choices["N"] < 0)]
    return cross(choices, gains), np.array(counts)


def trial(seed):
    rows, counts = zip(*(replay(seed, gap) for gap in slot.GAPS))
    return dict(seed=seed, counts=np.sum(counts, axis=0).tolist(),
                arms={arm: np.mean([r[arm] for r in rows], axis=0).tolist() for arm in ARMS})


def summarize(rows):
    n = len(rows)
    draws = np.random.default_rng(9900).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(r, minlength=n)/n for r in draws])
    arms = {a: np.array([row["arms"][a] for row in rows]) for a in ARMS}
    means, contrasts = {}, {}
    for a, x in arms.items():
        means[a] = dict(mean=x.mean(0).tolist(), timed=deadline.inverted(x[:, :3]),
                        untimed=deadline.inverted(x[:, 3:]))
        for j, letter in enumerate(a):
            if letter != "B":
                continue
            b = a[:j]+"N"+a[j+1:]
            y = arms[b]
            change = y[:, 4]-x[:, 4]
            contrasts[b+"-"+a] = dict(
                delta=change.mean(), ci95=np.quantile(weights @ change, [.025, .975]).tolist(),
                negative_to_positive=int(((x[:, 4] < -slot.EPS) & (y[:, 4] > slot.EPS)).sum()))
    return dict(means=means, contrasts=contrasts,
                counts=np.sum([r["counts"] for r in rows], axis=0).tolist())


def run():
    ref = json.loads(deadline.OUTPUT.read_text())
    if ref["seeds"] != list(deadline.SEEDS) or ref["gaps"] != list(slot.GAPS):
        raise ValueError("Unexpected reference schedules")
    out = dict(columns=ref["columns"], arm_order=["decision", "history", "final"],
               count_order=["B", "N", "both", "opposite"], bootstrap=5000)
    for cohort, seeds in (("original", deadline.SEEDS), ("repeat", NEW)):
        rows = [trial(seed) for seed in seeds]
        if cohort == "original":
            for j, model in enumerate(MODELS):
                archived = ref["results"][model]
                np.testing.assert_allclose([r["arms"][model*3] for r in rows],
                                           archived["scores"], rtol=0., atol=1e-10)
                np.testing.assert_array_equal([r["counts"][j] for r in rows],
                                              np.sum(archived["eligible"], axis=1))
        out[cohort] = dict(rows=rows, summary=summarize(rows))
    return out


if __name__ == "__main__":
    slot.timing.atomic_save(OUTPUT, run())

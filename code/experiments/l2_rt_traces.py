"""Split the observed history exchange into recognition and production traces."""
from copy import deepcopy
from dataclasses import replace
from itertools import product
import json

import numpy as np

import l2_rt_exchange as exchange
from l2_rt_exchange import deadline, rt, slot

PAIRS = ["".join(x) for x in product("BN", repeat=2)]
OUTPUT = slot.timing.ROOT / "data/l2_rt_traces.json"


def hybrid(worlds, sources):
    """Use B as the template. Copy just two scalars from matched items."""
    w = deepcopy(worlds["B"])
    other = worlds["N"]
    if w.items.keys() != other.items.keys() or w.rng.getstate() != other.rng.getstate():
        raise ValueError("Unmatched words or random streams")
    for i, item in w.items.items():
        n = other.items[i]
        if replace(item, c_rec=n.c_rec, c_prod=n.c_prod) != n:
            raise ValueError("Unmatched non-trace state")
        item.c_rec = worlds[sources[0]].items[i].c_rec
        item.c_prod = worlds[sources[1]].items[i].c_prod
    return w


def seconds(w, ids):
    # Paired words occupy the same slot. The error tax depends on recognition only.
    return np.array([15.3+2*(1-w._recall_probs(w.items[i], 29.75+18*(j % 20)/86400)[0])
                     for j, i in enumerate(ids)])


def replay(seed, gap):
    ids = slot.words(seed)
    worlds, choices = {}, {}
    for m in "BN":
        w, ok, times, _ = rt.history(seed, m, ids, gap)
        worlds[m] = w
        choices[m] = rt.decisions(ok, times)[1]["fifth"]
    scores, fees = {}, {}
    for traces in PAIRS:
        w = hybrid(worlds, traces)
        fee = seconds(w, ids)
        if traces[0] in fees:
            np.testing.assert_array_equal(fee, fees[traces[0]])
        fees[traces[0]] = fee
        for final in "BN":
            w.params = worlds[final].params
            if w.params[2] != 1.:
                raise ValueError("Expected outcome-independent rewards")
            gains = deadline.gains(w, ids, final).reshape(40, 6)
            values = np.column_stack((gains, fee))
            for donor, choice in choices.items():
                scores[donor+final+traces] = choice @ (values[:20]-values[20:])/20
    return scores


def trial(seed):
    rows = [replay(seed, gap) for gap in slot.GAPS]
    return dict(seed=seed, scores={k: np.mean([x[k] for x in rows], axis=0).tolist()
                                   for k in rows[0]})


def summarize(rows):
    n = len(rows)
    draws = np.random.default_rng(9911).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(d, minlength=n)/n for d in draws])

    def interval(d):
        return dict(delta=d.mean(), ci95=np.quantile(weights @ d, [.025, .975]).tolist())

    out = {}
    for fixed in PAIRS:
        x = {k: np.array([r["scores"][fixed+k] for r in rows]) for k in PAIRS}
        means = {k: dict(mean=v.mean(0).tolist(), untimed=deadline.inverted(v[:, 3:6]))
                 for k, v in x.items()}
        y = {k: v[:, 4] for k, v in x.items()}
        diffs = {}
        for a, b in (("BB", "NB"), ("BB", "BN"), ("BB", "NN"), ("BN", "NN"), ("NB", "NN")):
            flips = (y[a] < -slot.EPS) & (y[b] > slot.EPS)
            diffs[b+"-"+a] = dict(**interval(y[b]-y[a]), flips=int(flips.sum()))
        out[fixed] = dict(arms=means, contrasts=diffs,
                          interaction=interval(y["NN"]-y["BN"]-y["NB"]+y["BB"]))
    return out


def run():
    archive = json.loads(exchange.OUTPUT.read_text())
    result = dict(columns=archive["columns"]+["seconds_delta"], bootstrap=5000,
                  arm_order=["decision", "final", "c_rec", "c_prod"])
    for cohort, seeds in (("original", deadline.SEEDS), ("repeat", exchange.NEW)):
        original = archive[cohort]["rows"]
        if [r["seed"] for r in original] != list(seeds):
            raise ValueError("Reference lists have changed")
        rows = [trial(s) for s in seeds]
        for r, ref in zip(rows, original):
            for d, h, f in exchange.ARMS:
                np.testing.assert_allclose(r["scores"][d+f+h+h][:6], ref["arms"][d+h+f],
                                           rtol=0., atol=1e-10)
        result[cohort] = dict(rows=rows, summary=summarize(rows))
    return result


if __name__ == "__main__":
    slot.timing.atomic_save(OUTPUT, run())

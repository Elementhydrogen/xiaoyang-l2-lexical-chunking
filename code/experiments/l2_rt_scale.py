"""Separate pre-sigmoid gains from conversion to unrestricted production scores."""
import json

import numpy as np

import l2_rt_traces as traces
from l2_rt_traces import deadline, rt, slot

OUTPUT = slot.timing.ROOT / "data/l2_rt_scale.json"
METRICS = ["strength", "probability_pp", "gain_term_pp", "slope_term_pp"]


def strength(score, threshold):
    p = np.asarray(score)/100.
    if not ((p > 0) & (p < 1)).all():
        raise ValueError("Noninvertible probability")
    return threshold+(np.log(p)-np.log1p(-p))/2.7


def decompose(idle, active, threshold):
    g = strength(active, threshold)-strength(idle, threshold)
    if np.any(np.abs(g) < 1e-12):
        raise ValueError("Unresolved secant slope")
    slope = (active-idle)/g
    left, right = np.split(g, 2)
    a, b = np.split(slope, 2)
    u, v = np.split(active-idle, 2)
    gain = (a+b)*(left-right)/2
    conversion = (left+right)*(a-b)/2
    np.testing.assert_allclose(gain+conversion, u-v, rtol=0, atol=1e-10)
    return np.stack([left-right, u-v, gain, conversion], axis=1)


def paired(w, ids):
    if w.params[2] != 1.:
        raise ValueError("Branch credit must be independent of success")
    idle = deadline.branch(w, ids)[0][:, 1]
    active = np.empty_like(idle)
    for side in (0, 1):
        scores = deadline.branch(w, ids, side, True)[0][:, 1]
        chosen = slice(20*side, 20*(side+1))
        other = slice(20*(1-side), 20*(2-side))
        np.testing.assert_array_equal(scores[other], idle[other])
        active[chosen] = scores[chosen]
    return decompose(idle, active, w.production_threshold)


def trial(seed):
    ids = slot.words(seed)
    scores = {k: [] for k in traces.PAIRS}
    for gap in slot.GAPS:
        base, ok, times, _ = rt.history(seed, "B", ids, gap)
        choice = rt.decisions(ok, times)[1]["fifth"]
        worlds = {"B": base, "N": rt.history(seed, "N", ids, gap)[0]}
        for k in traces.PAIRS:
            w = traces.hybrid(worlds, k)
            values = paired(w, ids)
            scores[k].append(np.einsum("i,ijk->jk", choice, values)/len(choice))
    return dict(seed=seed, scores={k: np.mean(v, axis=0).tolist() for k, v in scores.items()})


def summarize(rows):
    n = len(rows)
    draws = np.random.default_rng(9920).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(r, minlength=n)/n for r in draws])

    def estimate(x):
        return dict(mean=x.mean(0).tolist(),
                    ci95=np.quantile(weights @ x, [.025, .975], axis=0).T.tolist())

    values = {k: np.array([r["scores"][k] for r in rows]) for k in traces.PAIRS}
    results = {}
    for k, x in values.items():
        result = {name: estimate(x[:, j]) for j, name in enumerate(METRICS)}
        result["strength"]["minus_plus"] = deadline.inverted(x[:, 0])
        result["probability_pp"]["minus_plus"] = deadline.inverted(x[:, 1])
        result["strength_minus_BB"] = estimate(x[:, 0]-values["BB"][:, 0])
        results[k] = result
    return results


def run():
    archive = json.loads(traces.OUTPUT.read_text())
    output = dict(metrics=METRICS, days=[30, 60, 90], bootstrap=5000)
    for cohort, seeds in (("original", deadline.SEEDS), ("repeat", traces.exchange.NEW)):
        source = archive[cohort]["rows"]
        if [row["seed"] for row in source] != list(seeds):
            raise ValueError("Unmatched reference lists")
        rows = [trial(seed) for seed in seeds]
        for x, y in zip(rows, source):
            for k in traces.PAIRS:
                np.testing.assert_allclose(x["scores"][k][1], y["scores"]["BB"+k][3:6],
                                           rtol=0, atol=1e-10)
        output[cohort] = dict(rows=rows, summary=summarize(rows))
    return output


if __name__ == "__main__":
    slot.timing.atomic_save(OUTPUT, run())

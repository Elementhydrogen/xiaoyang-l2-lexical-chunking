"""Rebuild whole-list estimates without re-running item histories."""
import json

import numpy as np

import l2_retry_slot as study
from l2_net_summary import flips

OUTPUT = study.OUTPUT.with_name("l2_retry_summary.json")


def summarize(data):
    seeds = list(study.SEEDS)
    if (data["metrics"] != study.METRICS or data["seeds"] != seeds
            or [r["seed"] for r in data["rows"]] != seeds):
        raise ValueError("Incomplete paired archive")
    n = len(seeds)
    draw = np.random.default_rng(9500).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(x, minlength=n)/n for x in draw])

    def estimate(x):
        if not np.isfinite(x).all():
            raise ValueError("Non-finite score")
        return dict(mean=x.mean(0).tolist(),
                    ci95=np.quantile(weights @ x, [.025, .975], axis=0).T.tolist(),
                    **{k: int(v.sum()) for k, v in flips(x).items()})

    models = {}
    for model in study.timing.MODELS:
        grids = [r["models"][model] for r in data["rows"]]
        cells, contrasts, net = {}, {}, {}
        for label in ("fixed", "same"):
            for gap in study.GAPS:
                key = f"{label}_{gap}"
                cells[key] = {}
                probability = np.zeros(n)
                unconditioned = np.zeros((n, 5))
                for run in study.RUNS:
                    rows = [g[key][run] for g in grids]
                    a = {k: np.array([r[k] for r in rows]) for k in rows[0]}
                    diff = a["net"]
                    net[key, run] = diff
                    probability += a["probability"]
                    unconditioned += a["probability"][:, None]*diff
                    np.testing.assert_allclose(a["target"]-a["forgone"], diff, atol=study.EPS, rtol=0)
                    sec = a["seconds"]
                    if not ((sec >= 15.3-1e-10) & (sec <= 17.3+1e-10)).all():
                        raise ValueError("Native charge outside limits")
                    np.testing.assert_allclose(a["target"]/sec[:, :1]-a["forgone"]/sec[:, 1:],
                                               a["per_second"], atol=study.EPS, rtol=0)
                    row = {k: a[k].mean(0).tolist() for k in a if k not in ("net", "per_second")}
                    row.update(net=estimate(diff), per_second=estimate(a["per_second"]))
                    cells[key][run] = row
                np.testing.assert_allclose(probability, 1., atol=1e-12, rtol=0)
                if label == "same":
                    np.testing.assert_allclose(unconditioned, 0., atol=study.EPS, rtol=0)
                contrasts[key+"_three_one"] = estimate(net[key, "k3"]-net[key, "k1"])
            for run in ("k1", "k3"):
                contrasts[label+"_seven_one_"+run] = estimate(
                    net[label+"_7", run]-net[label+"_1", run])
        models[model] = dict(cells=cells, contrasts=contrasts)
    return dict(source=data["tag"], metrics=study.METRICS, draws=5000, seed=9500, models=models)


if __name__ == "__main__":
    study.timing.atomic_save(OUTPUT, summarize(json.loads(study.OUTPUT.read_text())))

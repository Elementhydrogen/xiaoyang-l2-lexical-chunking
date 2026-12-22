"""Summarize whole-seed contrasts without replaying fixed histories."""
import json
import numpy as np

import l2_error_timing as study
from l2_net_summary import flips

OUTPUT = study.OUTPUT.with_name("l2_error_timing_summary.json")


def summarize(data):
    seeds = list(study.SEEDS)
    if (data["metrics"] != study.METRICS[:-1] or data["seeds"] != seeds
            or [r["seed"] for r in data["rows"]] != seeds
            or data["schedule"] != {k: [list(days), e] for k, days, e in study.schedules()}):
        raise ValueError("Bad labels, schedules or pairs")
    n = len(seeds)
    draws = np.random.default_rng(9300).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(x, minlength=n)/n for x in draws])

    def estimate(x):
        if not np.isfinite(x).all():
            raise ValueError("Non-finite values")
        return dict(mean=x.mean(0).tolist(),
                    ci95=np.quantile(weights @ x, [.025, .975], axis=0).T.tolist(),
                    **{k: int(t.sum()) for k, t in flips(x).items()})

    out = {}
    for m in study.MODELS:
        cells, delta = {}, {}
        for key in data["schedule"]:
            rows = [r["models"][m][key] for r in data["rows"]]
            arrays = {name: np.array([r[name] for r in rows]) for name in rows[0]}
            delta[key] = arrays["delta"]
            np.testing.assert_allclose(arrays["miss_gain"]-arrays["clean_gain"], delta[key],
                                       atol=study.EPS, rtol=0)
            np.testing.assert_allclose(arrays["within"]+arrays["composition"], arrays["natural"],
                                       atol=study.EPS, rtol=0)
            cell = {k: estimate(arrays[k]) for k in
                    ("delta", "success_only", "skip_delta", "within", "composition", "natural")}
            for field in ("probability", "effective", "max_share", "seconds", "miss_gain", "clean_gain"):
                cell[field] = arrays[field].mean(0).tolist()
            cell["items"] = {k: int(arrays[k].sum()) for k in ("plus_minus", "minus_plus", "identical")}
            cells[key] = cell
        early = [delta[f"e12_k{i}"] for i in (1, 2, 3)]
        late = [delta[f"e18_k{i}"] for i in (1, 2, 3)]
        avg = np.mean([early, late], axis=0)
        contrasts = dict(three_one=avg[2]-avg[0], two_one=avg[1]-avg[0], three_two=avg[2]-avg[1],
                         late_early=np.mean(late, axis=0)-np.mean(early, axis=0),
                         interaction=(late[2]-late[0])-(early[2]-early[0]))
        out[m] = dict(cells=cells, contrasts={k: estimate(x) for k, x in contrasts.items()})
    return dict(source=data["tag"], draws=5000, seed=9300, metrics=data["metrics"], models=out)


if __name__ == "__main__":
    study.atomic_save(OUTPUT, summarize(json.loads(study.OUTPUT.read_text())))

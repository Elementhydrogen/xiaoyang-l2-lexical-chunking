"""Paired whole-seed bootstrap and signed opportunity cost decomposition."""
import json
import numpy as np
from l2_net_return import DEV, TEST, ROOT, WORLD, METRICS, EPS, atomic_save


def flips(d):
    return {"plus_minus": (d[:, 0] > EPS) & (d[:, 1] < -EPS),
            "minus_plus": (d[:, 0] < -EPS) & (d[:, 1] > EPS)}


def summarize(data):
    rows = data["rows"]
    if (data["metrics"] != METRICS or data["development"] != list(DEV)
            or data["test"] != list(TEST) or set(DEV) & set(TEST)
            or [(r["seed"], r["model"]) for r in rows] != [(s, m) for s in TEST for m in WORLD]):
        raise ValueError("Unexpected schema or missing pairs")
    draws = np.random.default_rng(8500).integers(len(TEST), size=(5000, len(TEST)))
    weights = np.stack([np.bincount(x, minlength=len(TEST)) for x in draws])/len(TEST)
    out = {}
    for model in WORLD:
        group = [r for r in rows if r["model"] == model]
        arms = {k: np.array([r["arms"][k] for r in group]) for k in group[0]["arms"]}
        result = {}
        for key, values in arms.items():
            if key == "long":
                continue
            d = arms["long"]-values
            changes = flips(d)
            entry = dict(delta=d.mean(0).tolist(),
                         ci95=np.quantile(weights @ d, [.025, .975], axis=0).T.tolist(),
                         **{k: int(v.sum()) for k, v in changes.items()})
            if key in group[0]["parts"]:
                parts = [r["parts"][key] for r in group]
                a = {k: np.array([p[k] for p in parts]) for k in parts[0]}
                np.testing.assert_allclose(a["added"]-a["displaced"], d[:, :5], atol=EPS, rtol=0)
                stripped = flips(a["without_switches"])
                entry["retained"] = {k: int((v & stripped[k]).sum()) for k, v in changes.items()}
                entry["slots"] = {k: int(a[k].sum()) for k in ("plus_minus", "minus_plus", "swaps")}
                for k in ("added", "displaced", "without_switches"):
                    entry[k] = a[k].mean(0).tolist()
            result[key] = entry
        out[model] = dict(long_minus=result, means={k: v.mean(0).tolist() for k, v in arms.items()})
    return dict(source=data["tag"], metrics=METRICS, draws=5000, seed=8500, summary=out)


if __name__ == "__main__":
    source = json.loads((ROOT/"data/l2_net_return.json").read_text())
    atomic_save(ROOT/"data/l2_net_summary.json", summarize(source))

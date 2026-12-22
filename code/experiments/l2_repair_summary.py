"""Recompute paired estimates from per-seed means. Also check dose identities."""
import json
import numpy as np
from l2_repair import ROOT, atomic_save


def summarize(data):
    out = {}
    names = data["metrics"]
    # Each cell uses the same seed positions. The original paired bootstrap
    # restarted RNG 8100 in every cell, so one read-only matrix suffices.
    draws = np.random.default_rng(8100).integers(32, size=(5000, 32))
    weights = np.stack([np.bincount(x, minlength=32)/32 for x in draws])
    del draws
    weights.setflags(write=False)
    for group, start in data["groups"].items():
        out[group] = {}
        for model in data["worlds"]:
            rows = [r for r in data["rows"] if r["group"] == group and r["setting"] == model]
            if [r["seed"] for r in rows] != list(range(start, start+32)):
                raise ValueError("Missing or mismatched pairs")
            values = {k: np.array([r["values"][k] for r in rows]) for k in rows[0]["values"]}
            estimates = {}
            for action in data["actions"]:
                flag = values[action+"_flag"]
                full = values[action+"_all"]
                ref = values["baseline"]
                rnd = values[action+"_random"]
                np.testing.assert_allclose(rnd, .8*ref+.2*full, rtol=0, atol=1e-8)
                np.testing.assert_allclose(flag[:, 5:10], full[:, 5:10], rtol=0, atol=1e-8)
                np.testing.assert_allclose(flag[:, :5]-ref[:, :5], .2*(flag[:, 5:10]-ref[:, 5:10]),
                                           rtol=0, atol=1e-8)
                for arm, control in [("flag", "baseline"), ("literal", "baseline"),
                                     ("all", "baseline"), ("flag", action+"_random"),
                                     ("literal", action+"_random"), ("flag", "P_flag")]:
                    d = values[action+"_"+arm] - values[control]
                    limits = np.quantile(weights @ d, [.025, .975], axis=0)
                    key = action+"_"+arm+"-"+control
                    estimates[key] = {m: dict(delta=mean, ci95=interval.tolist(),
                                        positive=int((d[:, j]>0).sum()))
                                      for j, (m, mean, interval) in enumerate(zip(names, d.mean(0), limits.T))}
                    estimates[key]["D30positive_D60negative"] = int(((d[:, 0]>0) & (d[:, 1]<0)).sum())
            out[group][model] = dict(contrasts=estimates, overlap=np.mean([r["overlap"] for r in rows]),
                                      averages={k: dict(zip(names, m.mean(0))) for k, m in values.items()})
    return dict(summary=out, seed=8100, bootstrap=5000, source_tag=data["tag"])


if __name__ == "__main__":
    data = json.loads((ROOT/"data/l2_repair.json").read_text())
    result = summarize(data)
    atomic_save(ROOT/"data/l2_repair_summary.json", result)

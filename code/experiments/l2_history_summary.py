"""Separate state changes from changes of the two competing selection lists."""
import json
import numpy as np

from l2_history_exchange import ARMS, MODES, OUTPUT, SEEDS, net
from l2_net_summary import flips


def split(d00, d10, d01, d11):
    history = ((d10-d00)+(d11-d01))/2
    lists = ((d01-d00)+(d11-d10))/2
    interaction = (d11-d10)-(d01-d00)
    np.testing.assert_allclose(history+lists, d11-d00, atol=1e-10, rtol=0)
    return dict(history=history, lists=lists, interaction=interaction, total=d11-d00)


def report(data):
    rows = data["rows"]
    if (data["metrics"] != net.METRICS[:-1]+["terminal_seconds"] or data["seeds"] != list(SEEDS)
            or [r["seed"] for r in rows] != list(SEEDS) or data["histories"] != MODES):
        raise ValueError("Bad pair sequence or histories")
    n = len(SEEDS)
    draws = np.random.default_rng(8700).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(x, minlength=n) for x in draws])/n

    def stats(x):
        if not np.isfinite(x).all():
            raise ValueError("Non-finite outcomes")
        return dict(mean=x.mean(0).tolist(),
                    interval=np.quantile(weights @ x, [.025, .975], axis=0).T.tolist())

    out = {}
    for control in ("priority", "short"):
        cells = {}
        for h in rows[0]["states"]:
            for m in MODES:
                arms = [r["states"][h][m] for r in rows]
                cells[h+m] = np.array([np.subtract(a["long"], a[control]) for a in arms])
        effects = {}
        for v in ("N", "F"):
            contrasts = split(cells["BBB"], cells[v+v+"B"], cells["BB"+v], cells[v*3])
            contrasts.update(fixed_B=cells[v+v+"B"]-cells["BBB"],
                             fixed_alt=cells[v*3]-cells["BB"+v])
            for m in ("B", v):
                contrasts["prod_at_B_"+m] = cells["B"+v+m]-cells["BB"+m]
                contrasts["prod_at_alt_"+m] = cells[v+v+m]-cells[v+"B"+m]
            effects[v] = {k: stats(x) for k, x in contrasts.items()}
        out[control] = dict(cells={k: dict(**stats(x), **{z: int(t.sum()) for z, t in flips(x).items()})
                                  for k, x in cells.items()}, effects=effects)
    swaps = {}
    for m in ("N", "F"):
        swaps[m] = {arm: float(np.mean([sum(a != b for a, b in zip(
            r["choices"]["B"][arm], r["choices"][m][arm], strict=True)) for r in rows]))
            for arm in ARMS}
    return dict(source=data["tag"], metrics=data["metrics"], draws=5000, seed=8700,
                swaps=swaps, long_minus=out)


if __name__ == "__main__":
    net.atomic_save(OUTPUT.with_name("l2_history_summary.json"), report(json.loads(OUTPUT.read_text())))

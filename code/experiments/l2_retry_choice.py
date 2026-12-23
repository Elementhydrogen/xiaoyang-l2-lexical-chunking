"""Evaluate frozen two-word choices using only interval and past run categories."""
from itertools import combinations, product
import json

import numpy as np

import l2_choice_inputs as inputs
from l2_choice_inputs import slot

OUTPUT = inputs.ROOT/"data/l2_retry_choice.json"
CONTRASTS = (("long", "status"), ("long", "gap"), ("long", "short"),
             ("status", "gap"), ("consensus", "gap"), ("shuffled", "gap"),
             ("gap", "random"))
COLUMNS = slot.METRICS+["success", "seconds", "changed"]


def freeze(data):
    if (data["seeds"] != list(slot.SEEDS) or data["metrics"] != slot.METRICS
            or [r["seed"] for r in data["rows"]] != list(slot.SEEDS)
            or set(inputs.SEEDS).intersection(data["seeds"])):
        raise ValueError("Expected disjoint, complete development and evaluation sets")
    tables = {}
    for gap in slot.GAPS:
        by_model = []
        for model in inputs.MODELS:
            cells = [r["models"][model][f"fixed_{gap}"] for r in data["rows"]]
            y = np.array([[c[k]["target"][:3] for k in slot.RUNS] for c in cells])
            p = np.array([[c[k]["probability"] for k in slot.RUNS] for c in cells])
            np.testing.assert_allclose(p.sum(1), 1., rtol=0, atol=1e-12)
            if model == "B":
                gap_score = (y[:, :, 1]*p).sum(1).mean()
                coarse = y[:, :, 1].mean(0)
                coarse[1:5] = ((y[:, 1:5, 1]*p[:, 1:5]).sum(1)/p[:, 1:5].sum(1)).mean()
                fine = y.mean(0)
            by_model.append(y.mean(0))
        tables[gap] = dict(gap=np.full(6, gap_score), status=coarse,
                           long=fine[:, 1], short=fine[:, 0],
                           panel=np.concatenate(by_model, axis=1))
    return tables


def choose(left, right):
    """Probability of selecting left for each of 6 x 6 visible categories."""
    rules = {}
    for name in ("gap", "status", "long", "short"):
        d = left[name][:, None]-right[name][None, :]
        rules[name] = .5+.5*np.sign(d)
    margin = left["panel"][:, None, :]-right["panel"][None, :, :]
    agree = (margin > slot.EPS).all(2) | (margin < -slot.EPS).all(2)
    rules["consensus"] = np.where(agree, rules["long"], rules["gap"])
    return rules, agree


def inspect(tables):
    labels = list(product(slot.GAPS, range(6)))
    counts = dict(pairs=0, unanimous=0, overrides=0)
    for (g, i), (h, j) in combinations(labels, 2):
        r, agree = choose(tables[g], tables[h])
        counts["pairs"] += 1
        counts["unanimous"] += int(agree[i, j])
        counts["overrides"] += int(r["consensus"][i, j] != r["gap"][i, j])
    return counts


def score(left, right, rules):
    p, a = left
    q, b = right
    # The first twenty words face the last twenty. The two trajectories are independent.
    joint = p[:, None, :20]*q[None, :, 20:]
    np.testing.assert_allclose(joint.sum((0, 1)), 1., atol=1e-12, rtol=0)
    gain = a[:, None, :20, :]-b[None, :, 20:, :]
    # Negative control only: redraw a label from the interval's pooled distribution.
    shuffled = p.mean(1) @ rules["long"] @ q.mean(1)
    arms = dict(rules, shuffled=shuffled, random=.5)
    values = []
    for first, second in CONTRASTS:
        d = np.broadcast_to(arms[first]-arms[second], (6, 6))
        delta = np.einsum("ij,ijk,ijkm->m", d, joint, gain)/20
        change = np.einsum("ij,ijk->", np.abs(d), joint)/20
        if first == "shuffled":
            # A random pseudo-label can change the decision even if the marginal
            # probability of choosing left is unchanged. Couple tie coins first.
            change = p.mean(1) @ np.abs(rules["long"]-rules[second]) @ q.mean(1)
        values.append([*delta, change])
    return np.array(values)


def evaluate(grid, decisions):
    groups = {"equal": [], "different": []}
    for (g, h), rules in decisions.items():
        result = score(grid[g], grid[h], rules)
        if g == h:
            for name in (("gap", "random"), ("shuffled", "gap")):
                np.testing.assert_allclose(result[CONTRASTS.index(name), :-1], 0., atol=slot.EPS, rtol=0)
        groups["equal" if g == h else "different"].append(result)
    out = {k: np.mean(v, axis=0) for k, v in groups.items()}
    out["all"] = (out["equal"]+3*out["different"])/4
    np.testing.assert_allclose(np.mean(groups["equal"]+groups["different"], axis=0),
                               out["all"], atol=slot.EPS, rtol=0)
    return {k: v.tolist() for k, v in out.items()}


def summarize(rows):
    n = len(inputs.SEEDS)
    if [r["seed"] for r in rows] != list(inputs.SEEDS):
        raise ValueError("Missing or reordered evaluation list")
    draws = np.random.default_rng(9600).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(x, minlength=n)/n for x in draws])
    report = {}
    for model in inputs.MODELS:
        report[model] = {}
        for group in ("all", "equal", "different"):
            x = np.array([r[model][group] for r in rows])
            if not np.isfinite(x).all():
                raise ValueError("Non-finite outcome")
            cells = {}
            for j, (a, b) in enumerate(CONTRASTS):
                y = x[:, j, :]
                cells[a+"-"+b] = dict(mean=y.mean(0).tolist(),
                    ci95=np.quantile(weights @ y, [.025, .975], axis=0).T.tolist(),
                    plus_minus=int(((y[:, 0] > slot.EPS) & (y[:, 1] < -slot.EPS)).sum()),
                    minus_plus=int(((y[:, 0] < -slot.EPS) & (y[:, 1] > slot.EPS)).sum()))
            report[model][group] = cells
    return report


def run():
    data = json.loads(slot.OUTPUT.read_text())
    tables = freeze(data)
    decisions = {(g, h): choose(tables[g], tables[h])[0] for g, h in product(slot.GAPS, repeat=2)}
    stamp = inputs.version()
    rows = []
    for seed in inputs.SEEDS:
        grid = inputs.load(seed, stamp)
        rows.append(dict(seed=seed, **{m: evaluate(grid[m], decisions) for m in inputs.MODELS}))
    if inputs.version() != stamp:
        raise ValueError("Evaluation inputs changed")
    return dict(source=slot.timing.digest(data), input_tag=stamp, columns=COLUMNS,
                development=data["seeds"], draws=5000, bootstrap_seed=9600,
                contrasts=[a+"-"+b for a, b in CONTRASTS], guard=inspect(tables),
                scores={str(g): {k: v.tolist() for k, v in t.items()} for g, t in tables.items()},
                estimates=summarize(rows), rows=rows)


if __name__ == "__main__":
    slot.timing.atomic_save(OUTPUT, run())

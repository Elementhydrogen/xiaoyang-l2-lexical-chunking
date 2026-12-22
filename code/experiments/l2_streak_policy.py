"""Can post-miss streak length or days since a P error improve final allocation?"""
from collections import defaultdict
import json

import numpy as np

import l2_history_signal as prior
from l2_history_exchange import MODES, net
from l2_net_summary import flips

DEV, TEST = range(9101, 9117), range(9201, 9225)
OUTPUT = net.ROOT/"data/l2_streak_policy.json"
FIELDS = ("streak", "age")
MINIMUM = 16


class Dated(prior.Observed):
    def reset(self, *args):
        super().reset(*args)
        self.days = defaultdict(list)

    def observe(self, t_days, action, obs):
        super().observe(t_days, action, obs)
        if action.mode == net.M.L2_P5_PROD_RT_LADDER:
            self.days[obs.item_id].append(int(t_days))


def describe(key, answers, days):
    if len(answers) != len(days) or sorted(days) != days or (days and not 0 <= days[0] <= days[-1] < 29):
        raise ValueError("Invalid production history")
    misses = [i for i, ok in enumerate(answers) if not ok]
    # The previous fields already encode exact P and error counts for 0/1 P.
    cell = prior.extend(key, answers)
    if len(answers) >= 2:
        cell += (len(answers), len(misses))
    flags = dict(streak=None, age=None)
    if misses:
        n = len(answers)-1-misses[-1]
        flags["streak"] = int(n >= 2) if n else None
        flags["age"] = int(29-days[misses[-1]] > 7)
    return cell, flags


def context(seed, history):
    w, p, ids, spent = net.prefix(seed, MODES[history], Dated)
    keys, _, _ = net.features(p, ids)
    if any(p.states[i].prod_drills != len(p.days[i]) for i in ids):
        raise ValueError("Production count mismatch")
    records = [describe(k, p.responses[i], p.days[i]) for i, k in zip(ids, keys, strict=True)]
    w.params = net.WORLD["base_1"][0]
    return w, p, ids, spent, records


def samples(history):
    for s in DEV:
        w, p, ids, _, records = context(s, history)
        before, after, _, _ = net.paths(w, p, ids)
        yield from zip(records, (after-before)[:, 1], strict=True)


def fit(observations):
    bins = defaultdict(list)
    splits = {f: defaultdict(lambda: [[], []]) for f in FIELDS}
    for (key, flags), gain in observations:
        for n in (1, 2, 3, 4, 5, 7):
            if n <= len(key):
                bins[key[:n]].append(gain)
        for f, value in flags.items():
            if value is not None:
                splits[f][key][value].append(gain)
    model = {"base": [[list(k), len(v), float(np.mean(v))] for k, v in sorted(bins.items())
                      if len(k) == 1 or len(v) >= MINIMUM]}
    for f, cells in splits.items():
        num = den = 0.
        counts = [0, 0]
        pairs = []
        for k, (a, b) in sorted(cells.items()):
            if not a or not b:
                continue
            n, m = len(a), len(b)
            ma, mb = float(np.mean(a)), float(np.mean(b))
            pairs.append([list(k), [n, m], [ma, mb]])
            counts[0] += n
            counts[1] += m
            weight = n*m/(n+m)
            num += weight*(mb-ma)
            den += weight
        model[f] = dict(pairs=pairs, counts=counts, effect=num/den if min(counts) >= MINIMUM else None)
    return model


def predict(records, model):
    table = {tuple(k): avg for k, n, avg in model["base"]}
    base = np.array([next(table[k[:j]] for j in range(len(k), 0, -1) if k[:j] in table)
                     for k, _ in records], dtype=float)
    scores = {"base": base}
    support = {}
    for f in FIELDS:
        pairs = {tuple(k): (ns, means) for k, ns, means in model[f]["pairs"]}
        effect = model[f]["effect"]
        strict, pooled = base.copy(), base.copy()
        counts = dict(eligible=0, both=0, both16=0)
        for i, (key, flags) in enumerate(records):
            value = flags[f]
            if value is None:
                continue
            counts["eligible"] += 1
            if key not in pairs:
                continue
            counts["both"] += 1
            ns, means = pairs[key]
            if min(ns) >= MINIMUM:
                counts["both16"] += 1
                strict[i] = means[value]
            if effect is not None:
                pooled[i] += effect*(value-ns[1]/sum(ns))
        support[f] = counts
        scores[f+"_strict"] = strict
        scores[f+"_pooled"] = pooled
    return scores, support


def trial(seed, history, model):
    w, p, ids, spent, records = context(seed, history)
    scores, support = predict(records, model)
    masks = {k: net.choose(v) for k, v in scores.items()}
    before, after, bill, stream = net.paths(w, p, ids)
    values, slots, changes = {}, {}, {}
    for name, mask in masks.items():
        if not (mask.reshape(40, 6).sum(1) == 1).all() or not 0 < bill[mask].sum() <= 720:
            raise ValueError("Invalid allocation")
        selected = np.where(mask[:, None], after, before)
        if seed == TEST.start:
            direct, paid, end = net.replay(w, p, ids, mask)
            if end != stream or not np.array_equal(selected, direct) or not np.array_equal(mask*bill, paid):
                raise ValueError("Direct replay failed")
        values[name] = [*selected.mean(0), bill[mask].sum()]
        slots[name] = np.flatnonzero(mask).tolist()
        if name != "base":
            def order(k):
                return np.argsort(-scores[k].reshape(40, 6), kind="stable")
            changes[name] = dict(changed=int(sum(abs(scores[name]-scores["base"]) > net.EPS)),
                                 reordered=int(np.any(order(name) != order("base"), axis=1).sum()))
    return dict(seed=seed, history=history, prior_seconds=spent, support=support,
                changes=changes, slots=slots, values=values)


def summarize(rows):
    if [(r["history"], r["seed"]) for r in rows] != [(h, s) for h in MODES for s in TEST]:
        raise ValueError("Missing or mismatched observations")
    draws = np.random.default_rng(9225).integers(len(TEST), size=(5000, len(TEST)))
    weights = np.stack([np.bincount(x, minlength=len(TEST)) for x in draws])/len(TEST)
    results = {}
    for h in MODES:
        group = [r for r in rows if r["history"] == h]
        support = {f: {k: sum(r["support"][f][k] for r in group) for k in group[0]["support"][f]}
                   for f in FIELDS}
        values = {name: np.array([r["values"][name] for r in group]) for name in group[0]["values"]}
        contrasts = {}
        for name in group[0]["changes"]:
            diff = values[name]-values["base"]
            swaps = [np.count_nonzero(np.subtract(r["slots"][name], r["slots"]["base"])) for r in group]
            changes = {k: sum(r["changes"][name][k] for r in group) for k in ("changed", "reordered")}
            contrasts[name] = dict(delta=diff.mean(0).tolist(), swaps=sum(swaps),
                                   seeds_changed=int(np.count_nonzero(swaps)),
                                   ci95=np.quantile(weights@diff, [.025, .975], axis=0).T.tolist(),
                                   **changes, **{k: int(v.sum()) for k, v in flips(diff).items()})
        results[h] = dict(support=support, contrasts=contrasts, base=values["base"].mean(0).tolist())
    return results


if __name__ == "__main__":
    if set(DEV) & set(TEST):
        raise ValueError("Overlapping seeds")
    models = {}
    for h in MODES:
        models[h] = fit(samples(h))
        print("Fitted", h, flush=True)
    locked = net.digest(models)
    rows = []
    for h in MODES:
        rows.extend(trial(s, h, models[h]) for s in TEST)
        print("Checked", h, flush=True)
    if net.digest(models) != locked:
        raise ValueError("Model changed during validation")
    net.atomic_save(OUTPUT, dict(development=list(DEV), test=list(TEST), models=models, digest=locked,
                   metrics=net.METRICS[:-1]+["terminal_seconds"], bootstrap=5000, bootstrap_seed=9225,
                   rows=rows, summary=summarize(rows)))

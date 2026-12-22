"""Compare two fixed review orders and routing by the first slot response."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
import random
from statistics import fmean

import numpy as np

from l2_robust_order import WORLD, MODES, ROOT, GridWorld, train

FIXED = ("SPSP", "SSPP")
DEV = range(7101, 7117)
TEST = range(7201, 7249)
RANKINGS = ("slow", "miss_first", "fast")
POLICIES = [(metric, n) for metric in RANKINGS for n in range(24, 240, 24)]
METRICS = ("D30", "D60", "transfer30", "transfer60", "error60", "bottom", "flagged", "seconds")


def decide(responses, policy):
    """Select which items get SSPP. Input order breaks ties, independent of scores."""
    metric, n = policy
    if metric == "slow":
        key = lambda j: -responses[j][1]
    elif metric == "miss_first":
        key = lambda j: (responses[j][0], -responses[j][1])
    elif metric == "fast":
        key = lambda j: responses[j][1]
    else:
        raise ValueError(metric)
    return set(sorted(range(len(responses)), key=key)[:n])


def prefix_scores(obs, spsp, sspp):
    """D60 means by ranking and SSPP quota 0..N. Only for independent item paths."""
    hit, rt = np.asarray(obs, dtype=float).T
    base = np.asarray(spsp, dtype=float)
    # Keep item order within ties, exactly as in decide(). Each extra SSPP
    # assignment replaces one SPSP item, so only its score difference matters.
    order = np.stack((np.argsort(-rt, kind="stable"), np.lexsort((-rt, hit)),
                      np.argsort(rt, kind="stable")))
    scores = np.empty((len(RANKINGS), len(base)+1))
    scores[:, 0] = 0.
    np.cumsum((sspp-base)[order], axis=1, out=scores[:, 1:])
    scores += base.sum()
    scores /= len(base)
    return scores


def candidate_scores(obs, spsp, sspp):
    scores = prefix_scores(obs, spsp, sspp)
    return [float(scores[RANKINGS.index(metric), n]) for metric, n in POLICIES]


def simulate(seed, setting, arm, policy):
    params, scale = WORLD[setting]
    w = GridWorld(seed=seed, separate_spacing_clock=True, params=params)
    w.production_tau_scale = scale
    items = list(w.item_ids)
    random.Random(31*seed).shuffle(items)
    signals, daily, modes = [], [], Counter()
    for day in range(30):
        cycle, batch = divmod(day, 6)
        if day == 12:
            if len(signals) != 240:
                raise RuntimeError("Missing first slot observation")
            if arm in FIXED:
                selected = set(range(240 if arm == "SSPP" else 0))
            elif arm == "random":
                selected = set(random.Random(109*seed).sample(range(240), policy[1]))
            else:
                selected = decide(signals, policy)
        used = 0
        for j in range(40):
            index = batch*40+j
            i = items[index]
            code = "IS"[cycle] if cycle < 2 else ("ISSPP" if index in selected else "ISPSP")[cycle]
            if w.items[i].exposures != cycle:
                raise RuntimeError("Unexpected practice count")
            obs = w.interact(i, day+.75+18*j/86400, MODES[code], slot_variant_id=cycle)
            if cycle == 1:
                signals.append((obs.recalled_rec, obs.rt_ms))
            cost = round(10*obs.time_cost_sec)+(8 if code == "P" else 0)
            if not 0 < cost <= 180:
                raise ValueError("Slot overrun")
            used += cost
            modes[code] += 1
        daily.append(used / 10)
        w.step_sleep(day+.92)
    if modes != {"I": 240, "S": 480, "P": 480}:
        raise RuntimeError("Exposure mismatch")
    d30 = w.evaluate_all(30)
    for day in range(30, 60):
        w.step_sleep(day+.92)
    d60 = w.evaluate_all(60)
    scores = [100*w._recall_probs(w.items[i], 60)[1] for i in items]
    flagged = decide(signals, ("miss_first", 48))
    row = dict(D30=100*d30["R_prod"], D60=100*d60["R_prod"],
               transfer30=100*d30["Xfer"], transfer60=100*d60["Xfer"],
               error60=100*d60["Calque_Err"], bottom=fmean(sorted(scores)[:48]),
               flagged=fmean(scores[i] for i in flagged), seconds=sum(daily),
               daily_seconds=daily, mode_counts=modes)
    return row, scores, signals, selected, w.rng.getstate()


def trial(task):
    seed, setting, policy = task
    result, traces = {}, {}
    for arm in FIXED if policy is None else (*FIXED, "adaptive", "random"):
        row, scores, obs, chosen, state = simulate(seed, setting, arm, policy)
        if arm == FIXED[0]:
            anchor = (obs, state)
        if (obs, state) != anchor:
            raise RuntimeError("Different observations or random streams")
        if arm in FIXED:
            traces[arm] = scores
            if seed == DEV.start:
                items = list(range(240))
                random.Random(31*seed).shuffle(items)
                original, _ = train(seed, setting, [arm]*40, items)
                if row["D60"] != 100*original["60"]["R_prod"] or row["daily_seconds"] != original["daily_seconds"]:
                    raise RuntimeError("Different fixed-order reference")
        else:
            expected = [traces["SSPP" if i in chosen else "SPSP"][i] for i in range(240)]
            if scores != expected:
                raise RuntimeError("Cross-item dependence invalidates development selection")
        result[arm] = row
    if policy is None:
        values = [result[a]["D60"] for a in FIXED]
        return values + candidate_scores(obs, traces["SPSP"], traces["SSPP"])
    return result


def run(pool, seeds, policy=None):
    return [dict(seed=seed, settings=dict(zip(WORLD, pool.map(
        trial, [(seed, setting, policy) for setting in WORLD])))) for seed in seeds]


def select(rows):
    means = np.array([list(r["settings"].values()) for r in rows]).mean(0)
    gaps = (means[:, :2].max(1, keepdims=True)-means).max(0)
    # A competing untargeted policy can also optimize its SSPP fraction.
    fractions = np.arange(241)/240
    blend = means[:, [0]] + (means[:, [1]]-means[:, [0]])*fractions
    expected_gaps = (means[:, :2].max(1, keepdims=True)-blend).max(0)
    return dict(rule=POLICIES[np.argmin(gaps[2:])], max_gap=gaps.tolist(),
                mix_count=int(expected_gaps.argmin()), mix_dev_gaps=expected_gaps.tolist())


def summarize(rows, lock):
    draws = np.random.default_rng(7511).integers(len(rows), size=(5000, len(rows)))
    summary = {}
    regret = {}
    for setting in WORLD:
        arms = {a: np.array([[r["settings"][setting][a][m] for m in METRICS] for r in rows])
                for a in (*FIXED, "adaptive", "random")}
        means = {a: dict(zip(METRICS, v.mean(0))) for a, v in arms.items()}
        comparisons = {}
        for a in (*FIXED, "random"):
            d = arms["adaptive"]-arms[a]
            ci = np.quantile(d[draws].mean(1), [.025, .975], axis=0).T
            comparisons[a] = {m: dict(diff=val, ci95=limits.tolist())
                              for m, val, limits in zip(METRICS, d.mean(0), ci)}
        summary[setting] = dict(means=means, adaptive_minus=comparisons)
        regret[setting] = np.stack([v[:, 1] for v in arms.values()], axis=1)
    m = np.stack(list(regret.values()), axis=1)
    # For D60 mean production only, these are exact averages over all
    # allocations of a fixed number of SSPP items. Bottom quantiles do
    # not have this linear property and are not interpolated here.
    frac = np.array([lock["rule"][1], lock["mix_count"]]) / 240
    expected = m[..., [0]] + (m[..., [1]] - m[..., [0]]) * frac
    m = np.concatenate((m, expected), axis=-1)
    refs = ("uniform_expected", "tuned_expected")
    names = [*arms, *refs]
    for j, setting in enumerate(WORLD):
        for a in refs:
            scores = m[:, j, names.index(a)]
            diff = m[:, j, 2]-scores
            summary[setting][a] = dict(D60=scores.mean(), adaptive_minus=diff.mean(),
                ci95=np.quantile(diff[draws].mean(1), [.025, .975]).tolist())

    def maximum(x):
        return (x[..., :2].max(-1, keepdims=True)-x).max(-2)
    boot = maximum(m[draws].mean(1))
    gaps = maximum(m.mean(0))
    worst = {a: dict(gap=gaps[i], ci95=np.quantile(boot[:, i], [.025, .975]).tolist(),
                adaptive_minus= gaps[2]-gaps[i],
                ci95_diff=np.quantile(boot[:, 2]-boot[:, i], [.025, .975]).tolist())
             for i, a in enumerate(names)}
    return summary, worst


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        development = run(pool, DEV)
        lock = select(development)
        print("Locked", lock, flush=True)
        validation = run(pool, TEST, lock["rule"])
    summary, worst = summarize(validation, lock)
    print(worst, flush=True)
    result = dict(settings=WORLD, metrics=METRICS, candidates=[*FIXED, *POLICIES],
                  selected=lock, development=development, validation=validation, bootstrap_seed=7511,
                  bootstrap_draws=5000, summary=summary, worst=worst)
    (ROOT/"data/l2_adaptive_order.json").write_text(json.dumps(result, allow_nan=False)+"\n")

"""Cross selection priority, final-day repetition and exercise in LexiChunk."""
import copy
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from statistics import fmean

from run_l2_innovation_stress import L2InteractionMode, init, train_day

SEEDS = range(1101, 1133)
MODES = {"P1": L2InteractionMode.L2_P1_PSER_SLOT,
         "P5": L2InteractionMode.L2_P5_PROD_RT_LADDER}
DAYS = (30, 32, 35, 40, 45, 50, 55, 60, 75, 90)
ROOT = Path(__file__).resolve().parents[2]
B = 5000


def measure(world, day):
    original = world.evaluate_all(day)
    scores = {"prod": original["R_prod"], "xfer": original["Xfer"]}
    if day in (30, 60):
        # Change the readout only. No interactions or learning updates.
        old = world.rt_deadline_ms
        try:
            world.rt_deadline_ms = 1000000
            scores["prod_no_gate"] = world.evaluate_all(day)["R_prod"]
        finally:
            world.rt_deadline_ms = old
    return scores


def inspect_items(world, day):
    # Post-training diagnostic, never passed to the scheduler.
    timed = {i: world._recall_probs(it, day)[1] for i, it in world.items.items()}
    old = world.rt_deadline_ms
    try:
        world.rt_deadline_ms = 1000000
        strength = {}
        for i, it in world.items.items():
            p = world._recall_probs(it, day)[1]
            strength[i] = math.log(p / (1 - p)) / 2.7 + 0.52
    finally:
        world.rt_deadline_ms = old
    return timed, strength


def decomposition(records):
    a, b = records["fewest_reviews"], records["v3"]
    items = list(a["counts"])
    n = len(items)
    change = {day: {i: a[day][0][i] - b[day][0][i] for i in items} for day in (30, 60)}
    stats = {"n": n, "positive_to_negative": sum(change[30][i] > 1e-9 and
             change[60][i] < -1e-9 for i in items)}
    for sign, group in ((1, "more"), (0, "equal"), (-1, "fewer")):
        subset = [i for i in items if ((a["counts"][i] > b["counts"][i]) -
                                      (a["counts"][i] < b["counts"][i])) == sign]
        stats[group + "_n"] = len(subset)
        for day in (30, 60):
            stats[f"{group}_contribution_{day}"] = 100 * sum(change[day][i] for i in subset) / n
            stats[f"{group}_strength_{day}"] = sum(a[day][1][i] - b[day][1][i] for i in subset) / n
    return stats


def endpoints(world, spent, distinct, diagnostics=None):
    row = {"service_seconds": spent, "distinct": distinct}
    for day in range(30, 91):
        if diagnostics is not None and day in (30, 60):
            diagnostics[day] = inspect_items(world, day)
        if day in DAYS:
            row.update({f"{name}_{day}": value for name, value in measure(world, day).items()})
        if day < 90:
            world.step_sleep(day + 0.92)
    return row


def fixed(world, seed, order, mode, coverage):
    # Day 4 either repeats the day 1 set or continues down the same list.
    plan = order[:120] + (order[:40] if coverage == 120 else order[120:160])
    assert len(set(plan)) == coverage and len(plan) == 160
    spent = []
    for d in range(4):
        day = 26 + d
        world.rng.seed(100 * seed + day)
        used = 0
        for j, item in enumerate(plan[d * 40:(d + 1) * 40]):
            # Fixed 18-second slots include idle time, no model rest bonus.
            r = world.interact(item, day + 0.75 + j * 18 / 86400,
                               MODES[mode], slot_variant_id=10000 + d)
            billed = round(r.time_cost_sec * 10) + (8 if mode == "P5" else 0)
            assert billed <= 180
            used += billed
        spent.append(used / 10)
        world.step_sleep(day + 0.92)
    return endpoints(world, spent, coverage)


def run(seed):
    world, policy = init(seed, legacy=False)
    for d in range(26):
        train_day(world, policy, d)
    ids = list(policy.states)
    assert len(ids) == 240 and all(policy.states[i].introduced for i in ids)
    arms, records = {}, {}
    for arm in ("v3", "fewest_reviews"):
        w, p = copy.deepcopy((world, policy))
        p.arm = arm
        spent = []
        for day in range(26, 30):
            w.rng.seed(100 * seed + day)
            spent.append(train_day(w, p, day))
        records[arm] = {"counts": {i: p.states[i].reps for i in ids}}
        arms[arm] = endpoints(w, spent, sum(s.last_review >= 26 for s in p.states.values()), records[arm])
    by_item = decomposition(records)
    for day in (30, 60):
        total = sum(by_item[f"{g}_contribution_{day}"] for g in ("more", "equal", "fewer"))
        difference = arms["fewest_reviews"][f"prod_{day}"] - arms["v3"][f"prod_{day}"]
        assert abs(total - 100 * difference) < 1e-8
    # Freeze all priorities before Day 27, using only public tracker state.
    for priority in ("lag", "few"):
        def key(i):
            st = policy.states[i]
            return (st.reps if priority == "few" else 0,
                    st.last_review - 3 * policy._coupled_d90_risk(i))
        order = sorted(ids, key=key)
        for mode in MODES:
            for coverage in (120, 160):
                name = f"{priority}_{coverage}_{mode}"
                arms[name] = fixed(copy.deepcopy(world), seed, order, mode, coverage)
    return {"seed": seed, "arms": arms, "decomposition": by_item}


def estimate(values):
    rng = Random(2301)
    means = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(B))
    return {"mean_pp": fmean(values), "ci95_pp": [means[B // 40], means[-1 - B // 40]],
            "positive": sum(v > 0 for v in values), "negative": sum(v < 0 for v in values)}


def summarize(rows):
    contrasts = {"adaptive": {"fewest_reviews": 1, "v3": -1}}
    for mode in MODES:
        for n in (120, 160):
            contrasts[f"few_minus_lag_{n}_{mode}"] = {
                f"few_{n}_{mode}": 1, f"lag_{n}_{mode}": -1}
        for priority in ("few", "lag"):
            contrasts[f"repeat_minus_extend_{priority}_{mode}"] = {
                f"{priority}_120_{mode}": 1, f"{priority}_160_{mode}": -1}
        contrasts[f"interaction_{mode}"] = {
            f"few_120_{mode}": 1, f"lag_120_{mode}": -1,
            f"few_160_{mode}": -1, f"lag_160_{mode}": 1}
    output = {}
    for name, weights in contrasts.items():
        def delta(row, metric):
            return 100 * sum(w * row["arms"][a][metric] for a, w in weights.items())
        data = {metric: estimate([delta(row, metric) for row in rows])
                for metric in ("prod_30", "prod_60", "xfer_60", "prod_no_gate_30", "prod_no_gate_60")}
        data["mean_curve_pp"] = {d: fmean(delta(row, f"prod_{d}") for row in rows) for d in DAYS}
        data["plus30_minus60"] = sum(delta(r, "prod_30") > 0 > delta(r, "prod_60") for r in rows)
        data["weights"] = weights
        output[name] = data
    return output


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(run, SEEDS))
    out = {"seed_bootstrap": B, "bootstrap_rng": 2301, "days": DAYS, "summary": summarize(rows),
           "decomposition_means": {key: fmean(r["decomposition"][key] for r in rows)
                                   for key in rows[0]["decomposition"]},
           "episodes": rows}
    dest = ROOT / "data" / "l2_reversal_mechanism.json"
    dest.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(dest)
